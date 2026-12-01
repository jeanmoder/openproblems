#!/usr/bin/env python3
"""Step 3c of case 439469356212: entries WITHOUT a birth year that travelled while a parent with an entry was
travelling. These are children (of any age) who do have an Explorer entry but cannot appear in the age table.

Part 1 (from the Stanford deposit only): the population, and an upper bound on each child's age from the parent's
        marriage year: age at first recorded year <= first recorded year - earliest exact marriage year of the
        overlapping parent(s). The rule is validated on the entries that do have a birth year.
Part 2 (needs the entry texts): a random sample of the entries the rule cannot settle, with reading packets.

Usage : python build_undated.py <dir with SDR tsv files> <output dir> [<entries_latest.jsonl> <packet dir>]
Output: undated_with_parent.csv, undated_summary.json, undated_sample_units.csv (+ packets, work directory only)
"""
import csv, json, re, sys, os, collections, random

SRC, OUT = sys.argv[1], sys.argv[2]
TEXTS = sys.argv[3] if len(sys.argv) > 3 else None
PK = sys.argv[4] if len(sys.argv) > 4 else None
SEED = 439469356212
N_SAMPLE = 50
WIN = 170


def read_tsv(name):
    with open(os.path.join(SRC, name), encoding='utf-8', newline='') as f:
        rows = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    head = [h.strip() for h in rows[0]]
    return [{h: (r + [''] * len(head))[j].rstrip('\r') for j, h in enumerate(head)} for r in rows[1:] if any(c.strip() for c in r)]


names = read_tsv('traveler-names-gender-and-entry-origin.tsv')
dates = read_tsv('dates-of-birth-and-death.tsv')
travels = read_tsv('travels.tsv')
parents = read_tsv('parents.tsv')
marr = read_tsv('marriages.tsv')
NAME = {r['Entry ID']: r for r in names}
BIRTH = {r['Entry ID']: int(r['birthDate']) for r in dates if re.fullmatch(r'\d{4}', r['birthDate'].strip())}
MY = collections.defaultdict(list)
for r in marr:
    y = r['yearOfMarriage'].strip()
    if re.fullmatch(r'\d{4}', y):          # exact years only; 'before', 'after', 'c.' and '?' are not used
        MY[r['Entry ID']].append(int(y))
ys = collections.defaultdict(list)
for r in travels:
    for f in ('visitStartYear', 'visitlEndYear'):
        if re.fullmatch(r'\d{4}', r[f].strip()):
            ys[r['Entry ID']].append(int(r[f]))
SPAN = {k: (min(v), max(v)) for k, v in ys.items()}
links = collections.defaultdict(list)
for r in parents:
    p = r['Parent ID'].strip()
    if p in NAME and p not in links[r['Entry ID']]:
        links[r['Entry ID']].append(p)


def category(b):
    if b is None: return 'no exact marriage year'
    if b < 0: return 'first year before the marriage'
    if b < 18: return 'bound under 18'
    if b < 25: return 'bound 18-24'
    return 'bound 25 or more'


rows = []
for c in NAME:                                   # file order
    if c not in links or c not in SPAN:
        continue
    ov = [p for p in links[c] if p in SPAN and SPAN[c][0] <= SPAN[p][1] and SPAN[p][0] <= SPAN[c][1]]
    if not ov:
        continue
    first = SPAN[c][0]
    ms = [min(MY[p]) for p in ov if MY.get(p)]
    bound = (first - min(ms)) if ms else None
    rows.append({'entry_id': c, 'has_birth_year': int(c in BIRTH), 'first_recorded_year': first,
                 'age_at_first_recorded_year': (first - BIRTH[c]) if c in BIRTH else '',
                 'overlapping_parent_entry_ids': ';'.join(ov),
                 'earliest_exact_marriage_year_of_those_parents': min(ms) if ms else '',
                 'age_upper_bound_from_marriage': bound if bound is not None else '',
                 'bound_category': category(bound), 'entry_origin': NAME[c]['entryOrigin']})

dated = [r for r in rows if r['has_birth_year']]
und = [r for r in rows if not r['has_birth_year']]
CATS = ['bound under 18', 'bound 18-24', 'bound 25 or more', 'first year before the marriage', 'no exact marriage year']
summ = collections.OrderedDict()
summ['entries_with_parent_entry_and_overlapping_years'] = len(rows)
summ['of_which_with_birth_year'] = len(dated)
summ['of_which_without_birth_year'] = len(und)
val = collections.OrderedDict()
for k in CATS:
    sub = [r for r in dated if r['bound_category'] == k]
    val[k] = {'n': len(sub), 'under_18': sum(1 for r in sub if r['age_at_first_recorded_year'] < 18),
              'under_18_excluding_age_le0': sum(1 for r in sub if 0 < r['age_at_first_recorded_year'] < 18),
              'age_le0': sum(1 for r in sub if r['age_at_first_recorded_year'] <= 0)}
