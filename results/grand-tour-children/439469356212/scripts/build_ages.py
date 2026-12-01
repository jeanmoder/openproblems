#!/usr/bin/env python3
"""Step 2 of case 439469356212: age at first recorded year of travel for every Grand Tour Explorer
entry that has a birth year and at least one dated stay.

Input : the "Primary Dataset for Explorer in WMT" (Stanford Digital Repository, druid zw306dd1178, version 2,
        CC BY-NC-ND 4.0), files dates-of-birth-and-death.tsv, travels.tsv,
        traveler-names-gender-and-entry-origin.tsv, places-of-birth-and-death.tsv, parents.tsv.
Output: ages_all_dated.csv   one row per dated traveller (identifiers and derived values only, no names)
        young_travellers.csv travellers aged 20 or less at first recorded travel (with name as given)
        ages_summary.json    every headline count

Usage : python build_ages.py <dir with the SDR tsv files> <output dir>

Rules (also written out in RESULT.md):
  birth year  = dates-of-birth-and-death.tsv:birthDate (four digits). The marker column is kept and classified,
                never used to alter the year.
  first year  = definition A (main): the smallest year found in visitStartYear or visitlEndYear over all of the
                traveller's rows in travels.tsv (departure and transit rows outside Italy included).
                definition B: the same, rows with Italy == TRUE only.
                definition C: the smallest tourStartFrom.
  age         = first year - birth year (difference of calendar years: the age reached during that year;
                the age in completed years on arrival is this number or one less).
"""
import csv, json, re, sys, os, collections, statistics

SRC = sys.argv[1]
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)


def read_tsv(name):
    with open(os.path.join(SRC, name), encoding='utf-8', newline='') as f:
        rows = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    head = [h.strip() for h in rows[0]]
    out = []
    for i, r in enumerate(rows[1:], start=2):          # i = line number in the file
        if not any(c.strip() for c in r):
            continue
        r = r + [''] * (len(head) - len(r))
        d = {h: r[j].rstrip('\r') for j, h in enumerate(head)}
        d['_line'] = i
        out.append(d)
    return out


names = read_tsv('traveler-names-gender-and-entry-origin.tsv')
dates = read_tsv('dates-of-birth-and-death.tsv')
travels = read_tsv('travels.tsv')
places = read_tsv('places-of-birth-and-death.tsv')
parents = read_tsv('parents.tsv')
marriages = read_tsv('marriages.tsv')

NAME = {r['Entry ID']: r for r in names}
assert len(NAME) == len(names)


def yr(s):
    s = s.strip()
    return int(s) if re.fullmatch(r'\d{4}', s) else None


# ---------- birth years and their markers ----------
def birth_marker_class(m):
    t = m.strip().lower()
    if t == '' or t == 'b.':
        return 'none'
    if t in ('c.', 'c'):
        return 'circa'
    if t == '?':
        return 'query'
    if t.startswith('/'):
        return 'alt_year_circa' if 'c.' in t else 'alt_year'
    if t in ('after', 'aft.', '-after'):
        return 'after'
    if t in ('before', 'by'):
        return 'before_or_by'
    return 'other'


BIRTH = {}
for r in dates:
    b = yr(r['birthDate'])
    if b is not None:
        BIRTH[r['Entry ID']] = (b, r['birthDateMarker'], birth_marker_class(r['birthDateMarker']), r['_line'])

# ---------- travel rows ----------
APPROX = {'c.', 'c,', '?', '[?]', '[', 'between', 'betw.', 'or', '/', 'after', '-after', 'before', 'prob.', 'expected'}


def marker_class(m):
    toks = [t.strip().lower() for t in re.split(r'[;,]', m) if t.strip()]
    if not toks:
        return 'none'
    if any(t in APPROX for t in toks):
        return 'approximate'
    if any(t in ('by', '-by', 'd. by') for t in toks):
        return 'by'
    if any(t in ('-', '-mid') for t in toks):
        return 'open_ended'
    return 'qualifier_only'       # dep., arr., ret., early, late, mid-, season names, end, left, from ...


byid = collections.defaultdict(list)
for r in travels:
    byid[r['Entry ID']].append(r)
assert set(byid) == set(NAME), 'travels.tsv and the names table must cover the same entries'

ITALY_PLACES = {r['placeOfVisit'].strip() for r in travels if r['Italy'] == 'TRUE'}
BPLACE = {r['Entry ID']: r['birthPlace'].strip() for r in places if r['birthPlace'].strip()}


