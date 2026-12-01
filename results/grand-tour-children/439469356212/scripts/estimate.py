#!/usr/bin/env python3
"""Step 3d of case 439469356212: join the hand classifications to the samples and compute the estimates.

Usage: python estimate.py <build dir> <classification dir> [<entries_latest.jsonl>]

Reads   mention_frame.csv, mention_hits.csv, mention_sample_units.csv, undated_summary.json,
        undated_sample_units.csv, undated_with_parent.csv              (build dir)
        p*.txt (mention sample, pipe separated) and undated.txt        (classification dir)
Writes  mention_sample_classified.csv, undated_sample_classified.csv, estimates.json   (build dir)

The entries file is only needed to count how many frame entries share one text (two spouses split from a joint
heading carry the same itinerary note); the count is stored in the classified CSV, so the estimates can be
recomputed from the CSV alone (verify.py does that).
"""
import csv, json, sys, os, glob, collections, random

BUILD, CLS = sys.argv[1], sys.argv[2]
TEXTS = sys.argv[3] if len(sys.argv) > 3 else None
SEED = 439469356212
DRAWS = 200000


def rd(name):
    return list(csv.DictReader(open(os.path.join(BUILD, name), encoding='utf-8')))


def beta_draw(rng, a, b):
    return rng.betavariate(a, b)


def pool_zero_strata(strata):
    """Strata in which no sampled unit was positive are pooled into one pseudo-stratum before the interval is
    computed (N = sum of N_h, n = Kish effective sample size (sum N_h)^2 / sum(N_h^2 / n_h), k = 0). Without this,
    each empty stratum would add its own prior mass and the interval would drift above the point estimate."""
    pos = [(N, n, k) for N, n, k in strata if k > 0]
    zero = [(N, n, k) for N, n, k in strata if k == 0]
    if zero:
        NN = sum(N for N, _, _ in zero)
        neff = NN * NN / sum(N * N / n for N, n, _ in zero)
        pos.append((NN, neff, 0))
    return pos


def interval(strata, rng):
    """strata: list of (N, n, k). Jeffreys posterior Beta(k + 1/2, n - k + 1/2) for each stratum share, summed
    over strata (empty strata pooled first). Finite-population correction is ignored, which widens the interval."""
    strata = pool_zero_strata(strata)
    tot = []
    for _ in range(DRAWS):
        s = 0.0
        for N, n, k in strata:
            s += N * beta_draw(rng, k + 0.5, n - k + 0.5)
        tot.append(s)
    tot.sort()
    return tot[int(0.025 * DRAWS)], tot[int(0.5 * DRAWS)], tot[int(0.975 * DRAWS)]


frame = rd('mention_frame.csv')
hits = rd('mention_hits.csv')
sample = rd('mention_sample_units.csv')
FR = {r['entry_id']: r for r in frame}

# ---- how many frame entries share one searched text ----
share = {}
if TEXTS:
    key = {}
    for l in open(TEXTS, encoding='utf-8'):
        e = json.loads(l)
        key[e['id']] = ((e.get('narrative') or '').strip(), (e.get('tours') or '').strip())
    groups = collections.defaultdict(list)
    for r in frame:
        if r['duplicate_text_of']:
            continue
        k = key[r['entry_id']]
        if k == ('', ''):
            k = ('own', r['entry_id'])
        groups[(r['stratum'], k)].append(r['entry_id'])
    for (s, k), ids in groups.items():
        for i in ids:
            share[i] = len(ids)
else:
    for r in csv.DictReader(open(os.path.join(BUILD, 'mention_sample_classified.csv'), encoding='utf-8')):
        share[r['entry_id']] = int(r['frame_entries_sharing_this_text'])

