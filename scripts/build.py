# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.1"]
# ///
"""academia — build the dataset, in S3.

Source of record: the OpenAlex quarterly snapshot (CC0), read straight from its public bucket.
Everything is written to our own bucket; nothing of size is kept on this machine.

  s3://$ACADEMIA_BUCKET/raw/   the extract: one parquet per entity, trimmed to the columns we use
  s3://$ACADEMIA_BUCKET/v1/    the serving layout: small tables + people sharded and sorted for point reads

  uv run scripts/build.py extract     # OpenAlex bucket -> raw/        (streams bucket to bucket)
  uv run scripts/build.py homepages   # Wikidata + CSRankings -> raw/
  uv run scripts/build.py derive      # raw/ -> v1/                    (uses a temporary scratch file, removed after)
  uv run scripts/build.py all

Nothing is sampled: every topic, keyword, source and institution is loaded. Authors are filtered
by one stated rule (AUTHOR_RULE). Extract steps are skipped when their output already exists.
"""
import json, os, shutil, sys, time, urllib.parse, urllib.request
import duckdb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRATCH = os.path.join(ROOT, 'data', 'scratch')
BUCKET = os.environ['ACADEMIA_BUCKET']
REGION = os.environ.get('ACADEMIA_REGION', 'us-east-2')
RAW, V1 = f's3://{BUCKET}/raw', f's3://{BUCKET}/v1'
OPENALEX = 'https://openalex.s3.amazonaws.com'
OA = 'https://openalex.org/'

# The one editorial filter in the whole build. OpenAlex holds ~101M author profiles, most of
# them a name on a single paper with no affiliation. A profile is kept when it has a known
# institution and at least MIN_WORKS works. Nothing else is dropped.
MIN_WORKS = 3
AUTHOR_RULE = f'has a last known institution and at least {MIN_WORKS} works'
TOPICS_PER_AUTHOR = 5
TOPICS_PER_ENTITY = 25
SHARDS = 16  # people files per layout; each is sorted with small row groups so a lookup reads a sliver


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def con():
    os.makedirs(SCRATCH, exist_ok=True)
    c = duckdb.connect()
    c.execute('install httpfs; load httpfs; install aws; load aws')
    c.execute(f"create or replace secret s3 (type s3, provider credential_chain, region '{REGION}')")
    # stay small: an unbounded run pushes this machine into swap
    c.execute(f"set memory_limit='3GB'; set threads=4; set temp_directory='{SCRATCH}'; set preserve_insertion_order=false; set enable_progress_bar=false")
    return c


def exists(c, path):
    try:
        return c.execute(f"select count(*) from glob('{path}')").fetchone()[0] > 0
    except Exception:
        return False


def manifest(entity):
    with urllib.request.urlopen(f'{OPENALEX}/data/parquet/{entity}/manifest.json', timeout=60) as r:
        m = json.load(r)
    return m, [f['url'].replace('s3://openalex', OPENALEX) for f in m['files']]


def num(col, prefix):
    return f"try_cast(replace({col}, '{OA}{prefix}', '') as bigint)"


def top_topics(col, k):
    # [{n, t}] sorted by n desc, topic id as integer
    return (f"list_reverse_sort(list_transform({col}, lambda x: "
            f"struct_pack(n := x.count, t := {num('x.id', 'T')})))[1:{k}]")