def first_year(rows, italy_only=False):
    best = None
    for r in rows:
        if italy_only and r['Italy'] != 'TRUE':
            continue
        for field in ('visitStartYear', 'visitlEndYear'):      # 'visitlEndYear' is the column name in the deposit
            y = yr(r[field])
            if y is None:
                continue
            if best is None or y < best[0]:
                best = (y, field, r)
    return best


def span(rows):
    ys = [yr(r[f]) for r in rows for f in ('visitStartYear', 'visitlEndYear')]
    ys = [y for y in ys if y is not None]
    return (min(ys), max(ys)) if ys else None


SPAN = {k: span(v) for k, v in byid.items()}

# parents who themselves have an entry, and whose recorded years overlap the child's
PARENT_OVERLAP = collections.defaultdict(list)
for r in parents:
    c, p = r['Entry ID'], r['Parent ID'].strip()
    if p and p in NAME and SPAN.get(c) and SPAN.get(p):
        if SPAN[c][0] <= SPAN[p][1] and SPAN[p][0] <= SPAN[c][1]:
            PARENT_OVERLAP[c].append(p)

# spouses who have an entry (marriages.tsv: spouseEntryID)
SPOUSE = collections.defaultdict(set)
for r in marriages:
    sp = r.get('spouseEntryID', '').strip()
    if sp:
        SPOUSE[r['Entry ID']].add(sp); SPOUSE[sp].add(r['Entry ID'])

# ---------- one row per dated traveller ----------
rows_out = []
n_birth = len(BIRTH)
n_with_year = sum(1 for k in NAME if first_year(byid[k]))
for eid in NAME:                      # file order of the names table
    if eid not in BIRTH:
        continue
    fa = first_year(byid[eid])
    if fa is None:
        continue
    b, bm_raw, bm_class, bline = BIRTH[eid]
    fb = first_year(byid[eid], italy_only=True)
    cs = [yr(r['tourStartFrom']) for r in byid[eid]]
    cs = [c for c in cs if c is not None]
    yC = min(cs) if cs else None
    yA, fieldA, rowA = fa
    ageA = yA - b
    ageB = (fb[0] - b) if fb else None
    ageC = (yC - b) if yC is not None else None
    fm = marker_class(rowA['markers'])
    rows_out.append({
        'entry_id': eid,
        'name_as_given': NAME[eid]['travelerNames'],
        'gender': NAME[eid]['gender'],
        'entry_origin': NAME[eid]['entryOrigin'],
        'origin_entry_id': NAME[eid]['originEntryID'],
        'birth_year': b,
        'birth_marker': bm_raw.strip(),
        'birth_marker_class': bm_class,
        'birth_source': 'dates-of-birth-and-death.tsv line %d: birthDate, birthDateMarker' % bline,
        'first_travel_year': yA,
        'first_travel_place': rowA['placeOfVisit'],
        'first_travel_place_in_italy': rowA['Italy'],
        'first_travel_markers': rowA['markers'].strip(),
        'first_travel_marker_class': fm,
        'first_travel_source': 'travels.tsv line %d: %s' % (rowA['_line'], fieldA),
        'age_at_first_travel': ageA,
        'first_year_in_italy': fb[0] if fb else '',
        'first_year_in_italy_source': ('travels.tsv line %d: %s' % (fb[2]['_line'], fb[1])) if fb else '',
        'age_at_first_year_in_italy': ageB if ageB is not None else '',
        'tour_start_min': yC if yC is not None else '',
        'tour_start_source': 'travels.tsv: min tourStartFrom' if yC is not None else '',
        'age_at_tour_start': ageC if ageC is not None else '',
        'born_during_recorded_stay': int(ageA <= 0),
        'birth_place': BPLACE.get(eid, ''),
        'birth_place_is_italian_place': int(BPLACE.get(eid, '') in ITALY_PLACES) if BPLACE.get(eid) else '',
        'parent_entry_ids_overlapping': ';'.join(PARENT_OVERLAP.get(eid, [])),
        'firm_dates': int(bm_class == 'none' and fm in ('none', 'qualifier_only', 'by', 'open_ended')),
        # an entry made from the spouse's entry usually carries the spouse's itinerary, so its first year can be
        # earlier than the person's own arrival
        'extracted_from_spouse_entry': int(NAME[eid]['originEntryID'].strip() != '' and NAME[eid]['originEntryID'].strip() in SPOUSE.get(eid, ())),
    })

N = len(rows_out)


