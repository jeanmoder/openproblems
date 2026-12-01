# Used on 2026-11-27 for the searches in search_log.md. Run from a scratch folder: results go to ./search/ (and ./api/ for
# openalex_cites.py), and every query is appended to ./search/log.jsonl, which became data/search_log.jsonl.
"""PubMed esearch + esummary. Usage: pubmed_search.py <label> <query>"""
import sys, json, time, datetime, requests, warnings
warnings.filterwarnings('ignore')
label, query = sys.argv[1], sys.argv[2]
UA = {'User-Agent': 'research-script/1.0'}
base = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'
r = requests.get(base + 'esearch.fcgi', params={'db': 'pubmed', 'term': query, 'retmax': 500, 'retmode': 'json', 'sort': 'pub_date'}, headers=UA, timeout=60)
r.raise_for_status()
d = r.json()['esearchresult']
count = int(d['count']); ids = d['idlist']
rows = []
for i in range(0, len(ids), 150):
    time.sleep(0.4)
    s = None
    for attempt in range(5):
        resp = requests.post(base + 'esummary.fcgi', data={'db': 'pubmed', 'id': ','.join(ids[i:i+150]), 'retmode': 'json'}, headers=UA, timeout=60)
        try:
            s = resp.json()['result']; break
        except Exception:
            time.sleep(2 + 2 * attempt)
    if s is None:
        raise SystemExit('esummary failed: ' + resp.text[:200])
    for pid in ids[i:i+150]:
        x = s.get(pid, {})
        doi = next((a['value'] for a in x.get('articleids', []) if a.get('idtype') == 'doi'), None)
        rows.append({'pmid': pid, 'title': x.get('title'), 'journal': x.get('source'), 'pubdate': x.get('pubdate'), 'doi': doi})
with open(f'search/pubmed_{label}.jsonl', 'w', encoding='utf-8') as f:
    for x in rows:
        f.write(json.dumps(x, ensure_ascii=False) + '\n')
with open('search/log.jsonl', 'a', encoding='utf-8') as f:
    f.write(json.dumps({'when': datetime.datetime.utcnow().isoformat(timespec='seconds') + 'Z', 'engine': 'PubMed E-utilities esearch',
                        'label': label, 'query': query, 'hit_count': count, 'retrieved': len(rows)}, ensure_ascii=False) + '\n')
print(label, 'count', count, 'retrieved', len(rows))
for x in rows:
    print(f"  {x['pubdate']} PMID:{x['pmid']} doi:{x['doi']} | {(x['title'] or '')[:160]} | {x['journal']}")
