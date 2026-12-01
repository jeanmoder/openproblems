#!/usr/bin/env python
"""Fill code/RESULT.template.md with numbers computed from the data files and write RESULT.md and result.json.

Usage:  python code/build_result.py [--cache DIR]

Every number in RESULT.md that is written as {{name}} in the template comes from here: from the two pinned versions of
the authors' dataset (seed_counts.py), from estimates.csv (update_counts.py), from class_summary.py, from
amphibian_context.py and from data/quote_check.csv and data/search_log.jsonl. verify.py recomputes the same numbers
with separate code and compares them with result.json and with the numbers block at the end of RESULT.md.
"""
import argparse, csv, json, os, re, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import seed_counts, update_counts, class_summary, amphibian_context
from common import PID_DOI, e9, sig3

CLASS_LABEL = {'Mammalia': 'Mammals', 'Aves': 'Birds', 'Reptilia': 'Non-avian reptiles', 'Amphibia': 'Amphibians',
               'Actinopterygii': 'Ray-finned fishes', 'Chondrichthyes': 'Cartilaginous fishes'}


def shown(x):
    """A value of estimates.csv in units of 1e-9, with exactly the digits stored in the file."""
    from decimal import Decimal
    if x in ('', None):
        return ''
    return format(Decimal(x).scaleb(9), 'f')


def counts_table(rows):
    out = ['| Class | Single-nucleotide estimates | Species labels | Studies | Estimates from Bergeron et al. 2023 |',
           '|---|---|---|---|---|']
    for r in rows:
        out.append(f"| {CLASS_LABEL[r['class']]} | {r['n_snm_per_generation_estimates']} | {r['n_species_labels']} | {r['n_studies']} | "
                   f"{r['n_snm_estimates_from_Bergeron2023']} |")
    return '\n'.join(out)


