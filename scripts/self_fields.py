# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.1", "certifi"]
# ///
"""openproblems — fields of work stated on researchers' Wikidata items (P101), keyed by ORCID -> v1/ref_self/wikidata.parquet
(the larger source, researchers' own ORCID keywords, comes from scripts/orcid_bulk.py; scripts/sql/d/self_field.sql joins both)
  uv run scripts/self_fields.py"""
import os, re, ssl, urllib.parse, urllib.request
import certifi, duckdb

BUCKET = os.environ['ACADEMIA_BUCKET']
q = ('PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> '
     "SELECT ?o ?l WHERE { ?p wdt:P496 ?o ; wdt:P101 ?f . ?f rdfs:label ?l . FILTER(LANG(?l)='en') }")
req = urllib.request.Request('https://qlever.dev/api/wikidata?' + urllib.parse.urlencode({'query': q}), headers={'Accept': 'text/tab-separated-values', 'User-Agent': 'openproblems-build/0.1'})
rows = []
for ln in urllib.request.urlopen(req, timeout=240, context=ssl.create_default_context(cafile=certifi.where())).read().decode('utf-8', 'replace').splitlines()[1:]:
    o, _, l = ln.partition('\t')
    rows.append((o.strip('"'), re.sub(r'^"(.*)"@en$', r'\1', l)))
assert len(rows) > 10000, 'too little returned; not overwriting'
c = duckdb.connect()
c.execute('install httpfs; load httpfs; install aws; load aws')
c.execute(f"create secret s3 (type s3, provider credential_chain, region '{os.environ.get('ACADEMIA_REGION', 'us-east-2')}')")
c.execute('create table t(orcid varchar, term varchar)')
c.executemany('insert into t values (?,?)', rows)
c.execute(f"copy (select distinct * from t) to 's3://{BUCKET}/v1/ref_self/wikidata.parquet' (format parquet)")
print(c.execute('select count(*), count(distinct orcid), count(distinct term) from t').fetchall())
