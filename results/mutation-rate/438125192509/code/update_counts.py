#!/usr/bin/env python
"""Counts for the update, computed from estimates.csv only.

Usage:  python code/update_counts.py        (prints the counts and writes data/update_counts.json)

Counting rules
  direct       rows with counts_as_direct_estimate = yes (pedigree or trio design; no mutation-accumulation study exists
               for these groups). 'borderline' rows (other designs) are reported separately and never added in.
  species      a row with n_species_covered = 1 gives a species-specific estimate. Rows covering several species
               (three Lake Malawi cichlids pooled; an interspecific Midas cichlid cross) are counted as
               'species covered only by a pooled or cross estimate' unless the species also has its own row.
  paper set    rows with in_seed_analysis_set = yes are the estimates the seed paper analysed.
"""
import csv, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def species_names(row):
    if int(row['n_species_covered']) == 1:
        return [row['species']]
    names = re.findall(r'[A-Z][a-z]+ [a-z]+', row['species'])
    assert len(names) == int(row['n_species_covered']), row['species']
    return names


def group_counts(rows, group):
    g = [r for r in rows if r['taxon_group'] == group]
    direct = [r for r in g if r['counts_as_direct_estimate'] == 'yes']
    border = [r for r in g if r['counts_as_direct_estimate'] == 'borderline']

    def specific(rs):
        return {r['species'] for r in rs if int(r['n_species_covered']) == 1}

    def pooled_only(rs):
        return {n for r in rs if int(r['n_species_covered']) > 1 for n in species_names(r)} - specific(rs)

    paper = [r for r in direct if r['in_seed_analysis_set'] == 'yes']
    sp_now, sp_paper = specific(direct), specific(paper)
    return {
        'rows': len(g),
        'direct_rows': len(direct),
        'borderline_rows': len(border),
        'direct_rows_with_verified_rate': sum(1 for r in direct if r['mu_per_site_per_generation'] and r['value_verified_in_primary'] == 'yes'),
        'direct_studies': len({r['source_doi'] for r in direct}),
        'species_specific_direct': len(sp_now),
        'species_specific_direct_list': sorted(sp_now),
        'species_only_pooled_or_cross': len(pooled_only(direct)),
        'species_only_pooled_or_cross_list': sorted(pooled_only(direct)),
        'species_borderline_only': len(specific(border) - sp_now),
        'species_borderline_only_list': sorted(specific(border) - sp_now),
        'species_specific_in_paper_analysis_set': len(sp_paper),
        'species_new_since_paper_analysis_set': len(sp_now - sp_paper),
        'species_new_since_paper_analysis_set_list': sorted(sp_now - sp_paper),
        'classes': sorted({r['class'] for r in direct}),
        'orders_species_specific': sorted({r['order'] for r in direct if int(r['n_species_covered']) == 1}),
        'single_trio_species': sorted({r['species'] for r in direct if r['n_trios_or_offspring'].startswith('1 trio')
                                       and not r['n_trios_or_offspring'].startswith('1 trio and')}),
        'rows_not_in_authors_db_v20261026': sorted(r['est_id'] for r in g if r['in_authors_db_v20261026'] == 'no'),
    }


def compute():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'estimates.csv'), encoding='utf-8')))
    out = {'rows_total': len(rows), 'distinct_dois': len({r['source_doi'] for r in rows}),
           'amphibian': group_counts(rows, 'amphibian'), 'reptile': group_counts(rows, 'reptile'), 'fish': group_counts(rows, 'fish')}
    rep = [r for r in rows if r['taxon_group'] == 'reptile']
    out['reptile']['trios_total'] = sum(int(r['n_trios_or_offspring'].split()[0]) for r in rep)
    out['reptile']['de_novo_mutations_total'] = sum(int(r['n_de_novo_mutations']) for r in rep)
    out['reptile']['species_per_order'] = {o: len({r['species'] for r in rep if r['order'] == o}) for o in sorted({r['order'] for r in rep})}
    fish = [r for r in rows if r['taxon_group'] == 'fish' and r['counts_as_direct_estimate'] == 'yes' and int(r['n_species_covered']) == 1]
    out['fish']['species_specific_per_class'] = {c: len({r['species'] for r in fish if r['class'] == c}) for c in sorted({r['class'] for r in fish})}
    return out


if __name__ == '__main__':
    c = compute()
    json.dump(c, open(os.path.join(ROOT, 'data', 'update_counts.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps(c, indent=1))
