# Used on 2026-11-27 for the searches in search_log.md. Run from a scratch folder: results go to ./search/ (and ./api/ for
# openalex_cites.py), and every query is appended to ./search/log.jsonl, which became data/search_log.jsonl.
"""Download all works citing a given OpenAlex work (page-based paging; no API key).
Usage: openalex_cites.py W123 out.jsonl"""
import sys, json, time, requests, warnings
warnings.filterwarnings('ignore')
wid, out = sys.argv[1], sys.argv[2]
UA = {'User-Agent': 'research-script/1.0'}
n = 0
total = None
page = 1
with open(out, 'w', encoding='utf-8') as f:
    while True:
        r = requests.get('https://api.openalex.org/works', params={
            'filter': f'cites:{wid}', 'per-page': 200, 'page': page, 'sort': 'publication_date:asc',
            'select': 'id,doi,title,publication_year,publication_date,type,primary_location,abstract_inverted_index,cited_by_count'},
            headers=UA, timeout=60)
        if r.status_code != 200:
            print('HTTP', r.status_code, r.text[:300]); break
        d = r.json()
        total = d['meta']['count']
        if not d['results']:
            break
        for w in d['results']:
            inv = w.pop('abstract_inverted_index', None) or {}
            pos = {}
            for word, ps in inv.items():
                for p in ps:
                    pos[p] = word
            w['abstract'] = ' '.join(pos[i] for i in sorted(pos))
            src = ((w.get('primary_location') or {}).get('source') or {})
            w['venue'] = src.get('display_name')
            w.pop('primary_location', None)
            f.write(json.dumps(w, ensure_ascii=False) + '\n')
            n += 1
        if n >= total:
            break
        page += 1
        time.sleep(0.5)
print(wid, 'meta.count', total, 'downloaded', n)
