# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.1", "certifi", "openpyxl"]
# ///
"""openproblems — other ways the world divides knowledge, written to S3.

The main tree is OpenAlex's citation clusters. This adds the classifications that universities, libraries,
journal indices and the disciplines themselves use, as parallel trees:

  how universities divide it     CIP 2020 (US degree programmes) · ANZSRC 2020 fields of research (Australia / New Zealand)
  how libraries and indices do   JSTOR disciplines (with their journals) · DOAJ subjects, i.e. Library of Congress classes (with their journals)
  how a discipline divides itself JEL (economics) · MSC 2020 (mathematics) · PhySH (physics) · ACM CCS (computing)
  everything, finer              OpenAlex concepts (65k, six levels) · Wikidata academic disciplines

  v1/scheme_node.parquet     scheme, id, parent, name, note, level, match   (match = our microfield or tree node with the same name)
  v1/scheme_journal.parquet  scheme, id, source                              (journal membership, matched on ISSN)
  v1/scheme_topic.parquet    scheme, id, topic, n                            (what those journals publish, in our topics)

  uv run scripts/schemes.py
"""
import csv, gzip, io, itertools, json, os, re, ssl, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
import certifi, duckdb, openpyxl

BUCKET = os.environ['ACADEMIA_BUCKET']
V1, RAW = f's3://{BUCKET}/v1', f's3://{BUCKET}/raw'
OPENALEX = 'https://openalex.s3.amazonaws.com'
urllib.request.install_opener(urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where()))))
csv.field_size_limit(10 ** 9)


def get(url, accept=None):
    h = {'User-Agent': 'openproblems-build/0.1'}
    if accept:
        h['Accept'] = accept
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=180).read()


def qlever(api, q):
    lines = get(f'https://qlever.dev/api/{api}?' + urllib.parse.urlencode({'query': q}), 'text/tab-separated-values').decode('utf-8', 'replace').splitlines()[1:]
    return [[re.sub(r'^"(.*)"(@\w+|\^\^.*)?$', r'\1', c).strip('<>') for c in ln.split('\t')] for ln in lines]


nodes, journals = [], []   # nodes: (scheme, id, parent, name, note)
add = lambda s, i, p, n, note=None: nodes.append((s, str(i), None if p is None else str(p), ' '.join(str(n).split()), note and ' '.join(str(note).split())[:600]))


def cip():
    clean = lambda v: re.sub(r'^="?|"$', '', v or '').strip()
    for r in csv.DictReader(io.StringIO(get('https://nces.ed.gov/ipeds/cipcode/Files/CIPCode2020.csv').decode('utf-8-sig', 'replace'))):
        code, act = clean(r['CIPCode']), r.get('Action') or ''
        if not code or act.startswith(('Deleted', 'Moved')):
            continue
        name = r['CIPTitle'].rstrip('.')
        add('cip', code, None if len(code) == 2 else code[:2] if len(code) == 5 else code[:5], name.capitalize() if name.isupper() else name, r.get('CIPDefinition'))


def anzsrc():
    ws = openpyxl.load_workbook(io.BytesIO(get('https://www.abs.gov.au/statistics/classifications/australian-and-new-zealand-standard-research-classification-anzsrc/2020/anzsrc2020_for.xlsx')), read_only=True)['Table 3']
    div = grp = None
    for r in ws.iter_rows(values_only=True):
        r = list(r) + [None] * 4
        if isinstance(r[0], int):
            div = r[0]; add('anzsrc', div, None, str(r[1]).capitalize())
        elif isinstance(r[1], int):
            grp = r[1]; add('anzsrc', grp, div, r[2])
        elif isinstance(r[2], int):
            add('anzsrc', r[2], grp, r[3])


def jel():
    def walk(el, parent):
        code = el.findtext('code')
        add('jel', code, parent, el.findtext('description'))
        for ch in el.findall('classification'):
            walk(ch, code)
    for el in ET.fromstring(get('https://www.aeaweb.org/econlit/classificationTree.xml')).findall('classification'):
        walk(el, None)


def msc():
    for r in csv.DictReader(io.StringIO(get('https://msc2020.org/MSC_2020.csv').decode('utf-8', 'replace')), delimiter='\t'):
        c = r['code'].strip()
        parent = None if re.fullmatch(r'\d\d-XX', c) else c[:2] + '-XX' if re.fullmatch(r'\d\d(-\d\d|[A-Z]xx)', c) else c[:3] + 'xx'
        add('msc', c, parent, re.sub(r'\\\(|\\\)|\$', '', r['text']))


