# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.1", "certifi"]
# ///
"""openproblems — conference series and their websites (Wikidata series with an official site; DBLP's computing conferences) -> v1/conf_site.parquet
  uv run scripts/conf_sites.py"""
import os, re, ssl, urllib.parse, urllib.request
import certifi, duckdb

BUCKET = os.environ['ACADEMIA_BUCKET']
ctx = ssl.create_default_context(cafile=certifi.where())


def qlever(api, q):
    req = urllib.request.Request(f'https://qlever.dev/api/{api}?' + urllib.parse.urlencode({'query': q}), headers={'Accept': 'text/tab-separated-values', 'User-Agent': 'openproblems-build/0.1'})
    lines = urllib.request.urlopen(req, timeout=180, context=ctx).read().decode('utf-8', 'replace').splitlines()[1:]
    return [[re.sub(r'^"(.*)"(@\w+|\^\^.*)?$', r'\1', c).strip('<>') for c in ln.split('\t')] for ln in lines]


WD = 'PREFIX wd: <http://www.wikidata.org/entity/> PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> '
rows = [(r[1], r[2] if len(r) > 2 and r[2].startswith('http') else None, r[0], 'wikidata')
        for r in qlever('wikidata', WD + "SELECT ?c ?l ?u WHERE { ?c wdt:P31/wdt:P279* wd:Q47258130 . ?c rdfs:label ?l . FILTER(LANG(?l)='en') OPTIONAL { ?c wdt:P856 ?u } }")]
rows += [(r[1], None, r[0].replace('/streams/', '/db/'), 'dblp')
         for r in qlever('dblp', 'PREFIX dblp: <https://dblp.org/rdf/schema#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> SELECT ?s ?l WHERE { ?s a dblp:Conference . ?s rdfs:label ?l }')]
assert len(rows) > 1000, 'registries returned too little; not overwriting'
c = duckdb.connect()
c.execute('install httpfs; load httpfs; install aws; load aws')
c.execute(f"create secret s3 (type s3, provider credential_chain, region '{os.environ.get('ACADEMIA_REGION', 'us-east-2')}')")
c.execute('create table cs(name varchar, url varchar, ref varchar, origin varchar)')
c.executemany('insert into cs values (?,?,?,?)', rows)
c.execute(f"copy (select name, max(url) url, ref, origin from cs group by all) to 's3://{BUCKET}/v1/conf_site.parquet' (format parquet)")
print(c.execute(f"select origin, count(*), count(url) from 's3://{BUCKET}/v1/conf_site.parquet' group by 1").fetchall())