def update_table():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'estimates.csv'), encoding='utf-8')))
    out = ['| Id | Species | Order | Rate | 95% interval | Trios or offspring | Mutations | Source | Read from |',
           '|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        rate = shown(r['mu_per_site_per_generation'])
        if not rate:
            rate = 'not verified' if r['value_verified_in_primary'] == 'no' else 'range only'
        if r['counts_as_direct_estimate'] == 'borderline':
            rate += ' (borderline design)'
        ci = ''
        if r['mu_ci_low'] and r['mu_ci_high']:
            ci = f"{shown(r['mu_ci_low'])} to {shown(r['mu_ci_high'])}"
            if r['interval_type'].startswith('range'):
                ci += ' (range of populations)'
        out.append(f"| {r['est_id']} | *{r['species']}* | {r['order']} | {rate} | {ci} | {r['n_trios_or_offspring']} | {r['n_de_novo_mutations']} | "
                   f"{r['source_short']}, doi:{r['source_doi']} | {r['quote_location']} |")
    return '\n'.join(out)


def class_table(table):
    out = ['| Class | Species | Estimates | Median | Lowest | Highest | Values from |', '|---|---|---|---|---|---|---|']
    for r in table:
        if r['variant'] != 'A_update_2026':
            continue
        src = 'the authors\' file of October 2026, not re-checked here' if r['class'] in ('Mammalia', 'Aves') else '`estimates.csv`'
        if r['n_species'] == 0:
            out.append(f"| {CLASS_LABEL[r['class']]} | 0 | 0 | none | none | none | no estimate exists |")
        else:
            out.append(f"| {CLASS_LABEL[r['class']]} | {r['n_species']} | {r['n_estimates']} | {e9(r['median'])} | {e9(r['min'])} | {e9(r['max'])} | {src} |")
    return '\n'.join(out)


def compute(cache):
    n = {}
    # ---------------- seed (paper-time file) and the authors' October 2026 file
    s = seed_counts.compute(cache)
    n['seed_file_rows'] = s['paper_file_rows']
    n['seed_analysis_rows'] = s['paper_analysis_rows']
    n['seed_studies'] = s['paper_analysis_studies']
    n['seed_species'] = s['paper_analysis_species']
    for r in s['paper_counts']:
        k = r['class'].lower()
        n[f'seed_{k}_estimates'] = r['n_snm_per_generation_estimates']
        n[f'seed_{k}_species_labels'] = r['n_species_labels']
        n[f'seed_{k}_studies'] = r['n_studies']
        n[f'seed_{k}_estimates_from_bergeron'] = r['n_snm_estimates_from_Bergeron2023']
    ana = [r for r in s['paper_vertebrate_rows'] if r['in_paper_analysis_set'] == 'yes']
    for cls, key in (('Actinopterygii', 'fish'), ('Aves', 'bird'), ('Reptilia', 'reptile')):
        pids = {r['PID'] for r in ana if r['class'] == cls}
        n[f'seed_{key}_studies_with_bergeron'] = len(pids)
        n[f'seed_{key}_studies_without_bergeron'] = len(pids - {'2023001'})
    n['seed_amphibia_species_anywhere_in_file'] = len(s['paper_amphibia_anywhere'])
    n['seed_fish_studies_in_file_not_analysed'] = len({r['PID'] for r in s['paper_excluded_vertebrate_rows'] if r['class'] in ('Actinopterygii', 'Chondrichthyes')})
    n['authors2026_file_rows'] = s['latest_file_rows']
    n['authors2026_studies'] = s['latest_studies']
    n['authors2026_species_labels'] = s['latest_species']
    for r in s['latest_counts']:
        k = r['class'].lower()
        n[f'authors2026_{k}_estimates'] = r['n_snm_per_generation_estimates']
        n[f'authors2026_{k}_species_labels'] = r['n_species_labels']
        n[f'authors2026_{k}_studies'] = r['n_studies']
    n['authors2026_amphibia_species_anywhere_in_file'] = len(s['latest_amphibia_anywhere'])
    # ---------------- update (estimates.csv)
    u = update_counts.compute()
    n['update_rows'] = u['rows_total']
    n['update_distinct_dois'] = u['distinct_dois']
    n['amphibian_rows'] = u['amphibian']['rows']
    n['reptile_rows'] = u['reptile']['rows']
    n['reptile_species'] = u['reptile']['species_specific_direct']
    n['reptile_studies'] = u['reptile']['direct_studies']
    n['reptile_trios'] = u['reptile']['trios_total']
    n['reptile_mutations'] = u['reptile']['de_novo_mutations_total']
    n['reptile_species_new_since_paper'] = u['reptile']['species_new_since_paper_analysis_set']
    n['reptile_single_trio_species'] = len(u['reptile']['single_trio_species'])
    n['reptile_squamata_species'] = u['reptile']['species_per_order'].get('Squamata', 0)
    n['reptile_testudines_species'] = u['reptile']['species_per_order'].get('Testudines', 0)
    f = u['fish']
    n['fish_rows'] = f['rows']
    n['fish_direct_rows'] = f['direct_rows']
    n['fish_borderline_rows'] = f['borderline_rows']
    n['fish_direct_rows_with_verified_rate'] = f['direct_rows_with_verified_rate']
    n['fish_direct_studies'] = f['direct_studies']
    n['fish_species_specific'] = f['species_specific_direct']
    n['fish_species_specific_actinopterygii'] = f['species_specific_per_class'].get('Actinopterygii', 0)
    n['fish_species_specific_chondrichthyes'] = f['species_specific_per_class'].get('Chondrichthyes', 0)
    n['fish_species_pooled_or_cross_only'] = f['species_only_pooled_or_cross']
    n['fish_species_borderline_only'] = f['species_borderline_only']
    n['fish_species_specific_in_paper_set'] = f['species_specific_in_paper_analysis_set']
    n['fish_species_new_since_paper'] = f['species_new_since_paper_analysis_set']
    n['fish_single_trio_species'] = len(f['single_trio_species'])
    n['fish_rows_absent_from_authors2026'] = len(f['rows_not_in_authors_db_v20261026'])
    # ---------------- class summary
    table, _ = class_summary.compute(cache)
    for r in table:
        if r['variant'] == 'A_update_2026' and r['n_species']:
            k = r['class'].lower()
            n[f'class_{k}_n_species'] = r['n_species']
            n[f'class_{k}_median_e9'] = float(e9(r['median']))
            n[f'class_{k}_min_e9'] = float(e9(r['min']))
            n[f'class_{k}_max_e9'] = float(e9(r['max']))
        if r['variant'] == 'C_paper_2023' and r['class'] == 'Actinopterygii':
            n['class_actinopterygii_paper2023_max_e9'] = float(e9(r['max']))
            n['class_actinopterygii_paper2023_median_e9'] = float(e9(r['median']))
    est = list(csv.DictReader(open(os.path.join(ROOT, 'estimates.csv'), encoding='utf-8')))
    wgs_fish = [float(r['mu_per_site_per_generation']) for r in est if r['taxon_group'] == 'fish' and r['design_class'] == 'trio_pedigree_WGS' and r['mu_per_site_per_generation']]
    rad = [float(r['mu_per_site_per_generation']) for r in est if r['design_class'] == 'pedigree_RAD'][0]
    n['rad_estimate_over_highest_wgs_fish_estimate'] = round(rad / max(wgs_fish), 1)
    berg = [r for r in est if r['source_doi'] == '10.1038/s41586-023-05752-y']
    for g in ('fish', 'reptile'):
        v = [float(r['mu_per_site_per_generation']) for r in berg if r['taxon_group'] == g]
        n[f'bergeron_{g}_mean_of_species_means_e9'] = float(e9(sum(v) / len(v)))
    n['shark_mutations'] = [int(r['n_de_novo_mutations']) for r in est if r['class'] == 'Chondrichthyes'][0]
    n['fish_estimates_with_at_most_3_mutations'] = sum(1 for r in est if r['taxon_group'] == 'fish' and r['n_de_novo_mutations'].isdigit() and int(r['n_de_novo_mutations']) <= 3)
    for r in table:
        if r['variant'] == 'B_update_2026_every_row_with_a_rate' and r['class'] == 'Actinopterygii':
            n['class_actinopterygii_variantB_median_e9'] = float(e9(r['median']))
            n['class_actinopterygii_variantB_n_species'] = r['n_species']
    # agreement with the authors' October 2026 file, same study and species
    auth = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'authors_db_2026_fish_reptile_rows.csv'), encoding='utf-8')))
    diffs = []
    for r in est:
        if not r['mu_per_site_per_generation']:
            continue
        label = 'Amphilophus' if int(r['n_species_covered']) > 1 else r['species']
        theirs = [float(a['u_mean']) for a in auth if PID_DOI.get(a['PID']) == r['source_doi'] and a['Species'] == label and a['u_mean']]
        if theirs:
            t = sum(theirs) / len(theirs)
            diffs.append(abs(float(r['mu_per_site_per_generation']) - t) / t)
    n['rows_compared_with_authors2026'] = len(diffs)
    n['max_difference_from_authors2026_percent'] = round(100 * max(diffs), 2)
    # ---------------- context and bookkeeping
    npap, nval, lo, hi, ratio = amphibian_context.spread()
    n['amphibian_papers_opened'] = npap
    n['amphibian_papers_with_per_generation_value'] = nval
    n['amphibian_assumed_rate_min_e9'] = float(e9(lo))
    n['amphibian_assumed_rate_max_e9'] = float(e9(hi))
    n['amphibian_assumed_rate_max_over_min'] = round(ratio, 1)
    qc = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'quote_check.csv'), encoding='utf-8')))
    n['quotation_pieces_checked'] = len(qc)
    n['quotation_pieces_missing'] = sum(1 for r in qc if r['found'] != 'yes')
    n['quotation_pieces_in_estimates'] = sum(1 for r in qc if re.fullmatch(r'[RFA]\d\d', r['est_id']))
    log = [json.loads(l) for l in open(os.path.join(ROOT, 'data', 'search_log.jsonl'), encoding='utf-8')]
    n['search_queries_logged'] = len(log)
    cw = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'citing_works_openalex.tsv'), encoding='utf-8'), delimiter='\t'))
    n['citing_works_seed'] = sum(1 for r in cw if r['cites'] in ('seed paper', 'both'))
    n['citing_works_bergeron'] = sum(1 for r in cw if r['cites'] in ('Bergeron 2023', 'both'))
    n['citing_works_union'] = len(cw)
    w1 = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'wang2026_TableS1_type_counts.csv'), encoding='utf-8')))
    n['wang2026_tableS1_rows'] = sum(int(r['n_rows']) for r in w1)
    n['wang2026_tableS1_reptile_rows'] = sum(int(r['n_rows']) for r in w1 if r['Type'].lower().startswith('reptil'))
    n['wang2026_tableS1_fish_rows'] = sum(int(r['n_rows']) for r in w1 if r['Type'].lower() == 'fish')
    n['wang2026_tableS1_amphibian_rows'] = sum(int(r['n_rows']) for r in w1 if r['Type'].lower().startswith('amphib'))
    extra = {'seed_table': counts_table(s['paper_counts']), 'authors2026_table': counts_table(s['latest_counts']),
             'update_table': update_table(), 'class_table': class_table(table),
             'fish_new_list': ', '.join(f'*{x}*' for x in f['species_new_since_paper_analysis_set_list']),
             'fish_pooled_list': ', '.join(f'*{x}*' for x in f['species_only_pooled_or_cross_list']),
             'reptile_single_trio_list': ', '.join(f'*{x}*' for x in u['reptile']['single_trio_species']),
             'fish_single_trio_list': ', '.join(f'*{x}*' for x in f['single_trio_species']),
             'fish_orders_list': ', '.join(o for o in f['orders_species_specific'] if o != 'incertae sedis')}
    tel = [r for r in est if r['class'] == 'Actinopterygii' and r['counts_as_direct_estimate'] == 'yes' and int(r['n_species_covered']) == 1]
    n['teleost_named_orders'] = len({r['order'] for r in tel if r['order'] != 'incertae sedis'})
    n['teleost_species_without_ncbi_order'] = len({r['species'] for r in tel if r['order'] == 'incertae sedis'})
    return n, extra


