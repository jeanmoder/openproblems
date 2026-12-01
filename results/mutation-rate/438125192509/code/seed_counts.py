#!/usr/bin/env python
"""Quantify the seed: counts of experimental estimates and species per vertebrate class in Wang & Obbard's
own dataset, (a) as analysed in the paper and (b) in the authors' running update of October 2026.

Usage (from the case folder):
    python code/seed_counts.py [--cache DIR]

Downloads the two pinned xlsx files from the authors' public GitHub repository (about 300 kB in total) into
DIR (default: a folder in the system temp directory), checks their SHA-256, and writes
    data/seed_vertebrate_rows.csv
    data/seed_counts_by_class.csv
    data/authors_db_2026_counts_by_class.csv
    data/authors_db_2026_fish_reptile_rows.csv
Class and order come from data/ncbi_taxonomy.json (NCBI Taxonomy, cached by code/ncbi_taxonomy.py).
"""
import argparse, csv, json, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from common import (SEED, RAW, UA, VERT_GROUPS, NAME_ALIAS, EXCLUDED_PIDS, sha256, conventional_class, read_sheet,
                    analysis_subset, is_snm_per_generation)

CLASS_ORDER = ['Mammalia', 'Aves', 'Reptilia', 'Amphibia', 'Actinopterygii', 'Chondrichthyes']


def fetch(which, cache):
    import requests
    meta = SEED[which]
    os.makedirs(cache, exist_ok=True)
    path = os.path.join(cache, f"{which}_{meta['commit'][:10]}_{meta['file']}")
    if not (os.path.exists(path) and sha256(path) == meta['sha256']):
        r = requests.get(RAW.format(**meta), headers=UA, timeout=120)
        r.raise_for_status()
        with open(path, 'wb') as f:
            f.write(r.content)
    got = sha256(path)
    if got != meta['sha256']:
        raise SystemExit(f'SHA-256 mismatch for {which}: {got}')
    return path


def taxonomy():
    return json.load(open(os.path.join(ROOT, 'data', 'ncbi_taxonomy.json'), encoding='utf-8'))


def classify(rows, tax):
    """Attach class/order to every row of the vertebrate groups; fail loudly if a species is unresolved."""
    out = []
    for r in rows:
        if r['Group'] not in VERT_GROUPS:
            continue
        name = NAME_ALIAS.get(r['Species'], r['Species'])
        t = tax.get(name) or {}
        cls = conventional_class(t.get('class'), t.get('order'))
        if not cls:
            raise SystemExit(f"no NCBI class for {r['Species']!r}")
        r = dict(r)
        r['class'] = cls
        r['order_ncbi'] = t.get('order') or ''
        out.append(r)
    return out


def count_by_class(rows):
    table = []
    for cls in CLASS_ORDER:
        sub = [r for r in rows if r['class'] == cls]
        snm = [r for r in sub if is_snm_per_generation(r)]
        table.append({
            'class': cls,
            'n_rows_all_mutation_types': len(sub),
            'n_snm_per_generation_estimates': len(snm),
            'n_studies': len({r['PID'] for r in sub}),
            'n_species_labels': len({r['Species'] for r in sub}),
            'n_snm_estimates_from_Bergeron2023': sum(1 for r in snm if r['PID'] == '2023001'),
            'n_species_only_in_Bergeron2023': len({r['Species'] for r in sub} - {r['Species'] for r in sub if r['PID'] != '2023001'}),
        })
    return table


def non_vertebrate_amphibian_check(rows, tax):
    """Species of any group whose NCBI lineage contains Amphibia (expected: none). Every label must be resolved."""
    hits = []
    for r in rows:
        t = tax.get(NAME_ALIAS.get(r['Species'], r['Species'])) or {}
        if not t.get('taxid'):
            raise SystemExit(f"not resolved in NCBI Taxonomy: {r['Species']!r}")
        if t.get('class') == 'Amphibia' or 'Amphibia' in (t.get('lineage') or ''):
            hits.append(r['Species'])
    return sorted(set(hits))


def write_csv(path, rows, cols):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow(r)


