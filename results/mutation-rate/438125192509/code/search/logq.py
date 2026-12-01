# Used on 2026-11-27 for the searches in search_log.md. Run from a scratch folder: results go to ./search/ (and ./api/ for
# openalex_cites.py), and every query is appended to ./search/log.jsonl, which became data/search_log.jsonl.
"""Append a manual entry to the search log. Usage: logq.py <engine> <label> <query> <hit_count> <note>"""
import sys, json, datetime
engine, label, query, hits, note = sys.argv[1:6]
with open('search/log.jsonl', 'a', encoding='utf-8') as f:
    f.write(json.dumps({'when': datetime.datetime.utcnow().isoformat(timespec='seconds') + 'Z', 'engine': engine, 'label': label,
                        'query': query, 'hit_count': hits, 'note': note}, ensure_ascii=False) + '\n')