HEADLINE = ('As of 27 November 2026 no trio, pedigree or mutation-accumulation estimate of the per-site germline mutation rate exists for any amphibian; '
            'non-avian reptiles still have the same {reptile_species} species from one study as in the 2023 paper; '
            'fishes went from {fish_species_specific_in_paper_set} to {fish_species_specific} species with their own whole-genome pedigree estimate.')

SOURCES = [
    'doi:10.1093/evlett/qrad027 (seed paper; full text PMC10355183)',
    'https://github.com/Yiguan/mutation_literature (authors\' dataset; commits 68e8031900292d441bdaacf9db6d81f08d544e6d and d8c28f142336158ebe2db0b4f336967b686682cc)',
    'doi:10.1038/s41586-023-05752-y (Bergeron et al. 2023; Supplementary Tables 2, 8, 9 via Europe PMC PMC9995274)',
    'doi:10.1534/g3.112.003897', 'doi:10.7554/eLife.23907', 'doi:10.1038/s41559-018-0717-x', 'doi:10.1126/sciadv.abm4950',
    'doi:10.1093/molbev/msad192', 'doi:10.1101/gr.277936.123', 'doi:10.1111/1755-0998.13841 (abstract only; rate not verified)',
    'doi:10.1038/s41467-023-42238-x', 'doi:10.1038/s41437-025-00767-9', 'doi:10.1038/s41437-026-00852-7',
    'doi:10.64898/2026.07.31.741990 (preprint; abstract only)', 'doi:10.64898/2026.01.11.698928 (preprint; abstract only; borderline design)',
    'doi:10.1093/molbev/msaf069 (Lewin & Eyre-Walker 2025, compilation extended to April 2024)',
    'doi:10.1002/ece3.72805 (2026 paper stating the rate is unknown in amphibians)',
]