def compute(cache):
    tax = taxonomy()
    res = {}
    # ---- (a) paper-time file
    p_all = read_sheet(fetch('paper', cache), SEED['paper']['sheet'])
    p_ana = analysis_subset(p_all)
    res['paper_file_rows'] = len(p_all)
    res['paper_analysis_rows'] = len(p_ana)
    res['paper_analysis_studies'] = len({r['PID'] for r in p_ana})
    res['paper_analysis_species'] = len({r['Species'] for r in p_ana})
    v_all = classify(p_all, tax)
    for r in v_all:
        r['in_paper_analysis_set'] = 'yes' if (r['Method'] in ('MA', 'PO') and r['PID'] not in EXCLUDED_PIDS) else 'no'
    v_ana = [r for r in v_all if r['in_paper_analysis_set'] == 'yes']
    res['paper_counts'] = count_by_class(v_ana)
    res['paper_amphibia_anywhere'] = non_vertebrate_amphibian_check(p_all, tax)
    res['paper_vertebrate_rows'] = v_all
    # rows present in the file but excluded from the paper's analysis (late preprints, SFS-based row)
    res['paper_excluded_vertebrate_rows'] = [r for r in v_all if r['in_paper_analysis_set'] == 'no']
    # ---- (b) authors' update of October 2026 (same filter on Method; nothing else removed)
    l_all = read_sheet(fetch('latest', cache), SEED['latest']['sheet'])
    l_use = [r for r in l_all if r['Method'] in ('MA', 'PO')]
    res['latest_file_rows'] = len(l_all)
    res['latest_studies'] = len({r['PID'] for r in l_all})
    res['latest_species'] = len({r['Species'] for r in l_all})
    lv = classify(l_use, tax)
    res['latest_counts'] = count_by_class(lv)
    res['latest_amphibia_anywhere'] = non_vertebrate_amphibian_check(l_all, tax)
    res['latest_fish_reptile_rows'] = [r for r in lv if r['class'] in ('Reptilia', 'Actinopterygii', 'Chondrichthyes', 'Amphibia')]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=os.path.join(tempfile.gettempdir(), 'mutlit_cache_438125192509'))
    a = ap.parse_args()
    res = compute(a.cache)
    d = os.path.join(ROOT, 'data')
    cols = ['PID', 'Date', 'Group', 'class', 'order_ncbi', 'Name', 'Species', 'TYPE', 'Unit', 'u_mean', 'u_lower', 'u_upper',
            'Events', 'Callable', 'Method', 'SampleSize', 'Comments', 'in_paper_analysis_set', 'CITATION']
    write_csv(os.path.join(d, 'seed_vertebrate_rows.csv'), res['paper_vertebrate_rows'], cols)
    ccols = ['class', 'n_rows_all_mutation_types', 'n_snm_per_generation_estimates', 'n_studies', 'n_species_labels',
             'n_snm_estimates_from_Bergeron2023', 'n_species_only_in_Bergeron2023']
    write_csv(os.path.join(d, 'seed_counts_by_class.csv'), res['paper_counts'], ccols)
    write_csv(os.path.join(d, 'authors_db_2026_counts_by_class.csv'), res['latest_counts'], ccols)
    write_csv(os.path.join(d, 'authors_db_2026_fish_reptile_rows.csv'), res['latest_fish_reptile_rows'],
              [c for c in cols if c != 'in_paper_analysis_set'])
    print('paper-time file: rows', res['paper_file_rows'], '| analysis subset: rows', res['paper_analysis_rows'],
          'studies', res['paper_analysis_studies'], 'species', res['paper_analysis_species'])
    print('species resolving to class Amphibia in the paper-time file:', res['paper_amphibia_anywhere'])
    for t in res['paper_counts']:
        print('  paper ', t)
    print('October-2026 file: rows', res['latest_file_rows'], 'studies', res['latest_studies'], 'species', res['latest_species'])
    print('species resolving to class Amphibia in the October-2026 file:', res['latest_amphibia_anywhere'])
    for t in res['latest_counts']:
        print('  latest', t)
    print('vertebrate rows in the paper-time file that the paper did not analyse:')
    for r in res['paper_excluded_vertebrate_rows']:
        print('  ', r['PID'], r['Species'], r['TYPE'], r['Method'], r['u_mean'])


if __name__ == '__main__':
    main()
