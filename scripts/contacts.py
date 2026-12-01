# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.1", "certifi"]
# ///
"""openproblems — extra ways to reach people, keyed by ORCID, written to S3 (v1/contact.parquet).
  DBLP      homepages of computer scientists
  Wikidata  e-mail addresses (P968) and Google Scholar ids (P1960) that are stated on the person's item
Everything else about a person (bio, links, public e-mail) is read live from their ORCID record by the server.
  uv run scripts/contacts.py
"""
import os, ssl, urllib.parse, urllib.request
import certifi, duckdb

BUCKET = os.environ['ACADEMIA_BUCKET']
ctx = ssl.create_default_context(cafile=certifi.where())
WD = 'PREFIX wdt: <http://www.wikidata.org/prop/direct/> SELECT ?o ?u WHERE { ?p wdt:P496 ?o ; wdt:%s ?u }'


def rows(api, q, kind):
    req = urllib.request.Request(f'https://qlever.dev/api/{api}?' + urllib.parse.urlencode({'query': q}), headers={'Accept': 'text/tab-separated-values', 'User-Agent': 'openproblems-build/0.1'})
    out = []
    for ln in urllib.request.urlopen(req, timeout=180, context=ctx).read().decode('utf-8', 'replace').splitlines()[1:]:
        o, _, u = ln.partition('\t')
        o, u = o.strip('"<>').replace('https://orcid.org/', ''), u.strip('"<>').replace('mailto:', '')
        if o and u and 'dblp.org' not in u:
            out.append((o, kind, u))
    print(kind, len(out), flush=True)
    return out


data = (rows('dblp', 'PREFIX dblp: <https://dblp.org/rdf/schema#> SELECT ?o ?u WHERE { ?p dblp:orcid ?o ; dblp:primaryHomepage ?u }', 'homepage')
        + rows('wikidata', WD % 'P968', 'email') + rows('wikidata', WD % 'P1960', 'scholar'))
c = duckdb.connect()
c.execute('install httpfs; load httpfs; install aws; load aws')
c.execute(f"create secret s3 (type s3, provider credential_chain, region '{os.environ.get('ACADEMIA_REGION', 'us-east-2')}')")
c.execute('create table t(orcid varchar, kind varchar, value varchar)')
c.executemany('insert into t values (?,?,?)', data)
c.execute(f"""copy (select orcid, min(value) filter (where kind = 'homepage') homepage, min(value) filter (where kind = 'email' and value like '%@%') email,
                           min(value) filter (where kind = 'scholar') scholar from t group by 1) to 's3://{BUCKET}/v1/contact.parquet' (format parquet)""")
print(c.execute(f"select count(*), count(homepage), count(email), count(scholar) from 's3://{BUCKET}/v1/contact.parquet'").fetchall())