EXTRACTS = {
    'domains': lambda src: f"""
        select {num('id', 'domains/')} id, display_name name, description, works_count works, cited_by_count cites,
               ids.wikipedia wikipedia from {src}""",
    'fields': lambda src: f"""
        select {num('id', 'fields/')} id, {num('domain.id', 'domains/')} parent, display_name name, description,
               works_count works, cited_by_count cites, ids.wikipedia wikipedia from {src}""",
    'subfields': lambda src: f"""
        select {num('id', 'subfields/')} id, {num('field.id', 'fields/')} parent, display_name name, description,
               works_count works, cited_by_count cites, ids.wikipedia wikipedia from {src}""",
    'topics': lambda src: f"""
        select {num('id', 'T')} id, {num('subfield.id', 'subfields/')} parent, display_name name, description,
               works_count works, cited_by_count cites, ids.wikipedia wikipedia,
               list_transform(keywords, lambda x: x.display_name) keywords from {src}""",
    'keywords': lambda src: f"""
        select replace(id, '{OA}keywords/', '') slug, display_name name, description,
               {num('primary_topic.id', 'T')} topic, primary_topic.score score,
               works_count works, cited_by_count cites from {src}""",
    'sources': lambda src: f"""
        select {num('id', 'S')} id, display_name name, type, issn_l, host_organization_name publisher,
               country_code country, homepage_url homepage, works_count works, cited_by_count cites,
               summary_stats.h_index h, summary_stats."2yr_mean_citedness" impact,
               is_oa, is_in_doaj in_doaj, is_core, first_publication_year first_year, last_publication_year last_year,
               apc_usd, {top_topics('topics', TOPICS_PER_ENTITY)} topics from {src}""",
    'institutions': lambda src: f"""
        select {num('id', 'I')} id, display_name name, type, country_code country, geo.city city, geo.region region,
               geo.latitude lat, geo.longitude lon, homepage_url homepage, replace(ror, 'https://ror.org/', '') ror,
               ids.wikipedia wikipedia, works_count works, cited_by_count cites, summary_stats.h_index h,
               status, {top_topics('topics', TOPICS_PER_ENTITY)} topics from {src}""",
    'authors': lambda src: f"""
        select {num('id', 'A')} id, display_name name, replace(orcid, 'https://orcid.org/', '') orcid,
               works_count works, cited_by_count cites, summary_stats.h_index h,
               {num('last_known_institutions[1].id', 'I')} inst,
               list_max(list_transform(list_filter(counts_by_year, lambda x: x.works_count > 0), lambda x: x.year)) last_year,
               {top_topics('topics', TOPICS_PER_AUTHOR)} topics
        from {src} where works_count >= {MIN_WORKS} and len(last_known_institutions) > 0""",
}


def run(c, sql, tries=5):
    for attempt in range(tries):
        try:
            return c.execute(sql)
        except duckdb.IOException as e:  # network hiccups on multi-GB pulls
            log('  retry', str(e)[:160])
            time.sleep(5 * (attempt + 1))
    raise SystemExit('gave up: ' + sql[:200])


def extract(only=None):
    c = con()
    snap = {}
    for entity, sql in EXTRACTS.items():
        if only and entity not in only:
            continue
        m, urls = manifest(entity)
        snap[entity] = {'snapshot_date': m['date'], 'snapshot_records': m['record_count']}
        src = lambda u: 'read_parquet(' + json.dumps(u).replace('"', "'") + ', union_by_name=true)'
        if entity != 'authors':
            out = f'{RAW}/{entity}.parquet'
            if exists(c, out):
                log('skip', entity, '(exists)')
                continue
            log('extract', entity, f"{m['record_count']:,} records")
            run(c, f"copy ({sql(src(urls))}) to '{out}' (format parquet, compression zstd)")
            continue
        # 50 GB of wide nested columns: a few source files at a time, each batch its own object
        step = 12
        for i in range(0, len(urls), step):
            out = f'{RAW}/authors/part_{i:05d}.parquet'
            if exists(c, out) or exists(c, f'{RAW}/authors/part_all.parquet'):
                continue
            run(c, f"copy ({sql(src(urls[i:i + step]))}) to '{out}' (format parquet, compression zstd)")
            log(f'  authors {min(i + step, len(urls))}/{len(urls)} files')
    if not only:
        c.execute('create table s(j varchar)')
        c.execute('insert into s values (?)', [json.dumps(snap)])
        c.execute(f"copy s to '{RAW}/snapshot.parquet' (format parquet)")


# ---------------------------------------------------------------- homepages
# Wikidata through the QLever mirror: the official endpoint cuts this answer off mid-stream and rate-limits hard
QLEVER = 'https://qlever.dev/api/wikidata'


