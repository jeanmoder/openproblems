# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.1", "certifi"]
# ///
"""openproblems — how researchers describe themselves: the ORCID Public Data File (CC0), streamed, never stored locally.

One 57 GB tar.gz of one XML per researcher. Read as a stream; from each record keep only what the person
wrote about themselves and made public: keywords, biography, links, e-mail, and their current department and job title.
Written to s3://<bucket>/v1/orcid/part-NNNN.parquet every 250k kept records, so partial runs are usable.
A gzip stream cannot be resumed mid-way: a restart skips the parts already written by counting records.

  nohup uv run scripts/orcid_bulk.py > data/orcid.log 2>&1 &
"""
import html, os, re, ssl, sys, tarfile, time, urllib.request
import certifi, duckdb

BUCKET = os.environ['ACADEMIA_BUCKET']
OUT = f's3://{BUCKET}/v1/orcid'
ARTICLE = 'https://api.figshare.com/v2/articles/34697766'   # ORCID Public Data File 2026
PART = 250_000
ctx = ssl.create_default_context(cafile=certifi.where())
R = lambda p: re.compile(p, re.S)
ORCID, KW, BIO = R(r'<common:path>(\d{4}-\d{4}-\d{4}-\d{3}[\dX])</common:path>'), R(r'<keyword:content>(.*?)</keyword:content>'), R(r'<personal-details:content>(.*?)</personal-details:content>')
URL = R(r'<researcher-url:url-name>(.*?)</researcher-url:url-name>\s*<researcher-url:url>(.*?)</researcher-url:url>')
MAIL, EMP = R(r'<email:email>(.*?)</email:email>'), R(r'<employment:employment-summary.*?</employment:employment-summary>')
DEPT, ROLE, ORG, END = R(r'<common:department-name>(.*?)</common:department-name>'), R(r'<common:role-title>(.*?)</common:role-title>'), R(r'<common:organization>\s*<common:name>(.*?)</common:name>'), R(r'<common:end-date>')
u = lambda s: ' '.join(html.unescape(s or '').split())

import json
files = json.load(urllib.request.urlopen(ARTICLE, timeout=60, context=ctx))['files']
src = next(f['download_url'] for f in files if 'summaries' in f['name'])
c = duckdb.connect()
c.execute('install httpfs; load httpfs; install aws; load aws')
c.execute(f"create secret s3 (type s3, provider credential_chain, region '{os.environ.get('ACADEMIA_REGION', 'us-east-2')}')")
try:
    have = c.execute(f"select count(*) from glob('{OUT}/part-*.parquet')").fetchone()[0]
except Exception:
    have = 0
skip = have * PART
print(time.strftime('%H:%M:%S'), 'parts already written:', have, flush=True)

rows, seen, kept, part = [], 0, 0, have


def flush():
    global rows, part
    c.execute('create or replace table t(orcid varchar, keywords varchar[], bio varchar, urls varchar, emails varchar[], dept varchar, role varchar, org varchar)')
    c.executemany('insert into t values (?,?,?,?,?,?,?,?)', rows)
    c.execute(f"copy (select * from t order by orcid) to '{OUT}/part-{part:04d}.parquet' (format parquet, compression zstd)")
    print(time.strftime('%H:%M:%S'), f'part {part} written; {seen:,} records read, {kept:,} kept', flush=True)
    rows, part = [], part + 1


resp = urllib.request.urlopen(urllib.request.Request(src, headers={'User-Agent': 'openproblems-build/0.1'}), timeout=300, context=ctx)
tar = tarfile.open(fileobj=resp, mode='r|gz')
for m in tar:
    if not m.isfile():
        continue
    seen += 1
    x = tar.extractfile(m).read().decode('utf-8', 'replace')
    o = ORCID.search(x)
    if not o:
        continue
    kws = [u(k) for k in KW.findall(x)]
    bio = u((BIO.search(x) or [None, ''])[1])[:3000]
    urls = [(u(n), u(v)) for n, v in URL.findall(x) if v.strip().lower().startswith('http')]
    mails = [u(e) for e in MAIL.findall(x) if '@' in e]
    emps = EMP.findall(x)
    cur = next((e for e in emps if not END.search(e)), emps[0] if emps else '')
    g = lambda rx: u((rx.search(cur) or [None, ''])[1]) or None
    dept, role, org = g(DEPT), g(ROLE), g(ORG)
    if not (kws or bio or urls or mails or dept or role):
        continue
    kept += 1
    if kept <= skip:   # already in S3 from an earlier run
        continue
    rows.append((o[1], kws[:40], bio or None, json.dumps(urls[:12], ensure_ascii=False) if urls else None, mails[:4], dept, role, org))
    if len(rows) >= PART:
        flush()
if rows:
    flush()
print(time.strftime('%H:%M:%S'), 'done', seen, kept, flush=True)