summ['validation_on_entries_with_birth_year'] = val
summ['undated_by_bound_category'] = {k: sum(1 for r in und if r['bound_category'] == k) for k in CATS}
summ['undated_settled_by_rule_as_under_18'] = sum(1 for r in und if r['bound_category'] in ('bound under 18', 'first year before the marriage'))
unsettled = [r for r in und if r['bound_category'] not in ('bound under 18', 'first year before the marriage')]
summ['undated_not_settled_by_rule'] = len(unsettled)
summ['undated_by_entry_origin'] = dict(collections.Counter(r['entry_origin'] for r in und))

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'undated_with_parent.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n')
    w.writeheader(); w.writerows(und)

rng = random.Random(SEED)
units = sorted([r['entry_id'] for r in unsettled], key=float)
pick = rng.sample(units, min(N_SAMPLE, len(units)))
summ['hand_sample_size'] = len(pick)
with open(os.path.join(OUT, 'undated_sample_units.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['draw_order', 'entry_id', 'population_units', 'sample_size'])
    for k, e in enumerate(pick, start=1):
        w.writerow([k, e, len(units), len(pick)])
with open(os.path.join(OUT, 'undated_summary.json'), 'w', encoding='utf-8') as f:
    json.dump(summ, f, indent=1)
print(json.dumps(summ, indent=1))

if TEXTS and PK:
    os.makedirs(PK, exist_ok=True)
    E = {}
    for l in open(TEXTS, encoding='utf-8'):
        e = json.loads(l); E[e['id']] = e
    byrow = {r['entry_id']: r for r in rows}
    KIN = re.compile(r'\b(?:child(?:ren)?|infants?|bab(?:y|ies)|boys?|girls?|sons?|daughters?|famil(?:y|ies)|sisters?|brothers?|nephews?|nieces?|aged|born|young(?:er|est)?)\b', re.I)

    def fid(x):
        if isinstance(x, float) and x == int(x): return str(int(x))
        return repr(x) if isinstance(x, float) else str(x)

    def birth(e):
        d = (e.get('dates') or [{}])[0] if e.get('dates') else {}
        return ('b.%d' % d['birthDate']) if d.get('birthDate') else 'b.?'

    out = []; total = 0
    for k, c in enumerate(pick, start=1):
        e = E[c]; r = byrow[c]
        L = ['### U%d id=%s | %s (%s; recorded %d-%d) | %s | bound: %s' % (k, c, (e['fullName'] or '').strip(), e.get('type') or '?', SPAN[c][0], SPAN[c][1], r['entry_origin'], r['age_upper_bound_from_marriage'] if r['age_upper_bound_from_marriage'] != '' else 'none')]
        srcs = []
        o = e.get('origin') or {}
        if o.get('sourceIndex') is not None: srcs.append(fid(o['sourceIndex']))
        for p in r['overlapping_parent_entry_ids'].split(';'):
            if p not in srcs: srcs.append(p)
        for p in srcs:
            pe = E.get(p)
            if not pe: continue
            mar = ' / '.join('%s %s' % (m.get('year') or '?', (m.get('spouse') or '?')) for m in (pe.get('marriages') or []))
            L.append('PARENT/SOURCE %s %s (%s; %s) marriages: %s' % (p, (pe['fullName'] or '').strip(), birth(pe), '%d-%d' % SPAN[p] if p in SPAN else 'no dates', mar or '-'))
            shown = 0
            for f in ('tours', 'narrative'):
                t = pe.get(f) or ''
                if not t.strip(): continue
                iv = []
                if f == 'narrative':
                    for m in pe.get('mentionedNames') or []:
                        if m.get('entryIndex') is not None and fid(m['entryIndex']) == c and m.get('ranges'):
                            for a, b in re.findall(r'\((\d+),\s*(\d+)\)', m['ranges']):
                                iv.append((max(0, int(a) - WIN), min(len(t), int(b) + WIN)))
                if not iv:
                    for m in KIN.finditer(t):
                        iv.append((max(0, m.start() - 130), min(len(t), m.end() + 130)))
                iv.sort(); mg = []
                for a, b in iv:
                    if mg and a <= mg[-1][1]: mg[-1][1] = max(mg[-1][1], b)
                    else: mg.append([a, b])
                for a, b in mg[:3]:
                    if shown >= 4: break
                    L.append('  [%s %s %d-%d] %s' % (p, f, a, b, re.sub(r'\s+', ' ', t[a:b])[:700])); shown += 1
            if shown: break          # one source text is enough
        own = re.sub(r'\s+', ' ', (e.get('biography') or '') + ' ' + (e.get('tours') or '') + ' ' + (e.get('narrative') or '')).strip()
        if own: L.append('  [own text] ' + own[:300])
        pk = '\n'.join(L); total += len(pk); out.append(pk)
    for k in range(0, len(out), 25):
        with open(os.path.join(PK, 'undated_packet_%02d.txt' % (k // 25 + 1)), 'w', encoding='utf-8') as f:
            f.write('\n\n'.join(out[k:k + 25]) + '\n')
    print('packets written; characters to read', total)