def sparql_tsv(q):
    req = urllib.request.Request(QLEVER + '?' + urllib.parse.urlencode({'query': q}),
                                 headers={'User-Agent': 'academia-atlas-build/0.1', 'Accept': 'text/tab-separated-values'})
    with urllib.request.urlopen(req, timeout=180) as r:
        lines = r.read().decode('utf-8', 'replace').splitlines()[1:]
    return [tuple(x.strip('"<>') for x in ln.split('\t')) for ln in lines if '\t' in ln]


def homepages():
    """Personal homepages for academics, from sources that state them explicitly.
    Wikidata: people with an ORCID (P496) and an official website (P856), joined on ORCID — exact.
    CSRankings: faculty homepages, joined on normalised name + institution — only unique matches kept."""
    c = con()
    out = f'{RAW}/homepages_wikidata.parquet'
    if not exists(c, out):
        rows = sparql_tsv('PREFIX wdt: <http://www.wikidata.org/prop/direct/> SELECT ?o ?u WHERE { ?p wdt:P496 ?o ; wdt:P856 ?u }')
        if rows:  # never store an empty answer
            c.execute('create table h(orcid varchar, url varchar)')
            c.executemany('insert into h values (?, ?)', rows)
            c.execute(f"copy (select orcid, min(url) url from h where url like 'http%' group by 1) to '{out}' (format parquet)")
            log('wrote', out, len(rows))
    out = f'{RAW}/homepages_csrankings.parquet'
    if not exists(c, out):
        urls = [f'https://raw.githubusercontent.com/emeryberger/CSrankings/gh-pages/csrankings-{ch}.csv' for ch in 'abcdefghijklmnopqrstuvwxyz']
        c.execute(f"""copy (select name, affiliation, homepage, scholarid
                     from read_csv({json.dumps(urls)}, header=true, all_varchar=true, union_by_name=true, ignore_errors=true)
                     where homepage like 'http%') to '{out}' (format parquet)""".replace('"', "'"))
        log('wrote', out)


