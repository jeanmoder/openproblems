#!/usr/bin/env python3
"""Checks of the age table against the entry texts (texts from the repository dump; nothing from them is written out
except counts and entry ids).
 1. birth year in the Dictionary heading text  vs  birthDate in the deposit       (all dated headword entries)
 2. first year in the itinerary text           vs  first_travel_year              (all dated entries with an itinerary)
 3. reading packets for a random sample of the under-18 rows (work directory only)
Usage: python check_against_text.py <build dir> <entries_latest.jsonl> <packet dir>
"""
import csv, json, re, sys, os, random, collections
BUILD, TEXTS, PK = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(PK, exist_ok=True)
SEED = 439469356212
E = {}
for l in open(TEXTS, encoding='utf-8'):
    e = json.loads(l); E[e['id']] = e
A = list(csv.DictReader(open(os.path.join(BUILD, 'ages_all_dated.csv'), encoding='utf-8')))
Y = {r['entry_id']: r for r in csv.DictReader(open(os.path.join(BUILD, 'young_travellers.csv'), encoding='utf-8'))}

def text_birth(bio):
    for g in re.findall(r'\(([^()]*)\)', bio[:260]):
        if not re.search(r'\d{4}', g): continue
        t = g.strip()
        if re.match(r'(?:d\.|fl\.|bur\.|bapt\.)', t): return None
        m = re.match(r'(?:b\.\s*)?(?:c\.\s*|\?\s*)?(\d{4})', t)
        return int(m.group(1)) if m else None
    return None

res = collections.Counter(); diffs = []
for r in A:
    if r['entry_origin'] != 'From the Dictionary': continue
    bio = E[r['entry_id']].get('biography') or ''
    tb = text_birth(bio)
    if tb is None: res['heading has no parsable birth year'] += 1; continue
    if tb == int(r['birth_year']): res['same'] += 1
    else: res['different'] += 1; diffs.append((r['entry_id'], int(r['birth_year']), tb))
out = {'birth_year_heading_vs_table': dict(res), 'birth_year_differences': [list(d) for d in diffs]}
res2 = collections.Counter(); d2 = []
for r in A:
    t = E[r['entry_id']].get('tours') or ''
    m = re.search(r'(?<!\d)(1[67]\d\d|18[0-3]\d)(?!\d)', t)
    if not m: res2['no itinerary text or no year in it'] += 1; continue
    ty = int(m.group(1)); a = int(r['first_travel_year']); c = int(r['tour_start_min']) if r['tour_start_min'] else None
    if ty == a: res2['first year in itinerary text = first_travel_year'] += 1
    elif c is not None and ty == c: res2['= tour_start_min only'] += 1
    else: res2['neither'] += 1; d2.append((r['entry_id'], a, c, ty))
out['first_year_itinerary_text_vs_table'] = dict(res2)
out['first_year_neither_examples'] = [list(x) for x in d2[:40]]
out['first_year_neither_among_under_18'] = [list(x) for x in d2 if x[0] in Y and Y[x[0]]['under_18'] == '1']
json.dump(out, open(os.path.join(BUILD, 'check_against_text.json'), 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('birth_year_heading_vs_table', 'first_year_itinerary_text_vs_table')}))
print('birth differences:', diffs[:60])
print('first-year neither (n=%d), among under-18: %s' % (len(d2), out['first_year_neither_among_under_18']))

# ---- reading packets for a sample of the under-18 list ----
def fid(x):
    if isinstance(x, float) and x == int(x): return str(int(x))
    return repr(x) if isinstance(x, float) else str(x)
u18 = sorted([k for k, r in Y.items() if r['under_18'] == '1'], key=float)
rng = random.Random(SEED)
pick = rng.sample(u18, 40)
with open(os.path.join(BUILD, 'young_check_sample_units.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(['draw_order', 'entry_id', 'population_units', 'sample_size'])
    for k, i in enumerate(pick, 1): w.writerow([k, i, len(u18), len(pick)])
L = []
KIN = re.compile(r'\b(?:child(?:ren)?|infants?|bab(?:y|ies)|boys?|girls?|sons?|daughters?|aged|born|birth)\b', re.I)
for k, i in enumerate(pick, 1):
    r = Y[i]; e = E[i]
    L.append('### C%d id=%s | %s | b.%s %s | first %s (%s; %s) | age %s | italy-first %s | tour-start %s | %s' % (k, i, r['name_as_given'], r['birth_year'], r['birth_marker'], r['first_travel_year'], r['first_travel_place'], r['first_travel_markers'], r['age_at_first_travel'], r['first_year_in_italy'], r['tour_start_min'], r['entry_origin']))
    own = ' || '.join(re.sub(r'\s+', ' ', (e.get(f) or ''))[:230] for f in ('biography', 'tours') if (e.get(f) or '').strip())
    nar = re.sub(r'\s+', ' ', e.get('narrative') or '')[:260]
    if own: L.append('  OWN: ' + own)
    if nar: L.append('  OWN NARR: ' + nar)
    o = e.get('origin') or {}
    if o.get('sourceIndex') is not None and fid(o['sourceIndex']) in E:
        pe = E[fid(o['sourceIndex'])]; t = pe.get('narrative') or ''; shown = 0
        iv = []
        for m in pe.get('mentionedNames') or []:
            if m.get('entryIndex') is not None and fid(m['entryIndex']) == i and m.get('ranges'):
                for a, b in re.findall(r'\((\d+),\s*(\d+)\)', m['ranges']): iv.append((max(0, int(a) - 150), min(len(t), int(b) + 150)))
        if not iv:
            for f in ('tours', 'narrative'):
                tt = pe.get(f) or ''
                for m in KIN.finditer(tt):
                    L.append('  SRC %s %s: %s' % (pe['id'], f, re.sub(r'\s+', ' ', tt[max(0, m.start() - 130):m.end() + 130]))); shown += 1
                    if shown >= 2: break
                if shown >= 2: break
        for a, b in sorted(iv)[:2]:
            L.append('  SRC %s narrative: %s' % (pe['id'], re.sub(r'\s+', ' ', t[a:b])))
        L.append('  SRC BIO: ' + re.sub(r'\s+', ' ', pe.get('biography') or '')[:200])
open(os.path.join(PK, 'young_check_packet.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('packet chars', sum(len(x) for x in L))