def band(a):
    if a <= 0: return '00 born during recorded stay (age 0 or less)'
    if a <= 5: return '01-05'
    if a <= 12: return '06-12'
    if a <= 15: return '13-15'
    if a <= 17: return '16-17'
    if a <= 20: return '18-20'
    if a <= 25: return '21-25'
    if a <= 30: return '26-30'
    if a <= 40: return '31-40'
    if a <= 50: return '41-50'
    if a <= 60: return '51-60'
    return '61+'


for r in rows_out:
    r['age_band'] = band(r['age_at_first_travel'])


def count(pred):
    return sum(1 for r in rows_out if pred(r))


def under(th, key='age_at_first_travel', positive_only=False, rows=None):
    rows = rows_out if rows is None else rows
    n = 0
    for r in rows:
        a = r[key]
        if a == '' or a is None:
            continue
        if a < th and (not positive_only or a > 0):
            n += 1
    return n


ages = [r['age_at_first_travel'] for r in rows_out]
ages_pos = [a for a in ages if a > 0]
summary = collections.OrderedDict()
summary['entries_total'] = len(NAME)
summary['entries_with_birth_year'] = n_birth
summary['entries_with_at_least_one_dated_stay'] = n_with_year
summary['dated_travellers'] = N
summary['birth_marker_classes_among_dated'] = dict(collections.Counter(r['birth_marker_class'] for r in rows_out))
summary['first_travel_marker_classes_among_dated'] = dict(collections.Counter(r['first_travel_marker_class'] for r in rows_out))
summary['age_min'] = min(ages); summary['age_max'] = max(ages)
summary['age_mean'] = round(statistics.mean(ages), 2); summary['age_median'] = statistics.median(ages)
q = statistics.quantiles(ages, n=4, method='inclusive')
summary['age_quartiles'] = q
summary['age_mean_excluding_age_le0'] = round(statistics.mean(ages_pos), 2)
summary['age_median_excluding_age_le0'] = statistics.median(ages_pos)
summary['age_bands'] = dict(sorted(collections.Counter(r['age_band'] for r in rows_out).items()))
summary['age_histogram'] = {str(k): v for k, v in sorted(collections.Counter(ages).items())}
summary['born_during_recorded_stay_age_le0'] = count(lambda r: r['age_at_first_travel'] <= 0)
main = collections.OrderedDict()
for th in (18, 16, 13):
    k = under(th); kp = under(th, positive_only=True)
    main['under_%d' % th] = {
        'count_including_born_during_stay': k, 'share_of_dated': round(k / N, 4),
        'count_excluding_born_during_stay': kp, 'share_of_dated_excl': round(kp / N, 4),
        'count_boundary_inclusive_age_le_%d' % th: count(lambda r, th=th: r['age_at_first_travel'] <= th),
        'count_boundary_inclusive_excluding_born_during_stay': count(lambda r, th=th: 0 < r['age_at_first_travel'] <= th),
    }
summary['main_definition_A'] = main
alt = collections.OrderedDict()
for lab, key in (('B_first_year_in_italy', 'age_at_first_year_in_italy'), ('C_tour_start', 'age_at_tour_start')):
    nn = count(lambda r, key=key: r[key] != '')
    alt[lab] = {'n': nn, 'age_le0': count(lambda r, key=key: r[key] != '' and r[key] <= 0)}
    for th in (18, 16, 13):
        alt[lab]['under_%d' % th] = under(th, key)
        alt[lab]['under_%d_excluding_age_le0' % th] = under(th, key, positive_only=True)
summary['alternative_definitions'] = alt
# robust core / inclusive union across the three definitions
for th in (18, 16, 13):
    allthree = count(lambda r, th=th: r['age_at_first_travel'] < th and r['age_at_first_year_in_italy'] != '' and r['age_at_first_year_in_italy'] < th and r['age_at_tour_start'] != '' and r['age_at_tour_start'] < th)
    anyone = count(lambda r, th=th: r['age_at_first_travel'] < th or (r['age_at_first_year_in_italy'] != '' and r['age_at_first_year_in_italy'] < th) or (r['age_at_tour_start'] != '' and r['age_at_tour_start'] < th))
    summary['under_%d_under_all_three_definitions' % th] = allthree
    summary['under_%d_under_any_definition' % th] = anyone
# firmness of dates
firm = [r for r in rows_out if r['firm_dates']]
summary['firm_dates_subset'] = {'n': len(firm)}
for th in (18, 16, 13):
    summary['firm_dates_subset']['under_%d' % th] = under(th, rows=firm)
    summary['firm_dates_subset']['under_%d_excluding_born_during_stay' % th] = under(th, positive_only=True, rows=firm)