def physh():
    S = 'http://www.w3.org/2004/02/skos/core#'
    for x in json.load(gzip.open(io.BytesIO(get('https://raw.githubusercontent.com/physh-org/PhySH/master/physh.json.gz')))):
        if S + 'Concept' not in x.get('@type', []) or S + 'prefLabel' not in x:
            continue
        b = x.get(S + 'broader') or [{}]
        add('physh', x['@id'].rsplit('/', 1)[-1], b[0].get('@id', '').rsplit('/', 1)[-1] or None, x[S + 'prefLabel'][0]['@value'])


def acm():
    R, S = '{http://www.w3.org/1999/02/22-rdf-syntax-ns#}', '{http://www.w3.org/2004/02/skos/core#}'
    for c in ET.fromstring(get('https://dl.acm.org/pb-assets/dl_ccs/acm_ccs2012-1626988337597.xml')).iter(S + 'Concept'):
        b = c.find(S + 'broader')
        add('acm', c.get(R + 'about'), None if b is None else b.get(R + 'resource'), c.findtext(S + 'prefLabel'))


def wikidata():
    WD = 'PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> '
    rows = [r for r in qlever('wikidata', WD + "SELECT ?d ?l ?p WHERE { ?d wdt:P31 wd:Q11862829 . ?d rdfs:label ?l . FILTER(LANG(?l)='en') OPTIONAL { ?d wdt:P279|wdt:P361 ?p } }")
            if r[0].startswith('http://www.wikidata.org/entity/Q')]
    q = lambda u: u.rsplit('/', 1)[-1]
    ids, seen = {q(r[0]) for r in rows}, {}
    for r in rows:
        i, p = q(r[0]), q(r[2]) if len(r) > 2 and r[2] else None
        if i not in seen or (seen[i][1] is None and p in ids):
            seen[i] = (r[1], p if p in ids and p != i else None)
    for i, (name, p) in seen.items():
        add('wikidata', i, p, name)


def jstor():
    for r in csv.DictReader(io.StringIO(get('https://www.jstor.org/titlelists/journals/archive?fileFormat=xls').decode('utf-8', 'replace')), delimiter='\t'):
        for d in filter(None, re.split(r'\s*;\s*', r.get('Discipline') or '')):
            for issn in filter(None, (r.get('ISSN'), r.get('eISSN'))):
                journals.append(('jstor', d, re.sub(r'[^0-9Xx]', '', issn).upper(), r['Title']))


def doaj():
    for r in csv.DictReader(io.StringIO(get('https://doaj.org/csv').decode('utf-8', 'replace'))):
        for path in filter(None, (p.strip() for p in (r.get('Subjects') or '').split('|'))):
            parts = [p.strip() for p in path.split(':')]
            for i in range(1, len(parts) + 1):
                for issn in filter(None, (r.get('Journal ISSN (print version)'), r.get('Journal EISSN (online version)'))):
                    journals.append(('lcc', ': '.join(parts[:i]), issn.replace('-', '').upper(), r['Journal title']))


for fn in (cip, anzsrc, jel, msc, physh, acm, wikidata, jstor, doaj):
    n0, j0 = len(nodes), len(journals)
    try:
        fn()
        print(f'{fn.__name__:9} nodes +{len(nodes) - n0:,}  journal rows +{len(journals) - j0:,}', flush=True)
    except Exception as e:   # one source being down must not lose the others
        print(fn.__name__, 'FAILED', str(e)[:160], flush=True)

c = duckdb.connect()
c.execute('install httpfs; load httpfs; install aws; load aws')
c.execute(f"create secret s3 (type s3, provider credential_chain, region '{os.environ.get('ACADEMIA_REGION', 'us-east-2')}')")
c.execute("set memory_limit='3GB'; set threads=4")
c.execute('create table n(scheme varchar, id varchar, parent varchar, name varchar, note varchar)')
c.executemany('insert into n values (?,?,?,?,?)', nodes)
c.execute('create table j(scheme varchar, id varchar, issn varchar, title varchar)')
for i in range(0, len(journals), 50000):
    c.executemany('insert into j values (?,?,?,?)', journals[i:i + 50000])
