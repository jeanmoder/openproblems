#!/usr/bin/env python3
"""verify.py - case 439469356212 (children among the travellers of the Grand Tour Explorer).

Re-derives the headline numbers of RESULT.md / result.json and exits non-zero if any of them does not hold.

  python verify.py            downloads five small tables (about 2.9 MB) of the public Stanford deposit
                              (druid zw306dd1178), checks their MD5 sums, and recomputes every age count from them
                              with pandas (the build script uses the csv module: this is a second implementation)
  python verify.py --offline  no network: recomputes the counts from data/ages_all_dated.csv instead

In both modes it also
  * re-draws the three random samples from their frames with the documented seed and compares them with the
    sample files (so the samples can be seen to be the documented random draws),
  * recomputes the estimates from the hand-classified sample files (point estimates exactly, intervals by an
    independent Monte Carlo with numpy, compared within a tolerance).

Needs pandas and numpy. Runs in well under two minutes.
"""
import csv, hashlib, json, os, random, sys, tempfile, urllib.request, collections

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
OFFLINE = '--offline' in sys.argv
SEED = 439469356212
FAIL = []


def check(label, ok, detail=''):
    print(('PASS  ' if ok else 'FAIL  ') + label + (('   [' + detail + ']') if detail else ''))
    if not ok:
        FAIL.append(label)


def rd(name):
    return list(csv.DictReader(open(os.path.join(DATA, name), encoding='utf-8')))


RES = json.load(open(os.path.join(HERE, 'result.json'), encoding='utf-8'))
NUM = RES['numbers']
SRC = json.load(open(os.path.join(HERE, 'sources.json'), encoding='utf-8'))

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------------------------- 1. ages
def counts_from_ages(age):
    age = pd.Series(age).astype(int)
    out = {'dated_travellers': int(len(age)), 'born_during_recorded_stay': int((age <= 0).sum())}
    for th in (18, 16, 13):
        out['under_%d' % th] = int((age < th).sum())
        out['under_%d_excluding_born_during_stay' % th] = int(((age < th) & (age > 0)).sum())
    out['age_median'] = float(age.median())
    out['age_mean'] = round(float(age.mean()), 2)
    return out


derived = pd.read_csv(os.path.join(DATA, 'ages_all_dated.csv'), dtype=str, keep_default_na=False)
if OFFLINE:
    print('offline mode: age counts recomputed from data/ages_all_dated.csv')
    got = counts_from_ages(derived['age_at_first_travel'])
    ages_tbl = None
