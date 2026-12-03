# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.1", "certifi"]
# ///
"""academia — funding calls that are open or announced right now, written to S3.

Public feeds, each read in full: grants.gov and the EU Funding & Tenders portal (open and forthcoming, with deadlines),
the NIH Guide and research.fi (open, with deadlines), and announcement feeds from UKRI, NSF and ANR.
Rejected and pending applications are not here: no funder publishes them.

  uv run scripts/calls.py
"""
import json, os, ssl, time, urllib.parse, urllib.request, uuid
import certifi, duckdb

UA = {'User-Agent': 'academia-atlas-build/0.1'}


def grants_gov():
    rows, start = [], 0
    while True:
        req = urllib.request.Request('https://api.grants.gov/v1/api/search2', method='POST', headers={**UA, 'Content-Type': 'application/json'},
                                     data=json.dumps({'rows': 500, 'startRecordNum': start, 'oppStatuses': 'posted|forecasted'}).encode())
        d = json.load(urllib.request.urlopen(req, timeout=90))['data']
        for h in d['oppHits']:
            us = lambda s: time.strftime('%Y-%m-%d', time.strptime(s, '%m/%d/%Y')) if s else None
            rows.append(('grants.gov', h['id'], h['title'], h.get('agency'), 'US', us(h.get('openDate')), us(h.get('closeDate')),
                         'open' if h.get('oppStatus') == 'posted' else 'forthcoming', h.get('number'), f"https://www.grants.gov/search-results-detail/{h['id']}"))
        start += 500
        if start >= d['hitCount']:
            return rows


def eu():
    rows, page = [], 1
    statuses = {'31094501': 'forthcoming', '31094502': 'open'}  # EU Funding & Tenders Facet API
    query = {'bool': {'must': [{'terms': {'type': ['1', '2', '8']}}, {'terms': {'status': list(statuses)}}]}}
    while True:
        b = uuid.uuid4().hex
        part = lambda name, val: f'--{b}\r\nContent-Disposition: form-data; name="{name}"; filename="blob"\r\nContent-Type: application/json\r\n\r\n{json.dumps(val)}\r\n'
        body = (part('query', query) + part('languages', ['en']) + f'--{b}--\r\n').encode()
        url = 'https://api.tech.ec.europa.eu/search-api/prod/rest/search?' + urllib.parse.urlencode({'apiKey': 'SEDIA', 'text': '***', 'pageSize': 100, 'pageNumber': page})
        d = json.load(urllib.request.urlopen(urllib.request.Request(url, data=body, method='POST', headers={**UA, 'Content-Type': f'multipart/form-data; boundary={b}'}), timeout=90))
        for r in d.get('results') or []:
            m = r.get('metadata') or {}
            one = lambda k: (m.get(k) or [None])[0]
            ident = one('identifier')
            status = statuses.get(one('status'))
            if not ident or not status:
                continue
            rows.append(('eu', ident, one('title') or r.get('summary') or ident, 'European Commission', 'EU', (one('startDate') or '')[:10] or None, (one('deadlineDate') or '')[:10] or None,
                         status, one('callIdentifier') or ident,
                         r.get('url') or f'https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/topic-details/{ident}'))
        if page * 100 >= (d.get('totalResults') or 0) or not d.get('results'):
            return rows
        page += 1


def get(url, data=None, headers=None):
    return urllib.request.urlopen(urllib.request.Request(url, data=data, headers={**UA, **(headers or {})}), timeout=90).read()


def rss(feed, funder, region, urls):
    """a feed of announcements: no status or deadline fields, so every item is listed as open with its publication date"""
    import email.utils, xml.etree.ElementTree as ET
    rows = []
    for url in urls:
        try:
            root = ET.fromstring(get(url, headers={'Accept': 'application/rss+xml, application/xml'}))
        except Exception as e:
            print('  ', feed, 'stopped at', url, str(e)[:80]); break
        items = root.findall('.//item')
        if not items:
            break
        for it in items:
            t, link, pub = (it.findtext('title') or '').strip(), (it.findtext('link') or '').strip(), it.findtext('pubDate')
            if not t or not link:
                continue
            try:
                opens = email.utils.parsedate_to_datetime(pub).strftime('%Y-%m-%d') if pub else None
            except Exception:
                opens = None
            rows.append((feed, link[-120:], t[:300], funder, region, opens, None, 'open', None, link))
    return rows


