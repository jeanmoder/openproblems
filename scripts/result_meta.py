"""set the presentation fields of a result record without touching what the agent measured.
   python scripts/result_meta.py results/<group>/<pid> key=value ...     (keys: title, date, by, checked, second_reading, adds, status, headline)"""
import json, sys
d = sys.argv[1].rstrip('/') + '/result.json'
r = json.load(open(d))
for kv in sys.argv[2:]:
    k, v = kv.split('=', 1)
    assert k in ('title', 'date', 'by', 'checked', 'second_reading', 'adds', 'status', 'headline'), k
    r[k] = v
r.setdefault('date', '2026-11-27'); r.setdefault('by', 'AI agent')
json.dump(r, open(d, 'w'), indent=2, ensure_ascii=False)
print(d, '->', r['status'], '|', r.get('title', '')[:70])