else:
    tmp = tempfile.mkdtemp(prefix='gt_verify_')
    dep = SRC['stanford_deposit_primary']
    files = {}
    for f in dep['files_used']:
        url = dep['file_url_pattern'].replace('{file}', f['name'])
        req = urllib.request.Request(url, headers={'User-Agent': 'research-script/1.0'})
        raw = urllib.request.urlopen(req, timeout=60).read()
        check('download %s and MD5 as recorded' % f['name'], hashlib.md5(raw).hexdigest() == f['md5'], '%d bytes' % len(raw))
        p = os.path.join(tmp, f['name'])
        open(p, 'wb').write(raw)
        files[f['name']] = p

    def tsv(name):
        return pd.read_csv(files[name], sep='\t', dtype=str, keep_default_na=False, na_values=[], quoting=3, encoding='utf-8')

    names = tsv('traveler-names-gender-and-entry-origin.tsv')
    dates = tsv('dates-of-birth-and-death.tsv')
    trav = tsv('travels.tsv')
    for df in (names, dates, trav):
        df.columns = [c.strip() for c in df.columns]
        for c in df.columns:
            df[c] = df[c].str.rstrip('\r')
    check('deposit has 6,007 entries', len(names) == NUM['entries_total'] and names['Entry ID'].is_unique, str(len(names)))
    b = dates[dates['birthDate'].str.fullmatch(r'\d{4}')][['Entry ID', 'birthDate']].copy()
    b['b'] = b['birthDate'].astype(int)
    check('entries with a birth year', len(b) == NUM['entries_with_birth_year'], str(len(b)))
    long = pd.concat([trav[['Entry ID', 'Italy', 'visitStartYear']].rename(columns={'visitStartYear': 'y'}),
                      trav[['Entry ID', 'Italy', 'visitlEndYear']].rename(columns={'visitlEndYear': 'y'})])
    long = long[long['y'].str.fullmatch(r'\d{4}')].copy()
    long['y'] = long['y'].astype(int)
    firstA = long.groupby('Entry ID')['y'].min().rename('A')
    firstB = long[long['Italy'] == 'TRUE'].groupby('Entry ID')['y'].min().rename('B')
    ts = trav[trav['tourStartFrom'].str.fullmatch(r'\d{4}')].copy()
    ts['c'] = ts['tourStartFrom'].astype(int)
    firstC = ts.groupby('Entry ID')['c'].min().rename('C')
    check('entries with at least one dated stay', int(firstA.shape[0]) == NUM['entries_with_dated_stay'], str(firstA.shape[0]))
    t = b.set_index('Entry ID').join(firstA, how='inner').join(firstB).join(firstC)
    t['age'] = t['A'] - t['b']
    got = counts_from_ages(t['age'])
    ages_tbl = t
    # the derived table must agree row by row with this recomputation
    d = derived.set_index('entry_id')
    same_ids = set(d.index) == set(t.index)
    check('derived table covers the same entries as the recomputation', same_ids)
    if same_ids:
        j = t.join(d)
        check('age_at_first_travel identical in every row of data/ages_all_dated.csv',
              bool((j['age'].astype(int) == j['age_at_first_travel'].astype(int)).all()))
        bb = j['B'].map(lambda v: '' if pd.isna(v) else str(int(v)))
        cc = j['C'].map(lambda v: '' if pd.isna(v) else str(int(v)))
        check('first_year_in_italy and tour_start_min identical in every row',
              bool((bb == j['first_year_in_italy']).all() and (cc == j['tour_start_min']).all()))
    for lab, col in (('B', 'B'), ('C', 'C')):
        a = (t[col] - t['b']).dropna()
        for th in (18, 16, 13):
            check('definition %s: under %d' % (lab, th), int((a < th).sum()) == NUM['alt_%s_under_%d' % (lab, th)], str(int((a < th).sum())))
    o = t.join(names.set_index('Entry ID')[['entryOrigin']])
    u = o[o['age'] < 18]
    ad = o[o['age'] >= 18]
    check('under-18 who are Dictionary headword entries', int((u['entryOrigin'] == 'From the Dictionary').sum()) == NUM['under_18_dictionary_headwords'])
    check('share of under-18 who are not headword entries', abs((u['entryOrigin'] != 'From the Dictionary').mean() - NUM['share_not_headword_under_18']) < 5e-4)
    check('share of travellers aged 18 or more who are not headword entries', abs((ad['entryOrigin'] != 'From the Dictionary').mean() - NUM['share_not_headword_aged_18_plus']) < 5e-4)

for k in ('dated_travellers', 'born_during_recorded_stay', 'under_18', 'under_16', 'under_13',
          'under_18_excluding_born_during_stay', 'under_16_excluding_born_during_stay',
          'under_13_excluding_born_during_stay', 'age_median', 'age_mean'):
    check('headline: %s = %s' % (k, NUM[k]), got[k] == NUM[k], 'recomputed %s' % got[k])
for th in (18, 16, 13):
    sh = round(got['under_%d' % th] / got['dated_travellers'], 4)
    check('share under %d of dated travellers' % th, abs(sh - NUM['share_under_%d' % th]) < 1e-9, str(sh))

young = rd('young_travellers.csv')
u18 = sorted([r['entry_id'] for r in young if r['under_18'] == '1'], key=float)
check('young_travellers.csv lists the same under-18 entries as the age table', len(u18) == NUM['under_18'] and
      set(u18) == set(derived[derived['age_at_first_travel'].astype(int) < 18]['entry_id']))
check('every row of young_travellers.csv has identifier, name, birth year, first year, age and their sources',
      all(r['entry_id'] and r['name_as_given'] and r['birth_year'] and r['first_travel_year'] and r['age_at_first_travel'] != ''
          and r['birth_source'] and r['first_travel_source'] and r['name_source'] for r in young))
check('ages in young_travellers.csv equal first year minus birth year',
      all(int(r['first_travel_year']) - int(r['birth_year']) == int(r['age_at_first_travel']) for r in young))

# ---------------------------------------------------------------------------------------------- 2. samples
ALLOC = collections.OrderedDict([
    ('S1 child word', 60), ('S2 stated age under 21', 12), ('S3 family', 45), ('S4 son or daughter', 50),
    ('S5 other kin', 10), ('S6 birth word', 6), ('S7 brother or sister', 18), ('S8 pupil, governess, nurse, Master', 9)])
