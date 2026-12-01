"""Reduce the mongodump (entries.bson) to the latest non-deleted revision of each entry,
keeping only the fields this case needs. Output: JSON lines in WORK (never redistributed)."""
import sys, json, collections
sys.path.insert(0, sys.argv[3])
import minibson
buf = open(sys.argv[1], 'rb').read()
latest = {}
for d in minibson.iter_documents(buf):
    k = d['index']
    if k not in latest or d['_revisionIndex'] > latest[k]['_revisionIndex']:
        latest[k] = d
live = {k: v for k, v in latest.items() if not v.get('_deleted')}
print('unique index', len(latest), 'live (latest revision not deleted)', len(live))
def fmt_id(x):
    # SDR tables write 1.1, 331.4 etc.; integers as "0", "1"
    if isinstance(x, float) and x == int(x): return str(int(x))
    return repr(x) if isinstance(x, float) else str(x)
keep = ['fullName', 'type', 'biography', 'tours', 'narrative', 'notes', 'mentionedNames', 'origin', 'parents',
        'dates', 'travels', 'marriages', 'alternateNames', 'places', 'numTours', 'pursuits', 'occupations', 'mistress']
n = 0
with open(sys.argv[2], 'w', encoding='utf-8') as f:
    for k in sorted(live, key=lambda z: float(z)):
        d = live[k]
        o = {'id': fmt_id(k), 'rev': d['_revisionIndex']}
        for kk in keep: o[kk] = d.get(kk)
        f.write(json.dumps(o, ensure_ascii=False) + '\n'); n += 1
print('written', n)
tl = collections.Counter()
for d in live.values():
    for kk in ['biography', 'tours', 'narrative', 'notes']:
        v = d.get(kk)
        if isinstance(v, str) and v.strip(): tl[kk + '_nonempty'] += 1; tl[kk + '_chars'] += len(v)
print(dict(tl))
print('origin', collections.Counter((d.get('origin') or {}).get('entryOrigin') for d in live.values()))
print('type', collections.Counter(d.get('type') for d in live.values()))