# +-2 years on circa / query / alt-year birth years
soft = ('circa', 'query', 'alt_year', 'alt_year_circa', 'other')
sens = collections.OrderedDict()
for th in (18, 16, 13):
    lo = hi = 0
    for r in rows_out:
        a = r['age_at_first_travel']
        if a <= 0:
            continue
        if r['birth_marker_class'] in soft:
            lo += (a + 2 < th); hi += (a - 2 < th)
        elif r['birth_marker_class'] == 'after':          # born later than stated: younger than computed
            lo += (a < th); hi += (a < th)
        elif r['birth_marker_class'] == 'before_or_by':   # born earlier: older than computed
            lo += 0; hi += (a < th)
        else:
            lo += (a < th); hi += (a < th)
    sens['under_%d_excl_born_during_stay_low_high' % th] = [lo, hi]
summary['sensitivity_soft_birth_years_pm2'] = sens
# who are they
u18 = [r for r in rows_out if r['age_at_first_travel'] < 18]
u18p = [r for r in u18 if r['age_at_first_travel'] > 0]
summary['under_18_by_entry_origin'] = dict(collections.Counter(r['entry_origin'] for r in u18))
summary['under_18_excl_born_during_stay_by_entry_origin'] = dict(collections.Counter(r['entry_origin'] for r in u18p))
summary['under_18_by_gender'] = dict(collections.Counter(r['gender'] for r in u18))
summary['under_18_excl_born_during_stay_by_gender'] = dict(collections.Counter(r['gender'] for r in u18p))
summary['dated_by_entry_origin'] = dict(collections.Counter(r['entry_origin'] for r in rows_out))
summary['aged_18_or_more_by_entry_origin'] = dict(collections.Counter(r['entry_origin'] for r in rows_out if r['age_at_first_travel'] >= 18))
_dict = 'From the Dictionary'
_u = [r for r in rows_out if r['age_at_first_travel'] < 18]; _a = [r for r in rows_out if r['age_at_first_travel'] >= 18]
_up = [r for r in _u if r['age_at_first_travel'] > 0]
summary['share_not_a_dictionary_headword'] = {
    'under_18': round(sum(1 for r in _u if r['entry_origin'] != _dict) / len(_u), 4),
    'under_18_excluding_born_during_stay': round(sum(1 for r in _up if r['entry_origin'] != _dict) / len(_up), 4),
    'aged_18_or_more': round(sum(1 for r in _a if r['entry_origin'] != _dict) / len(_a), 4)}