frame = rd('mention_frame.csv')
rng = random.Random(SEED)
redraw = []
for s, n in ALLOC.items():
    units = sorted([r['entry_id'] for r in frame if r['stratum'] == s and not r['duplicate_text_of']], key=float)
    for k, e in enumerate(rng.sample(units, min(n, len(units))), start=1):
        redraw.append((e, s, str(len(units)), str(k)))
samp = [(r['entry_id'], r['stratum'], r['stratum_units'], r['draw_order']) for r in rd('mention_sample_units.csv')]
check('mention sample is the seeded random draw from the frame (python %d.%d)' % sys.version_info[:2], redraw == samp, '%d units' % len(samp))
frame_units = sum(1 for r in frame if not r['duplicate_text_of'] and not r['stratum'].startswith('S0'))
check('frame: entries with at least one matched term', frame_units == NUM['mention_frame_entries'], str(frame_units))
hits = rd('mention_hits.csv')
core = ('child', 'age_under21', 'family', 'son_daughter', 'other_kin', 'birth')
check('matched terms after removing duplicate texts', sum(1 for h in hits if not h['duplicate_text_of']) == NUM['mention_terms_matched'])
check('core matched terms', sum(1 for h in hits if not h['duplicate_text_of'] and h['group'] in core) == NUM['mention_core_terms_matched'])

uw = rd('undated_with_parent.csv')
pop = sorted([r['entry_id'] for r in uw if r['bound_category'] not in ('bound under 18', 'first year before the marriage')], key=float)
rng = random.Random(SEED)
check('undated-entry sample is the seeded random draw', rng.sample(pop, 50) == [r['entry_id'] for r in rd('undated_sample_units.csv')])
rng = random.Random(SEED)
check('under-18 hand-check sample is the seeded random draw', rng.sample(u18, 40) == [r['entry_id'] for r in rd('young_check_sample_units.csv')])

# ---------------------------------------------------------------------------------------------- 3. estimates
ms = rd('mention_sample_classified.csv')
codes = collections.Counter(r['code'] for r in ms)
check('mention sample: 210 units, codes as reported', len(ms) == NUM['mention_sample_size'] and
      all(codes.get(c, 0) == NUM['mention_sample_code_' + c] for c in 'YPUEAN'), str(dict(codes)))
gen = np.random.default_rng(20261127)


def interval(strata, draws=400000):
    pos = [(N, n, k) for N, n, k in strata if k > 0]
    zero = [(N, n, k) for N, n, k in strata if k == 0]
    if zero:
        NN = sum(N for N, _, _ in zero)
        pos.append((NN, NN * NN / sum(N * N / n for N, n, _ in zero), 0))
    tot = np.zeros(draws)
    for N, n, k in pos:
        tot += N * gen.beta(k + 0.5, n - k + 0.5, size=draws)
    return np.percentile(tot, [2.5, 97.5])


strata = sorted({r['stratum'] for r in ms})
for tier, cs in (('explicit_or_probable', ('Y', 'P')), ('incl_unresolved', ('Y', 'P', 'U'))):
    pe = pc = 0.0
    st = []
    for s in strata:
        R = [r for r in ms if r['stratum'] == s]
        N = int(R[0]['stratum_units']); n = len(R)
        k = sum(1 for r in R if r['code'] in cs)
        pe += N * k / n
        pc += N / n * sum(int(r['n_min']) / int(r['frame_entries_sharing_this_text']) for r in R if r['code'] in cs)
        st.append((N, n, k))
    lo, hi = interval(st)
    check('mentions (%s): point estimate of entries' % tier, abs(round(pe, 1) - NUM['mention_entries_%s_point' % tier]) < 1e-9, str(round(pe, 1)))
    check('mentions (%s): minimum number of persons' % tier, abs(round(pc, 1) - NUM['mention_persons_%s_point' % tier]) < 1e-9, str(round(pc, 1)))
    check('mentions (%s): 95%% interval' % tier, abs(lo - NUM['mention_entries_%s_low' % tier]) < 1.5 and
          abs(hi - NUM['mention_entries_%s_high' % tier]) < 1.5, '%.1f to %.1f' % (lo, hi))