def nih_guide():
    rows, start = [], 0
    while True:
        q = urllib.parse.urlencode({'perpage': 100, 'sort': 'reldate:desc', 'from': start, 'type': 'active', 'parentic': 'all', 'primaryic': 'all', 'activitycodes': 'all', 'doctype': 'all',
                                    'parentfoa': 'all', 'daterange': '01021991-' + time.strftime('%m%d%Y'), 'clinicaltrials': 'all', 'fields': 'all', 'spons': 'true', 'query': ''})
        hits = json.loads(get('https://search.grants.nih.gov/guide/api/data?' + q))['data']['hits']
        for h in hits['hits']:
            x = h['_source']
            kind = 'pa-files' if x['docnum'].startswith('PA') else 'rfa-files' if x['docnum'].startswith('RFA') else 'notice-files'
            rows.append(('nih guide', x['docnum'], x['title'], 'NIH ' + (x.get('primaryIC') or ''), 'US', (x.get('reldate') or '')[:10] or None, (x.get('expdate') or '')[:10] or None, 'open', x['docnum'],
                         f"https://grants.nih.gov/grants/guide/{kind}/{x['docnum']}.html"))
        start += 100
        if start >= hits['total'] or not hits['hits']:
            return rows


def research_fi():
    body = json.dumps({'size': 500, 'query': {'range': {'callProgrammeDueDate': {'gte': 'now', 'lt': '2099-01-01'}}}}).encode()
    hits = json.loads(get('https://researchfi-api-production.2.rahtiapp.fi/portalapi/funding-call/_search', body, {'Content-Type': 'application/json'}))['hits']['hits']
    return [('research.fi', str(x['id']), (x.get('nameEn') or x.get('nameFi') or '').strip()[:300], (x.get('call_name_details_en') or x.get('call_name_details_fi') or 'Finland').strip(), 'FI',
             x.get('callProgrammeOpenDate'), x.get('callProgrammeDueDate'), 'open', x.get('local_identifier'),
             x.get('applicationURL_en') or x.get('applicationURL_fi') or f"https://research.fi/en/results/funding-call/{x['id']}") for x in (h['_source'] for h in hits)]


FEEDS = (('grants.gov', grants_gov), ('eu', eu), ('nih guide', nih_guide), ('research.fi', research_fi),
         ('ukri', lambda: rss('ukri', 'UK Research and Innovation', 'UK', [f'https://www.ukri.org/opportunity/feed/?paged={i}' for i in range(1, 12)])),
         ('nsf', lambda: rss('nsf', 'National Science Foundation', 'US', ['https://www.nsf.gov/rss/rss_www_funding_pgm_annc_inf.xml'])),
         ('anr', lambda: rss('anr', 'Agence Nationale de la Recherche', 'FR', ['https://anr.fr/rss/?aap'])))


def main():
    bucket = os.environ['ACADEMIA_BUCKET']
    region = os.environ.get('ACADEMIA_REGION', 'us-east-2')
    urllib.request.install_opener(urllib.request.build_opener(urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where()))))
    rows = []
    for name, feed in FEEDS:
        try:
            got = feed()
        except Exception as e:  # one portal being down must not lose the others
            print(name, 'FAILED', str(e)[:120], flush=True)
            continue
        print(name, len(got), flush=True)
        rows += got
    c = duckdb.connect()
    c.execute('install httpfs; load httpfs; install aws; load aws')
    c.execute(f"create secret s3 (type s3, provider credential_chain, region '{region}')")
    c.execute('create table calls(feed varchar, id varchar, title varchar, funder varchar, region varchar, opens varchar, closes varchar, status varchar, number varchar, url varchar)')
    c.executemany('insert into calls values (?,?,?,?,?,?,?,?,?,?)', rows)
    c.execute(f"copy (select distinct on (feed, id) *, '{time.strftime('%Y-%m-%d')}' fetched from calls) to 's3://{bucket}/v1/calls.parquet' (format parquet)")
    print(c.execute(f"select feed, status, count(*) from 's3://{bucket}/v1/calls.parquet' group by all order by all").fetchall())


if __name__ == '__main__':
    main()