LIMITS = [
    'No new data: the gap can only be closed by sequencing amphibian families.',
    'A search that finds nothing is not proof of absence. Web of Science (the seed paper\'s engine), Google Scholar, theses and non-English databases were not searched; very recent preprints may not be indexed.',
    'The published rate of Burda & Konczal 2023 (guppy) could not be opened (HTTP 403) and is left empty.',
    'Two 2026 preprints were read from their abstracts only (bioRxiv full text answered HTTP 429).',
    'Species values for Bergeron et al. 2023 are means of per-trio rates computed here; three of the six reptile species rest on a single trio.',
    'Mammal and bird values in the class table come from the authors\' file and were not re-checked.',
    'No phylogenetic re-fit: R and MCMCglmm are not available on this machine and installs were not allowed; a re-fit could not yield an amphibian estimate in any case.',
    'The class comparison is descriptive; studies differ in callable genome, filters and parental ages.',
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=os.path.join(tempfile.gettempdir(), 'mutlit_cache_438125192509'))
    a = ap.parse_args()
    n, extra = compute(a.cache)
    tpl = open(os.path.join(HERE, 'RESULT.template.md'), encoding='utf-8').read()
    block = ['| Name | Value |', '|---|---|'] + [f'| {k} | {n[k]} |' for k in sorted(n)]
    fill = {**{k: str(v) for k, v in n.items()}, **extra, 'numbers_block': '\n'.join(block)}

    def sub(m):
        key = m.group(1)
        if key not in fill:
            raise SystemExit('template placeholder without a value: ' + key)
        return fill[key]

    text = re.sub(r'\{\{([a-zA-Z0-9_]+)\}\}', sub, tpl)
    open(os.path.join(ROOT, 'RESULT.md'), 'w', encoding='utf-8').write(text)
    result = {'pid': 438125192509, 'status': 'evidence added', 'headline': HEADLINE.format(**n), 'numbers': n, 'sources': SOURCES, 'limits': LIMITS}
    json.dump(result, open(os.path.join(ROOT, 'result.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    used = set(re.findall(r'\{\{([a-zA-Z0-9_]+)\}\}', tpl))
    print('numbers:', len(n), '| placeholders used in template:', len(used), '| numbers not used in prose:', sorted(set(n) - used))


if __name__ == '__main__':
    main()