us = rd('undated_sample_classified.csv')
uc = collections.Counter(r['code'] for r in us)
check('undated sample: 50 units, codes as reported', len(us) == 50 and all(uc.get(c, 0) == NUM['undated_sample_code_' + c] for c in ('M', 'Mp', 'A', 'X')), str(dict(uc)))
check('undated entries travelling with a parent who has an entry', len(uw) == NUM['undated_with_parent_entries'], str(len(uw)))
settled = sum(1 for r in uw if r['bound_category'] == 'bound under 18')
check('of which settled as under 18 by the marriage-year rule', settled == NUM['undated_settled_by_rule'], str(settled))
summ = json.load(open(os.path.join(DATA, 'undated_summary.json')))
v = summ['validation_on_entries_with_birth_year']
if not OFFLINE:
    # recompute the validation of the marriage-year rule on the entries that do have a birth year
    par = tsv('parents.tsv'); mar = tsv('marriages.tsv')
    for df in (par, mar):
        df.columns = [c.strip() for c in df.columns]
        for c in df.columns:
            df[c] = df[c].str.rstrip('\r')
    span = long.groupby('Entry ID')['y'].agg(['min', 'max'])
    my = mar[mar['yearOfMarriage'].str.strip().str.fullmatch(r'\d{4}')].copy()
    my['m'] = my['yearOfMarriage'].str.strip().astype(int)
    mmin = my.groupby('Entry ID')['m'].min()
    bd = dict(zip(b['Entry ID'], b['b']))
    ids = set(names['Entry ID'])
    links = collections.defaultdict(list)
    for c, p in zip(par['Entry ID'], par['Parent ID'].str.strip()):
        if p in ids and p not in links[c]:
            links[c].append(p)
    n_ok = n_all = n_und = n_und_settled = 0
    for c, ps in links.items():
        if c not in span.index:
            continue
        ov = [p for p in ps if p in span.index and span.loc[c, 'min'] <= span.loc[p, 'max'] and span.loc[p, 'min'] <= span.loc[c, 'max']]
        if not ov:
            continue
        ms_ = [int(mmin[p]) for p in ov if p in mmin.index]
        bound = (int(span.loc[c, 'min']) - min(ms_)) if ms_ else None
        if c in bd:
            if bound is not None and 0 <= bound < 18:
                n_all += 1
                n_ok += int(span.loc[c, 'min'] - bd[c] < 18)
        else:
            n_und += 1
            n_und_settled += int(bound is not None and 0 <= bound < 18)
    check('marriage-year rule on dated entries: %d of %d under 18' % (v['bound under 18']['under_18'], v['bound under 18']['n']),
          (n_ok, n_all) == (v['bound under 18']['under_18'], v['bound under 18']['n']), '%d of %d' % (n_ok, n_all))
    check('undated population and rule recomputed from the deposit', (n_und, n_und_settled) == (NUM['undated_with_parent_entries'], NUM['undated_settled_by_rule']), '%d, %d' % (n_und, n_und_settled))
rule_ok = v['bound under 18']['under_18'] / v['bound under 18']['n']
base_n = sum(v[k]['n'] for k in ('bound 18-24', 'bound 25 or more', 'no exact marriage year'))
base_k = sum(v[k]['under_18'] for k in ('bound 18-24', 'bound 25 or more', 'no exact marriage year'))
Nu = len(pop); nu = len(us)
k_low = uc['M'] + uc['Mp']; k_high = k_low + uc['X']
lo1, _ = interval([(Nu, nu, k_low)]); _, hi2 = interval([(Nu, nu, k_high)])
low = settled * rule_ok + 1 + lo1
central = settled * rule_ok + 1 + Nu * (k_low + uc['X'] * base_k / base_n) / nu
high = settled + 1 + hi2
check('undated minors: low, central, high', abs(low - NUM['undated_minors_low']) < 2 and abs(round(central) - NUM['undated_minors_central']) < 1e-9
      and abs(high - NUM['undated_minors_high']) < 2, '%.0f, %.0f, %.0f' % (low, central, high))

yc = collections.Counter(r['result'] for r in rd('young_check_sample_classified.csv'))
check('hand check of 40 under-18 rows: supported / not supported / not checkable',
      (yc['supported'], yc['not supported'], yc['not checkable']) == (NUM['hand_check_supported'], NUM['hand_check_not_supported'], NUM['hand_check_not_checkable']), str(dict(yc)))

print()
if FAIL:
    print('%d check(s) FAILED: %s' % (len(FAIL), '; '.join(FAIL)))
    sys.exit(1)
print('all checks passed (%s mode)' % ('offline' if OFFLINE else 'online'))
