"""Helper for the hand classification: show which entries exist for the relatives of an entry, or by name.
usage: lookup.py <entries_latest.jsonl> id:<entry id> ... name:<regex> ..."""
import sys, json, re, collections
E = {}
for l in open(sys.argv[1], encoding='utf-8'):
    e = json.loads(l); E[e['id']] = e
def fid(x):
    if isinstance(x, float) and x == int(x): return str(int(x))
    return repr(x) if isinstance(x, float) else str(x)
def birth(e):
    d = (e.get('dates') or [{}])[0] if e.get('dates') else {}
    b = d.get('birthDate')
    return ('b.%d%s' % (b, (' ' + d['birthDateMarker'].strip()) if d.get('birthDateMarker') else '')) if b else 'b.?'
def span(e):
    ys = [int(t[k]) for t in (e.get('travels') or []) for k in ('travelStartYear', 'travelEndYear') if t.get(k)]
    return '%d-%d' % (min(ys), max(ys)) if ys else 'no dates'
def short(i):
    e = E.get(i)
    return '%s %s (%s; %s)' % (i, (e['fullName'] or '').strip(), birth(e), span(e)) if e else i + ' ?'
ext = collections.defaultdict(list); ch = collections.defaultdict(list)
for e in E.values():
    o = e.get('origin') or {}
    if o.get('sourceIndex') is not None: ext[fid(o['sourceIndex'])].append(e['id'])
    for p in e.get('parents') or []:
        if p.get('Parent ID') is not None: ch[fid(p['Parent ID'])].append(e['id'])
for a in sys.argv[2:]:
    k, v = a.split(':', 1)
    if k == 'id':
        base = v.split('.')[0]
        fam = sorted({i for i in E if i.split('.')[0] == base}, key=float)
        print('ID %s -> %s | same-number entries: %s | child-entries: %s' % (v, short(v), '; '.join(short(i) for i in fam if i != v) or '-', '; '.join(short(i) for i in sorted(set(ch.get(v, [])), key=float)) or '-'))
    else:
        rx = re.compile(v, re.I)
        m = [i for i, e in E.items() if rx.search(e['fullName'] or '') or any(rx.search(x.get('alternateName') or '') for x in (e.get('alternateNames') or []))]
        print('NAME /%s/ -> %s' % (v, '; '.join(short(i) for i in sorted(m, key=float)[:25]) or 'no entry'))