summary['dictionary_headword_entries_dated'] = sum(1 for r in rows_out if r['entry_origin'] == _dict)
summary['dictionary_headword_entries_under_18'] = sum(1 for r in _u if r['entry_origin'] == _dict)
summary['dictionary_headword_entries_under_18_excluding_born_during_stay'] = sum(1 for r in _up if r['entry_origin'] == _dict)
summary['dated_by_gender'] = dict(collections.Counter(r['gender'] for r in rows_out))
summary['all_entries_by_entry_origin'] = dict(collections.Counter(r['entryOrigin'] for r in names))
summary['entries_with_birth_year_by_entry_origin'] = dict(collections.Counter(NAME[k]['entryOrigin'] for k in BIRTH))
summary['under_18_with_parent_entry_overlapping'] = count(lambda r: r['age_at_first_travel'] < 18 and r['parent_entry_ids_overlapping'] != '')
summary['under_18_excl_born_during_stay_with_parent_entry_overlapping'] = count(lambda r: 0 < r['age_at_first_travel'] < 18 and r['parent_entry_ids_overlapping'] != '')
dec = collections.Counter(); decu = collections.Counter()
for r in rows_out:
    d = (r['first_travel_year'] // 10) * 10
    dec[d] += 1
    if 0 < r['age_at_first_travel'] < 18:
        decu[d] += 1
summary['by_decade_of_first_travel'] = {str(d): {'dated': dec[d], 'under_18_excl_born_during_stay': decu[d]} for d in sorted(dec)}
summary['under_18_extracted_from_spouse_entry'] = count(lambda r: r['age_at_first_travel'] < 18 and r['extracted_from_spouse_entry'])
summary['under_18_excl_born_during_stay_extracted_from_spouse_entry'] = count(lambda r: 0 < r['age_at_first_travel'] < 18 and r['extracted_from_spouse_entry'])
summary['negative_age_entries'] = [r['entry_id'] for r in rows_out if r['age_at_first_travel'] < 0]

with open(os.path.join(OUT, 'ages_summary.json'), 'w', encoding='utf-8') as f:
    json.dump(summary, f, indent=1, ensure_ascii=False)

cols_all = ['entry_id', 'gender', 'entry_origin', 'origin_entry_id', 'birth_year', 'birth_marker', 'birth_marker_class',
            'first_travel_year', 'first_travel_place_in_italy', 'first_travel_markers', 'first_travel_marker_class',
            'age_at_first_travel', 'age_band', 'first_year_in_italy', 'age_at_first_year_in_italy', 'tour_start_min',
            'age_at_tour_start', 'born_during_recorded_stay', 'birth_place_is_italian_place',
            'parent_entry_ids_overlapping', 'firm_dates', 'extracted_from_spouse_entry']
with open(os.path.join(OUT, 'ages_all_dated.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols_all, extrasaction='ignore', lineterminator='\n')
    w.writeheader(); w.writerows(rows_out)

cols_young = ['entry_id', 'name_as_given', 'gender', 'entry_origin', 'origin_entry_id', 'birth_year', 'birth_marker',
              'birth_source', 'first_travel_year', 'first_travel_place', 'first_travel_markers', 'first_travel_source',
              'age_at_first_travel', 'age_band', 'under_18', 'under_16', 'under_13', 'born_during_recorded_stay',
              'first_year_in_italy', 'first_year_in_italy_source', 'age_at_first_year_in_italy', 'tour_start_min',
              'tour_start_source', 'age_at_tour_start', 'birth_place', 'parent_entry_ids_overlapping', 'firm_dates',
              'extracted_from_spouse_entry', 'name_source']
young = []
for r in rows_out:
    vals = [r['age_at_first_travel']] + [r[k] for k in ('age_at_first_year_in_italy', 'age_at_tour_start') if r[k] != '']
    if min(vals) <= 20:
        r = dict(r)
        a = r['age_at_first_travel']
        r['under_18'] = int(a < 18); r['under_16'] = int(a < 16); r['under_13'] = int(a < 13)
        r['name_source'] = 'traveler-names-gender-and-entry-origin.tsv line %d: travelerNames' % NAME[r['entry_id']]['_line']
        young.append(r)
with open(os.path.join(OUT, 'young_travellers.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols_young, extrasaction='ignore', lineterminator='\n')
    w.writeheader(); w.writerows(young)

print('dated travellers', N, '| rows in young_travellers.csv', len(young))
print(json.dumps({k: summary[k] for k in ['entries_total', 'entries_with_birth_year', 'entries_with_at_least_one_dated_stay', 'dated_travellers', 'age_min', 'age_max', 'age_mean', 'age_median', 'age_quartiles', 'age_mean_excluding_age_le0', 'age_median_excluding_age_le0', 'born_during_recorded_stay_age_le0']}))
print(json.dumps(summary['age_bands']))
print(json.dumps(summary['main_definition_A'], indent=0))
print(json.dumps(summary['alternative_definitions']))
for th in (18, 16, 13):
    print(th, 'all three:', summary['under_%d_under_all_three_definitions' % th], 'any:', summary['under_%d_under_any_definition' % th])
print(json.dumps(summary['firm_dates_subset'])); print(json.dumps(summary['sensitivity_soft_birth_years_pm2']))
print(json.dumps(summary['birth_marker_classes_among_dated'])); print(json.dumps(summary['first_travel_marker_classes_among_dated']))
for k in ['aged_18_or_more_by_entry_origin', 'share_not_a_dictionary_headword', 'dictionary_headword_entries_dated', 'dictionary_headword_entries_under_18', 'dictionary_headword_entries_under_18_excluding_born_during_stay', 'under_18_by_entry_origin', 'under_18_excl_born_during_stay_by_entry_origin', 'under_18_by_gender', 'under_18_excl_born_during_stay_by_gender', 'dated_by_entry_origin', 'dated_by_gender', 'all_entries_by_entry_origin', 'entries_with_birth_year_by_entry_origin', 'under_18_with_parent_entry_overlapping', 'under_18_excl_born_during_stay_with_parent_entry_overlapping', 'under_18_extracted_from_spouse_entry', 'under_18_excl_born_during_stay_extracted_from_spouse_entry', 'negative_age_entries']:
    print(k, json.dumps(summary[k]))
print(json.dumps(summary['by_decade_of_first_travel']))
