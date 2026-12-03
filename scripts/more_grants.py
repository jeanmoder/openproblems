# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.1", "certifi"]
# ///
"""openproblems — grant records that the OpenAlex awards snapshot does not carry, written to S3 (v1/extra.parquet).
  awards     NWO (Netherlands, NWOpen API, CC0) · research.fi (Finland: Research Council of Finland and foundations)
  proposals  Zenodo records deposited as "proposal" that mention a grant · Open Grants (ogrants.org, self-submitted)
Proposals are whatever their authors chose to publish: funded and unfunded are mixed and the outcome is usually not stated.
  uv run scripts/more_grants.py
"""
import html, io, json, os, re, ssl, time, urllib.parse, urllib.request, zipfile
import certifi, duckdb

BUCKET = os.environ['ACADEMIA_BUCKET']
urllib.request.install_opener(urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where()))))


def get(url, data=None, headers=None):
    for attempt in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data=data, headers={'User-Agent': 'openproblems-build/0.1', **(headers or {})}), timeout=120).read()
        except Exception as e:
            if attempt == 4:
                raise
            time.sleep(4 * (attempt + 1))


def nwo():
    rows, page = [], 1
    while True:
        d = json.loads(get(f'https://nwopen-api.nwo.nl/NWOpen-API/api/Projects?page={page}&per_page=500'))
        for p in d['projects']:
            lead = next((m for m in p.get('project_members') or [] if (m.get('role') or '').lower().startswith('project leader')), None) or ((p.get('project_members') or [None])[0])
            name = ' '.join(x for x in [(lead or {}).get('first_name'), (lead or {}).get('prefix'), (lead or {}).get('last_name')] if x) if lead else None
            rows.append(('award', 'nwo', 'NL', p.get('title'), (p.get('summary_en') or p.get('summary_nl') or '')[:700], name, ((lead or {}).get('organisation') or '').split('||')[0] or None,
                         'Dutch Research Council (NWO)', p.get('funding_scheme'), None, None, (p.get('start_date') or '')[:10] or None, (p.get('end_date') or '')[:10] or None,
                         f"https://www.nwo.nl/en/projects/{p['project_id']}"))
        if page >= d['meta']['pages'] or not d['projects']:
            return rows
        page += 1


def research_fi():
    rows, after = [], None
    while True:
        body = {'size': 1000, 'sort': [{'projectId': 'asc'}]}
        if after is not None:
            body['search_after'] = [after]
        hits = json.loads(get('https://researchfi-api-production.2.rahtiapp.fi/portalapi/funding/_search', json.dumps(body).encode(), {'Content-Type': 'application/json'}))['hits']['hits']
        if not hits:
            return rows
        for h in hits:
            x = h['_source']
            g = lambda *ks: next((str(x[k]).strip() for k in ks if str(x.get(k) or '').strip()), None)
            rows.append(('award', 'research.fi', 'FI', g('projectNameEn', 'projectNameFi', 'projectNameUnd'), (g('projectDescriptionEn', 'projectDescriptionFi') or '')[:700], None, None,
                         g('funderNameEn', 'funderNameFi'), None, x.get('amount_in_EUR'), 'EUR', g('projectStartDate', 'fundingStartDate'), g('projectEndDate', 'fundingEndDate'),
                         f"https://research.fi/en/results/funding/{x['projectId']}"))
        after = hits[-1]['sort'][0]


def zenodo():
    rows, page = [], 1
    while True:
        q = urllib.parse.urlencode({'type': 'publication', 'subtype': 'proposal', 'q': 'grant OR funding OR proposal', 'size': 25, 'page': page, 'sort': 'mostrecent'})
        hits = json.loads(get('https://zenodo.org/api/records?' + q))['hits']['hits']
        for r in hits:
            m = r['metadata']
            cr = m.get('creators') or [{}]
            funder = ((m.get('grants') or [{}])[0].get('funder') or {}).get('name')
            summary = html.unescape(re.sub(r'<[^>]+>', ' ', m.get('description') or ''))[:700]
            rows.append(('proposal', 'zenodo', None, m.get('title'), summary, '; '.join(c.get('name', '') for c in cr[:6]), cr[0].get('affiliation'),
                         funder, None, None, None, (m.get('publication_date') or '')[:10] or None, None, r['links'].get('self_html')))
        if len(hits) < 25 or page >= 400:
            return rows
        page += 1
        time.sleep(1.1)


def ogrants():
    z = zipfile.ZipFile(io.BytesIO(get('https://codeload.github.com/weecology/ogrants/zip/refs/heads/main')))
    rows = []
    for n in z.namelist():
        if '/_grants/' not in n or not n.endswith('.md'):
            continue
        fm = z.read(n).decode('utf-8', 'replace').split('---')
        if len(fm) < 3:
            continue
        f = {k.strip().lower(): v.strip().strip('"\'') for k, _, v in (ln.partition(':') for ln in fm[1].splitlines()) if _}
        link = f.get('link') or f.get('url') or ''
        rows.append(('proposal', 'open grants', None, f.get('title'), (f.get('status') or '') and 'status: ' + f['status'], f.get('author'), None, f.get('funder'), f.get('program'), None, None,
                     f.get('year') and f['year'][:4] + '-01-01', None, link if link.startswith('http') else 'https://www.ogrants.org/'))
    return rows


rows = []
for name, fn in (('nwo', nwo), ('research.fi', research_fi), ('zenodo', zenodo), ('open grants', ogrants)):
    try:
        got = [r for r in fn() if r[3]]
    except Exception as e:
        print(name, 'FAILED', str(e)[:160], flush=True)
        continue
    print(name, len(got), flush=True)
    rows += got
c = duckdb.connect()
c.execute('install httpfs; load httpfs; install aws; load aws')
c.execute(f"create secret s3 (type s3, provider credential_chain, region '{os.environ.get('ACADEMIA_REGION', 'us-east-2')}')")
c.execute('create table t(kind varchar, source varchar, country varchar, title varchar, summary varchar, people varchar, org varchar, funder varchar, scheme varchar, amount double, currency varchar, starts varchar, ends varchar, url varchar)')
c.executemany('insert into t values (?,?,?,?,?,?,?,?,?,?,?,?,?,?)', rows)
c.execute(f"copy (select *, '{time.strftime('%Y-%m-%d')}' fetched from t) to 's3://{BUCKET}/v1/extra.parquet' (format parquet, compression zstd)")
print(c.execute(f"select kind, source, count(*), count_if(ends >= cast(current_date as varchar)) running from 's3://{BUCKET}/v1/extra.parquet' group by all order by all").fetchall())
