# Used on 2026-11-27 for the searches in search_log.md. Run from a scratch folder: results go to ./search/ (and ./api/ for
# openalex_cites.py), and every query is appended to ./search/log.jsonl, which became data/search_log.jsonl.
"""OpenAlex title+abstract boolean search (no key; few calls). Usage: openalex_search.py <label> <search expr> [from_date]"""
import sys, json, datetime, requests, warnings, time
warnings.filterwarnings('ignore')
label, expr = sys.argv[1], sys.argv[2]
frm = sys.argv[3] if len(sys.argv) > 3 else '2022-06-01'
UA = {'User-Agent': 'research-script/1.0'}
rows = []; total = None; page = 1
while True:
    r = requests.get('https://api.openalex.org/works', params={
        'filter': f'title_and_abstract.search:{expr},from_publication_date:{frm}', 'per-page': 200, 'page': page,
        'select': 'id,doi,title,publication_date,type,primary_location'}, headers=UA, timeout=90)
    if r.status_code != 200:
        print('HTTP', r.status_code, r.text[:300]); break
    d = r.json(); total = d['meta']['count']
    for w in d['results']:
        w['venue'] = (((w.pop('primary_location', None) or {}).get('source')) or {}).get('display_name')
        rows.append(w)
    if len(rows) >= total or not d['results'] or page >= 3:
        break
    page += 1; time.sleep(0.5)
with open(f'search/openalex_{label}.jsonl', 'w', encoding='utf-8') as f:
    for w in rows:
        f.write(json.dumps(w, ensure_ascii=False) + '\n')
with open('search/log.jsonl', 'a', encoding='utf-8') as f:
    f.write(json.dumps({'when': datetime.datetime.utcnow().isoformat(timespec='seconds') + 'Z', 'engine': 'OpenAlex API title_and_abstract.search',
                        'label': label, 'query': expr + f' | from_publication_date:{frm}', 'hit_count': total, 'retrieved': len(rows)}, ensure_ascii=False) + '\n')
print(label, 'count', total, 'retrieved', len(rows))
for w in sorted(rows, key=lambda w: w.get('publication_date') or ''):
    print(f"  {w.get('publication_date')} {(w.get('doi') or '').replace('https://doi.org/','')} | {(w.get('title') or '')[:150]} | {(w.get('venue') or '')[:35]}")