# ---------------------------------------------------------------- derive the serving layout
def derive():
    c = con()
    R = lambda e: f"'{RAW}/{e}.parquet'"
    put = lambda sql, name, extra='': c.execute(f"copy ({sql}) to '{V1}/{name}.parquet' (format parquet, compression zstd{extra})")
    inline = "array_to_string(list_transform(topics, lambda x: x.t || ':' || x.n), ',')"
    norm = lambda x: f"lower(strip_accents({x}))"

    # lineage of every topic
    c.execute(f"""create table tp as select t.id topic, t.parent subfield, s.parent field, f.parent domain
                  from {R('topics')} t join {R('subfields')} s on s.id = t.parent join {R('fields')} f on f.id = s.parent""")

    # ---- people: one pass over the extract into a flat scratch file, then every layout reads that
    flat = os.path.join(SCRATCH, 'people.parquet')
    local = os.path.join(ROOT, 'data', 'raw', 'authors.parquet')  # left over from an earlier local run, if any
    authors = f"'{local}'" if os.path.exists(local) else f"read_parquet('{RAW}/authors/*.parquet')"
    log('flatten people from', authors[:60])
    c.execute(f"""copy (select a.id, name, {norm('name')} norm, orcid, inst, works, cites, h, last_year, a.topics[1].t topic, tp.subfield,
                         {inline} topics, a.topics[1].n n1, a.topics[2].t t2, a.topics[2].n n2, a.topics[3].t t3, a.topics[3].n n3
                  from {authors} a left join tp on tp.topic = a.topics[1].t) to '{flat}' (format parquet, compression zstd)""")
    P = f"'{flat}'"
    n_people = c.execute(f'select count(*) from {P}').fetchone()[0]
    log('people', f'{n_people:,}')

    # homepages: Wikidata on ORCID (exact); CSRankings on normalised name + institution, unique on both sides
    c.execute(f"""create table hp as select id, arg_min(url, pri) homepage, arg_min(src, pri) homepage_src from (
        select a.id, w.url, 'wikidata' src, 1 pri from {P} a join {R('homepages_wikidata')} w on w.orcid = a.orcid
        union all
        select id, homepage, 'csrankings', 2 from (
            select a.id, cs.homepage, count(*) over (partition by cs.name, cs.affiliation) k1, count(*) over (partition by a.id) k2
            from {R('homepages_csrankings')} cs
            join {R('institutions')} i on {norm('i.name')} = {norm('cs.affiliation')}
            join {P} a on a.inst = i.id and a.norm = {norm("regexp_replace(cs.name, '\\s+\\d{4}$', '')")}) where k1 = 1 and k2 = 1
        ) group by id""")
    log('homepages', c.execute('select homepage_src, count(*) from hp group by 1').fetchall())
    c.execute(f'create table inst_name as select id, name from {R("institutions")}')
    # the short record shown in every list of people
    CARD = 'p.id, p.name, p.inst, i.name inst_name, p.works, p.cites, p.h, p.last_year, p.topic, hp.homepage'
    FROM = f'{P} p left join hp on hp.id = p.id left join inst_name i on i.id = p.inst'
    RG = ', row_group_size 4096'
    for k in range(SHARDS):
        put(f"select p.id, p.name, p.orcid, p.inst, p.works, p.cites, p.h, p.last_year, p.topic, p.subfield, p.topics, hp.homepage, hp.homepage_src "
            f"from {P} p left join hp on hp.id = p.id where p.id % {SHARDS} = {k} order by p.id", f'people/by_id/{k:02d}', RG)
        put(f"select p.inst key, {CARD} from {FROM} where p.inst % {SHARDS} = {k} order by p.inst, p.h desc", f'people/by_inst/{k:02d}', RG)
        put(f"""select x.t key, x.n, {CARD} from (select *, unnest([{{'t': topic, 'n': n1}}, {{'t': t2, 'n': n2}}, {{'t': t3, 'n': n3}}]) x from {P}) p
                left join hp on hp.id = p.id left join inst_name i on i.id = p.inst
                where x.t is not null and x.n > 0 and x.t % {SHARDS} = {k} order by x.t, x.n desc""", f'people/by_topic/{k:02d}', RG)
        # name search: one row per (first three letters of a name word, person)
        put(f"""select key, p.norm, {CARD} from (select distinct id, tok[1:3] key from (select id, unnest(regexp_split_to_array(norm, '[^\\p{{L}}\\p{{N}}]+')) tok from {P})
                                                 where len(tok) >= 2 and hash(tok[1:3]) % {SHARDS} = {k}) t
                join {P} p on p.id = t.id left join hp on hp.id = p.id left join inst_name i on i.id = p.inst
                order by key, p.h desc""", f'people/by_name/{k:02d}', RG)
        log(f'  people shard {k + 1}/{SHARDS}')
    put(f"""select p.subfield key, {CARD} from {FROM} where p.h >= 10 and p.subfield is not null
            qualify row_number() over (partition by p.subfield order by p.h desc) <= 1000 order by p.subfield, p.h desc""", 'people_top_subfield')
    c.execute(f'create table pc_topic as select topic, count(*) n from {P} where topic is not null group by 1')
    c.execute(f'create table pc_inst as select inst, count(*) n from {P} group by 1')
    counts = {'author': n_people,
              'author_orcid': c.execute(f'select count(orcid) from {P}').fetchone()[0],
              'author_homepage': c.execute('select count(*) from hp').fetchone()[0]}
    os.remove(flat)

    # ---- small tables
    log('small tables')
    put(f"select slug, name, description, 't' || topic topic, score, works, cites from {R('keywords')} order by topic, cites desc", 'keywords')
    put(f"""select s.id, name, type, issn_l issn, publisher, country, homepage, works, cites, h, impact,
                   is_oa::int is_oa, in_doaj::int in_doaj, is_core::int is_core, first_year, last_year, apc_usd,
                   't' || tp.topic topic, 's' || tp.subfield subfield, 'f' || tp.field field, 'd' || tp.domain domain, {inline} topics
            from {R('sources')} s left join tp on tp.topic = s.topics[1].t""", 'sources')
    put(f"select x.t topic, x.n, id source from (select id, unnest(topics) x from {R('sources')}) where x.t is not null and x.n > 0 order by 1, 2 desc", 'source_topic')
    put(f"""select i.id, name, type, country, city, region, lat, lon, homepage, ror, wikipedia, works, cites, h, status, {inline} topics,
                   coalesce(pc.n, 0) n_people from {R('institutions')} i left join pc_inst pc on pc.inst = i.id""", 'institutions')
    put(f"select x.t topic, x.n, id institution from (select id, unnest(topics) x from {R('institutions')}) where x.t is not null and x.n > 0 order by 1, 2 desc", 'institution_topic')
    put(f"""select code, sum(i) institutions, sum(s) sources, sum(p) people from (
              select i.country code, count(*) i, 0 s, coalesce(sum(pc.n), 0) p from {R('institutions')} i left join pc_inst pc on pc.inst = i.id where i.country is not null group by 1
              union all select country, 0, count(*), 0 from {R('sources')} where country is not null group by 1) group by 1""", 'countries')

    # the tree, with counts rolled up from the leaves
    c.execute(f"""create table leaf as select t.id topic,
            coalesce((select count(*) from {R('keywords')} k where k.topic = t.id), 0) n_keywords,
            coalesce((select count(*) from {R('sources')} s where s.topics[1].t = t.id), 0) n_sources,
            coalesce((select n from pc_topic p where p.topic = t.id), 0) n_people from {R('topics')} t""")
    c.execute('create table roll as select tp.*, n_keywords, n_sources, n_people from tp join leaf on leaf.topic = tp.topic')
    cols = 'name, description, works, cites, wikipedia'
    agg = lambda k: f"(select {k} k, sum(n_keywords) n_keywords, sum(n_sources) n_sources, sum(n_people) n_people from roll group by 1) r on r.k = d.id"
    put(f"""
      select 'd' || d.id id, 0 level, null parent, {cols}, (select count(*) from {R('fields')} x where x.parent = d.id) children, n_keywords, n_sources, n_people
        from {R('domains')} d join {agg('domain')}
      union all select 'f' || d.id, 1, 'd' || d.parent, {cols}, (select count(*) from {R('subfields')} x where x.parent = d.id), n_keywords, n_sources, n_people
        from {R('fields')} d join {agg('field')}
      union all select 's' || d.id, 2, 'f' || d.parent, {cols}, (select count(*) from {R('topics')} x where x.parent = d.id), n_keywords, n_sources, n_people
        from {R('subfields')} d join {agg('subfield')}
      union all select 't' || d.id, 3, 's' || d.parent, {cols}, 0, n_keywords, n_sources, n_people
        from {R('topics')} d join leaf on leaf.topic = d.id""", 'nodes')

    for t, e in (('keyword', 'keywords'), ('source', 'sources'), ('institution', 'institutions'), ('domains', 'domains'), ('fields', 'fields'), ('subfields', 'subfields'), ('topics', 'topics')):
        counts[t] = c.execute(f'select count(*) from {R(e)}').fetchone()[0]
    counts['source_homepage'] = c.execute(f'select count(homepage) from {R("sources")}').fetchone()[0]
    counts['institution_homepage'] = c.execute(f'select count(homepage) from {R("institutions")}').fetchone()[0]
    try:
        snap = json.loads(c.execute(f"select j from '{RAW}/snapshot.parquet'").fetchone()[0])
    except Exception:
        snap = json.loads(c.execute(f"select content from read_text('{RAW}/snapshot.json')").fetchone()[0])
    c.execute('create table meta(k varchar, v varchar)')
    c.executemany('insert into meta values (?, ?)', [('snapshot', json.dumps(snap)), ('counts', json.dumps(counts)), ('author_rule', AUTHOR_RULE),
                                                     ('built', time.strftime('%Y-%m-%d')), ('shards', str(SHARDS))])
    c.execute(f"copy meta to '{V1}/meta.parquet' (format parquet)")
    shutil.rmtree(SCRATCH, ignore_errors=True)
    log('done', counts)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    only = sys.argv[2:] or None
    if cmd in ('extract', 'all'):
        extract(only)
    if cmd in ('homepages', 'all'):
        homepages()
    if cmd in ('derive', 'all'):
        derive()