# journal-based schemes get their nodes from the paths seen on journals
c.execute("""insert into n select distinct scheme, id, case when scheme = 'lcc' and contains(id, ': ') then regexp_replace(id, ': [^:]*$', '') end, case when scheme = 'lcc' then regexp_extract(id, '[^:]*$') else id end, null from j""")
c.execute("update n set name = trim(name)")
# OpenAlex concepts straight from the snapshot: 65k nodes, parent = an ancestor one level up
# (the frozen legacy files: the current snapshot ships concepts without their ancestors)
m = json.load(urllib.request.urlopen(f'{OPENALEX}/legacy-data/concepts/manifest', timeout=60))
urls = [e['url'].replace('s3://openalex/data/', f'{OPENALEX}/legacy-data/') for e in m['entries']]
src = 'read_json(' + json.dumps(urls).replace('"', "'") + ", format='newline_delimited', compression='gzip', union_by_name=true, columns={id: 'varchar', display_name: 'varchar', level: 'int', description: 'varchar', ancestors: 'struct(id varchar, level int)[]'})"
c.execute(f"""insert into n select distinct on (id) 'concepts', replace(id, 'https://openalex.org/', ''),
    replace(list_sort(list_transform(list_filter(ancestors, lambda a: a.level = level - 1), lambda a: a.id))[1], 'https://openalex.org/', ''), display_name, description from {src}""")
# a concept can sit under several broader ones: keep every such edge so it is listed under each
c.execute(f"""copy (select distinct 'concepts' scheme, replace(a.id, 'https://openalex.org/', '') parent, replace(id, 'https://openalex.org/', '') child
                    from (select id, level, unnest(ancestors) a from {src}) where a.level = level - 1) to '{V1}/scheme_edge.parquet' (format parquet, compression zstd)""")
print('concepts  nodes +', c.execute("select count(*) from n where scheme = 'concepts'").fetchone()[0], flush=True)

norm = lambda x: f"trim(regexp_replace(lower(strip_accents({x})), '[^a-z0-9]+', ' ', 'g'))"
# same-name links into our own map: a tree node first, else the most cited microfield of that name
c.execute(f"""create table ours as
    select {norm('name')} nn, arg_max(id, cites) ref, 1 pri from '{V1}/nodes.parquet' group by 1
    union all select {norm('name')}, 'k:' || arg_max(slug, cites), 2 from '{V1}/keywords.parquet' group by 1""")
c.execute('create table best as select nn, arg_min(ref, pri) ref from ours group by 1')
c.execute(f"""copy (with recursive up(scheme, id, parent, depth) as (
                      select scheme, id, parent, 0 from n where parent is null
                      union all select n.scheme, n.id, n.parent, up.depth + 1 from n join up on up.scheme = n.scheme and up.id = n.parent where up.depth < 12)
                    select n.scheme, n.id, n.parent, n.name, n.note, coalesce(d.depth, 0) level, b.ref match
                    from (select distinct on (scheme, id) * from n) n left join (select scheme, id, min(depth) depth from up group by 1, 2) d using (scheme, id)
                    left join best b on b.nn = {norm('n.name')}) to '{V1}/scheme_node.parquet' (format parquet, compression zstd)""")
# every ISSN of every source, to place JSTOR and DOAJ journals
sm = json.load(urllib.request.urlopen(f'{OPENALEX}/data/parquet/sources/manifest.json', timeout=60))
surls = [f['url'].replace('s3://openalex', OPENALEX) for f in sm['files']]
c.execute(f"""create table issn as select distinct try_cast(replace(id, 'https://openalex.org/S', '') as bigint) source, upper(replace(i, '-', '')) issn
              from (select id, unnest(issn) i from read_parquet({json.dumps(surls)}, union_by_name=true))""".replace('"', "'"))
c.execute('create table sj as select distinct j.scheme, j.id, i.source from j join issn i on i.issn = j.issn')
c.execute(f"copy sj to '{V1}/scheme_journal.parquet' (format parquet, compression zstd)")
c.execute(f"""copy (select sj.scheme, sj.id, x.t topic, sum(x.n) n from sj join (select id, unnest(topics) x from '{RAW}/sources.parquet') s on s.id = sj.source
                    where x.t is not null group by 1, 2, 3 qualify row_number() over (partition by sj.scheme, sj.id order by sum(x.n) desc) <= 40)
              to '{V1}/scheme_topic.parquet' (format parquet, compression zstd)""")
print(c.execute(f"select scheme, count(*) nodes, max(level) depth, count(match) matched from '{V1}/scheme_node.parquet' group by 1 order by 2 desc").fetchall())
print('journals placed', c.execute('select scheme, count(distinct source), (select count(distinct title) from j where j.scheme = sj.scheme) from sj group by 1').fetchall())
