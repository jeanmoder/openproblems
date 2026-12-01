#!/usr/bin/env python3
"""Cross-check: minimum age per entry in the table published with Rosemary Sweet's essay
(Stanford Digital Repository, druid mz598ph0356, file travelers-itineraries-with-age-age-groups-timeslices.tsv,
column 'age', one value per visit) against age_at_first_travel in ages_all_dated.csv.

Usage: python crosscheck_sweet.py <travelers-itineraries-with-age-age-groups-timeslices.tsv> <build dir>
Writes crosscheck_sweet.json in the build dir.
"""
import csv, collections, json, sys, os
SWEET, BUILD = sys.argv[1], sys.argv[2]
rows = list(csv.reader(open(SWEET, encoding='utf-8', newline=''), delimiter='\t', quoting=csv.QUOTE_NONE))
h = rows[0]; ix = {k: i for i, k in enumerate(h)}
mn = {}
for r in rows[1:]:
    if len(r) < len(h):
        continue
    a = r[ix['age']].strip()
    try:
        a = int(a)
    except ValueError:
        continue
    e = r[ix['Entry ID']]
    mn[e] = min(mn.get(e, 10 ** 6), a)
A = {r['entry_id']: int(r['age_at_first_travel']) for r in csv.DictReader(open(os.path.join(BUILD, 'ages_all_dated.csv'), encoding='utf-8'))}
both = set(mn) & set(A)
d = collections.Counter(mn[e] - A[e] for e in both)
out = {'entries_with_age_in_sweet_file': len(mn), 'entries_in_both': len(both),
       'same_minimum_age': sum(1 for e in both if mn[e] == A[e]),
       'differences': {str(k): v for k, v in sorted(d.items())},
       'entries_that_differ': sorted(e for e in both if mn[e] != A[e]),
       'dated_entries_without_an_age_in_sweet_file': len(set(A) - set(mn)),
       'sweet_ages_for_entries_without_birth_year_in_the_deposit': len(set(mn) - set(A))}
json.dump(out, open(os.path.join(BUILD, 'crosscheck_sweet.json'), 'w'), indent=1)
print(json.dumps(out))
