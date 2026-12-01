# Used on 2026-11-27 for the searches in search_log.md. Run from a scratch folder: results go to ./search/ (and ./api/ for
# openalex_cites.py), and every query is appended to ./search/log.jsonl, which became data/search_log.jsonl.
"""Run a Europe PMC query, save all hits (id, source, doi, title, year, journal, abstract) and append to the search log.
Usage: epmc_search.py <label> <query>  (results -> search/epmc_<label>.jsonl; log -> search/log.jsonl)"""
import sys, json, time, datetime, requests, warnings
warnings.filterwarnings('ignore')
label, query = sys.argv[1], sys.argv[2]
UA = {'User-Agent': 'research-script/1.0'}
url = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search'
cursor = '*'
hits = None
rows = []
while True:
    r = requests.get(url, params={'query': query, 'format': 'json', 'resultType': 'core', 'pageSize': 200,
                                  'cursorMark': cursor}, headers=UA, timeout=90)
    r.raise_for_status()
    d = r.json()
    hits = d.get('hitCount')
    res = d.get('resultList', {}).get('result', [])
    for x in res:
        rows.append({'id': x.get('id'), 'source': x.get('source'), 'pmid': x.get('pmid'), 'pmcid': x.get('pmcid'),
                     'doi': x.get('doi'), 'title': x.get('title'), 'year': x.get('pubYear'),
                     'date': x.get('firstPublicationDate'),
                     'journal': (x.get('journalInfo') or {}).get('journal', {}).get('title') or (x.get('bookOrReportDetails') or {}).get('publisher'),
                     'authors': x.get('authorString'), 'isOA': x.get('isOpenAccess'), 'abstract': x.get('abstractText')})
    nxt = d.get('nextCursorMark')
    if not res or not nxt or nxt == cursor or len(rows) >= 3000:
        break
    cursor = nxt
    time.sleep(0.3)
with open(f'search/epmc_{label}.jsonl', 'w', encoding='utf-8') as f:
    for x in rows:
        f.write(json.dumps(x, ensure_ascii=False) + '\n')
with open('search/log.jsonl', 'a', encoding='utf-8') as f:
    f.write(json.dumps({'when': datetime.datetime.utcnow().isoformat(timespec='seconds') + 'Z', 'engine': 'Europe PMC REST search',
                        'label': label, 'query': query, 'hit_count': hits, 'retrieved': len(rows)}, ensure_ascii=False) + '\n')
print(label, 'hitCount', hits, 'retrieved', len(rows))