# ---- mention sample ----
cls = {}
for p in sorted(glob.glob(os.path.join(CLS, 'p*.txt'))):
    for line in open(p, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line.strip():
            continue
        no, eid, code, nmin, party, context, basis, entered, note = line.split('|')
        assert eid not in cls, eid
        cls[eid] = {'sample_no': int(no), 'code': code, 'n_min': int(nmin), 'party': party, 'context': context,
                    'basis': basis, 'entries_of_the_relatives': entered, 'note': note}
assert set(cls) == {u['entry_id'] for u in sample}, 'every sampled unit must be classified exactly once'
hits_by = collections.defaultdict(list)
for h in hits:
    hits_by[h['entry_id']].append('%s@%s:%s' % (h['field'], h['char_start'], h['term']))
rows = []
for u in sample:
    c = cls[u['entry_id']]
    rows.append({'sample_no': c['sample_no'], 'entry_id': u['entry_id'], 'stratum': u['stratum'],
                 'stratum_units': u['stratum_units'], 'stratum_sample_size': u['stratum_sample_size'],
                 'draw_order': u['draw_order'], 'code': c['code'], 'n_min': c['n_min'], 'party': c['party'],
                 'context': c['context'], 'basis': c['basis'],
                 'entries_of_the_relatives': c['entries_of_the_relatives'],
                 'frame_entries_sharing_this_text': share[u['entry_id']], 'note': c['note'],
                 'matched_terms': '; '.join(hits_by[u['entry_id']])})
rows.sort(key=lambda r: r['sample_no'])
with open(os.path.join(BUILD, 'mention_sample_classified.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n')
    w.writeheader(); w.writerows(rows)

strata = sorted({r['stratum'] for r in rows})
TIERS = collections.OrderedDict([('explicit', ('Y',)), ('explicit_or_probable', ('Y', 'P')),
                                 ('explicit_probable_or_unresolved', ('Y', 'P', 'U'))])
est = collections.OrderedDict()
est['sample_size'] = len(rows)
est['codes'] = dict(collections.Counter(r['code'] for r in rows))
est['codes_by_stratum'] = {s: dict(collections.Counter(r['code'] for r in rows if r['stratum'] == s)) for s in strata}
est['stratum_units'] = {s: int(next(r['stratum_units'] for r in rows if r['stratum'] == s)) for s in strata}
est['stratum_sample_size'] = {s: sum(1 for r in rows if r['stratum'] == s) for s in strata}
est['frame_units_total'] = sum(est['stratum_units'].values())
rng = random.Random(SEED)
for tier, codes in TIERS.items():
    pe = pt = pc = 0.0
    st = []
    for s in strata:
        R = [r for r in rows if r['stratum'] == s]
        N = int(R[0]['stratum_units']); n = len(R)
        k = sum(1 for r in R if r['code'] in codes)
        pe += N * k / n
        pt += N / n * sum(1.0 / int(r['frame_entries_sharing_this_text']) for r in R if r['code'] in codes)
        pc += N / n * sum(r['n_min'] / int(r['frame_entries_sharing_this_text']) for r in R if r['code'] in codes)
        st.append((N, n, k))
    lo, med, hi = interval(st, rng)
    est[tier] = {'sample_units_positive': sum(k for _, _, k in st),
                 'entries_point': round(pe, 1), 'entries_95_low': round(lo, 1), 'entries_median': round(med, 1),
                 'entries_95_high': round(hi, 1), 'distinct_texts_point': round(pt, 1),
                 'persons_minimum_point': round(pc, 1)}
own = [r for r in rows if r['code'] in ('Y', 'P', 'U') and r['party'] == 'own']
est['positive_units_about_the_subjects_own_family'] = len(own)
est['positive_units_resident_context'] = sum(1 for r in rows if r['code'] in ('Y', 'P', 'U') and r['context'] == 'resident')
low_signal = [r for r in rows if r['stratum'][:2] in ('S2', 'S4', 'S5', 'S6', 'S7', 'S8')]
est['low_signal_strata_sample'] = {'n': len(low_signal), 'explicit_probable_or_unresolved': sum(1 for r in low_signal if r['code'] in ('Y', 'P', 'U'))}
# how often did a sampled text record young relatives who DO have entries?
est['units_whose_relatives_have_entries_code_E'] = est['codes'].get('E', 0)
est['matched_terms_in_sampled_units'] = sum(len(hits_by[r['entry_id']]) for r in rows)
est['interval_method'] = 'Monte Carlo, %d draws, seed %d; Jeffreys posterior per stratum; strata with no positive sampled unit pooled with Kish effective sample size' % (DRAWS, SEED)

# ---- undated entries travelling with a parent ----
us = json.load(open(os.path.join(BUILD, 'undated_summary.json')))
usamp = rd('undated_sample_units.csv')
ucls = {}
for line in open(os.path.join(CLS, 'undated.txt'), encoding='utf-8'):
    line = line.rstrip('\n')
    if line.strip():
        no, eid, code, note = line.split('|')
        ucls[eid] = (int(no), code, note)
assert set(ucls) == {u['entry_id'] for u in usamp}
UW = {r['entry_id']: r for r in rd('undated_with_parent.csv')}
urows = []
for u in usamp:
    no, code, note = ucls[u['entry_id']]
    assert no == int(u['draw_order'])
    w = UW[u['entry_id']]
    urows.append({'draw_order': no, 'entry_id': u['entry_id'], 'code': code, 'first_recorded_year': w['first_recorded_year'],
                  'overlapping_parent_entry_ids': w['overlapping_parent_entry_ids'],
                  'age_upper_bound_from_marriage': w['age_upper_bound_from_marriage'], 'bound_category': w['bound_category'],
                  'population_units': u['population_units'], 'sample_size': u['sample_size'], 'note': note})
with open(os.path.join(BUILD, 'undated_sample_classified.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(urows[0].keys()), lineterminator='\n')
    w.writeheader(); w.writerows(urows)
uc = collections.Counter(r['code'] for r in urows)
Nu = int(urows[0]['population_units']); nu = len(urows)
v = us['validation_on_entries_with_birth_year']
rule_n = v['bound under 18']['n']; rule_ok = v['bound under 18']['under_18']
settled = us['undated_by_bound_category']['bound under 18']
one_by_hand = us['undated_by_bound_category']['first year before the marriage']   # one entry, read by hand: an infant
base_n = sum(v[k]['n'] for k in ('bound 18-24', 'bound 25 or more', 'no exact marriage year'))
base_k = sum(v[k]['under_18'] for k in ('bound 18-24', 'bound 25 or more', 'no exact marriage year'))
base = base_k / base_n
k_low = uc['M'] + uc['Mp']; k_high = uc['M'] + uc['Mp'] + uc['X']
lo1, _, hi1 = interval([(Nu, nu, k_low)], rng)
lo2, _, hi2 = interval([(Nu, nu, k_high)], rng)
und = collections.OrderedDict()
und['undated_entries_travelling_with_a_parent_entry'] = us['of_which_without_birth_year']
und['settled_by_marriage_rule_as_under_18'] = settled
und['rule_validation_on_dated_entries'] = '%d of %d under 18' % (rule_ok, rule_n)
und['settled_by_hand_single_entry_infant'] = one_by_hand
und['not_settled_population'] = Nu
und['hand_sample_size'] = nu
und['hand_sample_codes'] = dict(uc)
und['share_under_18_among_dated_entries_in_the_same_unsettled_categories'] = round(base, 3)
und['unsettled_minor_or_probable_point'] = round(Nu * k_low / nu, 1)
und['unsettled_minor_or_probable_95'] = [round(lo1, 1), round(hi1, 1)]
und['unsettled_minor_probable_or_no_evidence_point'] = round(Nu * k_high / nu, 1)
und['unsettled_minor_probable_or_no_evidence_95'] = [round(lo2, 1), round(hi2, 1)]
central = settled * rule_ok / rule_n + one_by_hand + Nu * (k_low + uc['X'] * base) / nu
und['total_low'] = round(settled * rule_ok / rule_n + one_by_hand + lo1)
und['total_central'] = round(central)
und['total_high'] = round(settled + one_by_hand + hi2)
est['undated_entries'] = und
# ---- hand check of a random sample of the under-18 list against the entry texts ----
yc_path = os.path.join(CLS, 'young_check.txt')
if os.path.exists(yc_path) and os.path.exists(os.path.join(BUILD, 'young_check_sample_units.csv')):
    ysamp = rd('young_check_sample_units.csv')
    ycls = {}
    for line in open(yc_path, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.strip():
            no, eid, res, note = line.split('|')
            ycls[eid] = (int(no), res, note)
    assert set(ycls) == {u['entry_id'] for u in ysamp}
    yrows = []
    for u in ysamp:
        no, res, note = ycls[u['entry_id']]
        assert no == int(u['draw_order'])
        yrows.append({'draw_order': no, 'entry_id': u['entry_id'], 'result': res, 'population_units': u['population_units'],
                      'sample_size': u['sample_size'], 'note': note})
    with open(os.path.join(BUILD, 'young_check_sample_classified.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(yrows[0].keys()), lineterminator='\n')
        w.writeheader(); w.writerows(yrows)
    est['under_18_list_hand_check'] = {'sample_size': len(yrows), 'population_units': int(yrows[0]['population_units']),
                                       'results': dict(collections.Counter(r['result'] for r in yrows))}
with open(os.path.join(BUILD, 'estimates.json'), 'w', encoding='utf-8') as f:
    json.dump(est, f, indent=1, ensure_ascii=False)
print(json.dumps(est, indent=1, ensure_ascii=False))
