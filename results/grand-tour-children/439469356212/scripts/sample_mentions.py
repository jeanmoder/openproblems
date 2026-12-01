#!/usr/bin/env python3
"""Step 3b of case 439469356212: draw the documented stratified random sample of entry texts and write the
reading packets used for the hand classification.

Input : mention_frame.csv, mention_hits.csv (from build_mentions.py), entries_latest.jsonl
Output: mention_sample_units.csv   (entry id, stratum, order drawn; delivered)
        reading packets            (context windows of entry text; kept in the work directory only, never delivered)

Usage : python sample_mentions.py <build dir> <entries_latest.jsonl> <packet dir>
The draw is reproducible: random.Random(SEED), units of each stratum sorted by numeric entry id, rng.sample().
"""
import csv, json, re, sys, os, random, collections

BUILD, SRC, PK = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(PK, exist_ok=True)
SEED = 439469356212
ALLOC = collections.OrderedDict([
    ('S1 child word', 60), ('S2 stated age under 21', 12), ('S3 family', 45), ('S4 son or daughter', 50),
    ('S5 other kin', 10), ('S6 birth word', 6), ('S7 brother or sister', 18), ('S8 pupil, governess, nurse, Master', 9)])
WIN = 170

frame = list(csv.DictReader(open(os.path.join(BUILD, 'mention_frame.csv'), encoding='utf-8')))
hits = list(csv.DictReader(open(os.path.join(BUILD, 'mention_hits.csv'), encoding='utf-8')))
E = {}
for l in open(SRC, encoding='utf-8'):
    e = json.loads(l); E[e['id']] = e

rng = random.Random(SEED)
sample = []
for s, n in ALLOC.items():
    units = sorted([r['entry_id'] for r in frame if r['stratum'] == s and not r['duplicate_text_of']], key=float)
    pick = rng.sample(units, min(n, len(units)))
    for k, eid in enumerate(pick, start=1):
        sample.append({'entry_id': eid, 'stratum': s, 'stratum_units': len(units), 'stratum_sample_size': len(pick), 'draw_order': k})
with open(os.path.join(BUILD, 'mention_sample_units.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(sample[0].keys()), lineterminator='\n')
    w.writeheader(); w.writerows(sample)

# ---- helpers for the packets ----
def birth(e):
    d = (e.get('dates') or [{}])[0] if e.get('dates') else {}
    b = d.get('birthDate')
    return ('b.%d%s' % (b, (' ' + d['birthDateMarker'].strip()) if d.get('birthDateMarker') else '')) if b else 'b.?'

def span(e):
    ys = []
    for t in e.get('travels') or []:
        for k in ('travelStartYear', 'travelEndYear'):
            if t.get(k): ys.append(int(t[k]))
    return '%d-%d' % (min(ys), max(ys)) if ys else 'no dates'

def fid(x):
    if isinstance(x, float) and x == int(x): return str(int(x))
    return repr(x) if isinstance(x, float) else str(x)

extracted = collections.defaultdict(list)
children = collections.defaultdict(list)
for e in E.values():
    o = e.get('origin') or {}
    if o.get('sourceIndex') is not None:
        extracted[fid(o['sourceIndex'])].append(e['id'])
    for p in e.get('parents') or []:
        if p.get('Parent ID') is not None:
            children[fid(p['Parent ID'])].append(e['id'])

def short(e_id):
    e = E.get(e_id)
    if not e: return e_id + ' (not found)'
    return '%s %s (%s; %s)' % (e_id, (e['fullName'] or '').strip(), birth(e), span(e))

hits_by = collections.defaultdict(list)
for h in hits:
    hits_by[h['entry_id']].append(h)

def windows(text, hs):
    iv = sorted((max(0, int(h['char_start']) - WIN), min(len(text), int(h['char_end']) + WIN)) for h in hs)
    out = []
    for a, b in iv:
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out

def mark(text, a, b, hs):
    cuts = sorted((int(h['char_start']), int(h['char_end'])) for h in hs if a <= int(h['char_start']) < b)
    s = ''; pos = a
    for x, y in cuts:
        if x < pos: continue
        s += text[pos:x] + '<<' + text[x:y] + '>>'; pos = y
    s += text[pos:b]
    return re.sub(r'\s+', ' ', s)

total_chars = 0
packets = []
for i, u in enumerate(sample, start=1):
    e = E[u['entry_id']]
    L = []
    L.append('### #%d id=%s | %s | %s (%s; %s; travel %s) | %s' % (i, e['id'], u['stratum'][:2], (e['fullName'] or '').strip(), e.get('type') or '?', birth(e), span(e), (e.get('origin') or {}).get('entryOrigin', '')))
    bio = re.sub(r'\s+', ' ', e.get('biography') or '')
    if bio: L.append('BIO: ' + bio[:260])
    link = []
    if extracted.get(e['id']): link.append('extracted-from-this: ' + '; '.join(short(x) for x in sorted(extracted[e['id']], key=float)))
    if children.get(e['id']): link.append('child-entries: ' + '; '.join(short(x) for x in sorted(set(children[e['id']]), key=float)))
    par = [fid(p['Parent ID']) for p in (e.get('parents') or []) if p.get('Parent ID') is not None]
    if par: link.append('parent-entries: ' + '; '.join(short(x) for x in par))
    sp = [fid(m['Spouse ID']) for m in (e.get('marriages') or []) if m.get('Spouse ID') is not None]
    if sp: link.append('spouse-entries: ' + '; '.join(short(x) for x in sp))
    mar = ['%s %s' % (m.get('year') or '?', (m.get('spouse') or '?')) for m in (e.get('marriages') or [])]
    if mar: link.append('marriages: ' + ' / '.join(mar))
    o = e.get('origin') or {}
    if o.get('sourceIndex') is not None: link.append('this entry was extracted from: ' + short(fid(o['sourceIndex'])))
    if link: L.append('LINKS: ' + ' | '.join(link))
    mn = []
    for m in e.get('mentionedNames') or []:
        if m.get('entryIndex') is None or not m.get('ranges'): continue
        for a, b in re.findall(r'\((\d+),\s*(\d+)\)', m['ranges']):
            mn.append((int(a), int(b), m.get('name'), fid(m['entryIndex'])))
    for f in ('biography', 'tours', 'narrative'):
        hs = [h for h in hits_by[e['id']] if h['field'] == f]
        if not hs: continue
        text = e.get(f) or ''
        for a, b in windows(text, hs):
            seg = mark(text, a, b, hs)
            names = ''
            if f == 'narrative':
                inwin = sorted({'%s=%s(%s)' % (n, x, birth(E[x]) if x in E else '?') for (p, q, n, x) in mn if a - 5 <= p <= b + 5})
                if inwin: names = ' {entries named here: ' + '; '.join(inwin) + '}'
            L.append('[%s %d-%d] %s%s%s%s' % (f, a, b, '...' if a > 0 else '', seg, '...' if b < len(text) else '', names))
    pk = '\n'.join(L)
    total_chars += len(pk)
    packets.append(pk)

B = 20
for k in range(0, len(packets), B):
    with open(os.path.join(PK, 'packet_%02d.txt' % (k // B + 1)), 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(packets[k:k + B]) + '\n')
print('sample units', len(sample), dict(collections.Counter(u['stratum'] for u in sample)))
print('packet files', (len(packets) + B - 1) // B, 'total characters to read', total_chars, 'mean per unit', total_chars // len(packets))
lens = sorted(len(p) for p in packets)
print('longest packets', lens[-8:], 'median', lens[len(lens) // 2])
