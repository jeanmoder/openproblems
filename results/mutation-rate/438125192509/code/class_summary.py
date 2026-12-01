#!/usr/bin/env python
"""Descriptive comparison of per-generation single-nucleotide mutation rates across vertebrate classes.
Medians and ranges of species values; no model, no test.

Usage:  python code/class_summary.py [--cache DIR]

Reptilia, Actinopterygii, Chondrichthyes: from estimates.csv (values checked against the primary sources here).
Mammalia, Aves: from Wang & Obbard's own file of October 2026 (values NOT re-checked here), filtered as in their
script: single-nucleotide rates per generation, Method MA or PO, Comments without 'exome', 'male' or 'sperm'.
A species value is the median of that species' rows. Writes data/class_summary.csv and data/species_values.csv.
"""
import argparse, csv, os, statistics, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from common import SEED, EXCLUDED_PIDS, read_sheet, is_snm_per_generation, comment_excluded, NAME_ALIAS, sig3
import seed_counts

ORDER = ['Mammalia', 'Aves', 'Reptilia', 'Amphibia', 'Actinopterygii', 'Chondrichthyes']


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def summarise(values_by_species):
    """values_by_species: {species: [rates]} -> dict with n, median, min, max of species medians."""
    sp = {k: statistics.median(v) for k, v in values_by_species.items() if v}
    if not sp:
        return {'n_species': 0, 'n_estimates': 0, 'median': '', 'min': '', 'max': '', 'max_over_min': ''}
    vals = sorted(sp.values())
    return {'n_species': len(sp), 'n_estimates': sum(len(v) for v in values_by_species.values()),
            'median': statistics.median(vals), 'min': vals[0], 'max': vals[-1], 'max_over_min': vals[-1] / vals[0]}


def from_estimates(variant):
    """variant 'main': rows flagged used_in_class_summary; 'all_with_rate': every row that has a rate."""
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'estimates.csv'), encoding='utf-8')))
    out = {}
    for r in rows:
        mu = num(r['mu_per_site_per_generation'])
        if mu is None:
            continue
        if variant == 'main' and r['used_in_class_summary'] != 'yes':
            continue
        out.setdefault(r['class'], {}).setdefault(r['species'], []).append(mu)
    return out


def from_authors_file(which, cache, paper_filter):
    tax = seed_counts.taxonomy()
    rows = read_sheet(seed_counts.fetch(which, cache), SEED[which]['sheet'])
    rows = [r for r in rows if r['Method'] in ('MA', 'PO')]
    if paper_filter:
        rows = [r for r in rows if r['PID'] not in EXCLUDED_PIDS]
    out = {}
    for r in seed_counts.classify(rows, tax):
        mu = num(r['u_mean'])
        if mu is None or not is_snm_per_generation(r) or comment_excluded(r):
            continue
        out.setdefault(r['class'], {}).setdefault(NAME_ALIAS.get(r['Species'], r['Species']), []).append(mu)
    return out


def compute(cache):
    latest = from_authors_file('latest', cache, paper_filter=False)
    paper = from_authors_file('paper', cache, paper_filter=True)
    main = from_estimates('main')
    allr = from_estimates('all_with_rate')
    table, species_rows = [], []

    def add(variant, source, cls, d):
        s = summarise(d)
        table.append({'variant': variant, 'class': cls, 'source_of_values': source, **s})
        for k, v in sorted(d.items()):
            species_rows.append({'variant': variant, 'class': cls, 'species': k, 'n_estimates': len(v),
                                 'species_value': statistics.median(v), 'values': '; '.join(f'{sig3(x):g}' for x in v)})

    for cls in ORDER:
        if cls in ('Mammalia', 'Aves'):
            add('A_update_2026', "authors' file v20261026 (not re-checked here)", cls, latest.get(cls, {}))
        else:
            add('A_update_2026', 'estimates.csv, rows used_in_class_summary = yes', cls, main.get(cls, {}))
    for cls in ('Reptilia', 'Actinopterygii', 'Chondrichthyes'):
        add('B_update_2026_every_row_with_a_rate', 'estimates.csv, all rows with a rate (adds the RAD cross and the autozygosity preprint)', cls, allr.get(cls, {}))
    for cls in ORDER:
        add('C_paper_2023', "authors' paper-time file, analysis subset", cls, paper.get(cls, {}))
    return table, species_rows


def g(x):
    return '' if x == '' else (f'{sig3(x):g}' if isinstance(x, float) else str(x))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=os.path.join(tempfile.gettempdir(), 'mutlit_cache_438125192509'))
    a = ap.parse_args()
    table, species_rows = compute(a.cache)
    d = os.path.join(ROOT, 'data')
    cols = ['variant', 'class', 'source_of_values', 'n_species', 'n_estimates', 'median', 'min', 'max', 'max_over_min']
    with open(os.path.join(d, 'class_summary.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in table:
            w.writerow({k: g(r[k]) for k in cols})
    with open(os.path.join(d, 'species_values.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['variant', 'class', 'species', 'n_estimates', 'species_value', 'values'])
        w.writeheader()
        for r in species_rows:
            r = dict(r)
            r['species_value'] = g(r['species_value'])
            w.writerow(r)
    for r in table:
        print(f"{r['variant']:38s} {r['class']:15s} n_species={r['n_species']:<3} n_est={r['n_estimates']:<4} "
              f"median={g(r['median']):>9} min={g(r['min']):>9} max={g(r['max']):>9} max/min={g(r['max_over_min'])}")


if __name__ == '__main__':
    main()
