# Used on 2026-11-27 for the searches in search_log.md. Run from a scratch folder: results go to ./search/ (and ./api/ for
# openalex_cites.py), and every query is appended to ./search/log.jsonl, which became data/search_log.jsonl.
"""Crossref relevance search; saves top N and logs. Usage: crossref_search.py <label> <query> [rows] [filter]"""
import sys, json, datetime, requests, warnings, re
warnings.filterwarnings('ignore')
label, query = sys.argv[1], sys.argv[2]
rows = int(sys.argv[3]) if len(sys.argv) > 3 else 60
flt = sys.argv[4] if len(sys.argv) > 4 else 'from-pub-date:2022-06-01'
UA = {'User-Agent': 'research-script/1.0'}
r = requests.get('https://api.crossref.org/works', params={'query.bibliographic': query, 'rows': rows, 'filter': flt,
                 'select': 'DOI,title,container-title,issued,type,author,score'}, headers=UA, timeout=90)
r.raise_for_status()
m = r.json()['message']
items = m['items']
with open(f'search/crossref_{label}.jsonl', 'w', encoding='utf-8') as f:
    for x in items:
        f.write(json.dumps(x, ensure_ascii=False) + '\n')
with open('search/log.jsonl', 'a', encoding='utf-8') as f:
    f.write(json.dumps({'when': datetime.datetime.utcnow().isoformat(timespec='seconds') + 'Z', 'engine': 'Crossref REST API (query.bibliographic, relevance-ranked)',
                        'label': label, 'query': query + ' | filter=' + flt, 'hit_count': m.get('total-results'), 'retrieved': len(items)}, ensure_ascii=False) + '\n')
print(label, 'total-results', m.get('total-results'), 'retrieved (top by relevance)', len(items))
for x in items:
    t = re.sub(r'<[^>]+>', '', (x.get('title') or [''])[0])
    y = (x.get('issued', {}).get('date-parts') or [[None]])[0]
    print(f"  {y} {x.get('type')[:14]:14s} {x.get('DOI')} | {t[:150]} | {(x.get('container-title') or [''])[0][:40]}")
