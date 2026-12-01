#!/usr/bin/env python
"""verify.py, case 438125192509: re-derive the headline claims with code that does not import the build scripts.

    python verify.py              # needs network: Crossref (or DataCite) for the DOIs, GitHub for the two pinned files
    python verify.py --quotes     # also re-opens every source and re-finds every quotation (code/check_quotes.py; 2 to 5 minutes)
    python verify.py --cache DIR  # where downloads are kept (default: a folder in the system temp directory)

What is checked
  1. estimates.csv is well formed; each number in a row is contained in that row's quotations; the rows taken from
     Bergeron et al. 2023 equal the values recomputed from the extracted supplementary tables.
  2. Every DOI in estimates.csv resolves through the Crossref API (DataCite as fallback), and the record's first author
     and year agree with the row.
  3. The two pinned versions of the authors' dataset are downloaded again, their SHA-256 is checked, and the counts per
     vertebrate class are recomputed with pandas.
  4. The update counts and the class table are recomputed from estimates.csv with pandas.
  5. Every number in result.json, in the numbers block of RESULT.md, and in the three tables and the headline of
     RESULT.md equals the recomputed value.
  6. Housekeeping: section order of RESULT.md, length of the draft note, folder size.
Exit status 0 only if every check passes.
"""
import argparse, hashlib, json, os, re, sys, tempfile, time, unicodedata, warnings
from decimal import Decimal, ROUND_HALF_UP

warnings.filterwarnings('ignore')
import pandas as pd
import requests

ROOT = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'research-script/1.0'}
FAIL = []
NOTES = []

PINNED = {
    'paper': ('68e8031900292d441bdaacf9db6d81f08d544e6d', 'mutation_rate_literature_updating3.xlsx', 'raw',
              '03b6b7ef8074765971c2d438d4bce238bd8bba03967ed6857f7bbcbe37bc12ca'),
    'latest': ('d8c28f142336158ebe2db0b4f336967b686682cc', 'eukaryotic_mutDB_v20261026.xlsx', 'mutate_rate',
               'f594f21ad1809627daf68b12673eb38f8564918bf718576624908bb29ade22fc'),
}
LATE_PIDS = {'2023002', '2023003', '2023004'}          # removed by the authors' script before analysis
BERGERON_PID, BERGERON_DOI = '2023001', '10.1038/s41586-023-05752-y'
PID_OF_DOI = {'10.1534/g3.112.003897': '2013004', '10.7554/eLife.23907': '2017004', '10.1038/s41559-018-0717-x': '2018009',
              '10.1126/sciadv.abm4950': '2022010', BERGERON_DOI: BERGERON_PID, '10.1093/molbev/msad192': '2023003',
              '10.1101/gr.277936.123': '2023004', '10.1111/1755-0998.13841': '2023006', '10.1038/s41467-023-42238-x': '2023008',
              '10.1038/s41437-025-00767-9': '2025002', '10.1038/s41437-026-00852-7': '2026002', '10.64898/2026.07.31.741990': '2026006'}
CLASSES = ['Mammalia', 'Aves', 'Reptilia', 'Amphibia', 'Actinopterygii', 'Chondrichthyes']
LABEL = {'Mammals': 'Mammalia', 'Birds': 'Aves', 'Non-avian reptiles': 'Reptilia', 'Amphibians': 'Amphibia',
         'Ray-finned fishes': 'Actinopterygii', 'Cartilaginous fishes': 'Chondrichthyes'}


def check(ok, msg):
    if not ok:
        FAIL.append(msg)
    return ok


def rnd3(x):
    """Three significant digits, ties upward, after rounding away binary noise (own copy of the report's rule)."""
    d = Decimal(f'{float(x):.6e}')
    if d == 0:
        return 0.0
    return float(d.quantize(Decimal(1).scaleb(d.adjusted() - 2), rounding=ROUND_HALF_UP))


def e9(x):
    return rnd3(float(x) * 1e9)


def plain(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c)).lower()


def digits_of(x):
    """Significant digits of a number written as text, without trailing zeros: '1.41e-9' -> '141'."""
    t = ''.join(str(d) for d in Decimal(str(x)).as_tuple().digits).rstrip('0')
    return t or '0'


# ----------------------------------------------------------------------------------------------- 1. estimates.csv
def load_estimates():
    e = pd.read_csv(os.path.join(ROOT, 'estimates.csv'), dtype=str, keep_default_na=False)
    need = ['est_id', 'taxon_group', 'class', 'order', 'species', 'method', 'mu_per_site_per_generation', 'mu_ci_low', 'mu_ci_high',
            'n_trios_or_offspring', 'generation_time_years', 'mu_per_site_per_year', 'source_doi', 'year', 'quote', 'quote_location']
    check(all(c in e.columns for c in need), 'estimates.csv lacks a required column')
    check(e['est_id'].is_unique, 'est_id not unique')
    check(set(e['taxon_group']) <= {'amphibian', 'reptile', 'fish'}, 'unexpected taxon_group')
    check(set(e['counts_as_direct_estimate']) <= {'yes', 'borderline'}, 'unexpected counts_as_direct_estimate')
    check((e['quote'].str.len() > 20).all(), 'a row has no quotation')
    check(set(e['quote_location']) <= {'abstract', 'full text', 'supplementary table'}, 'unexpected quote_location')
    check(e['source_doi'].str.match(r'^10\.\d{4,9}/\S+$').all(), 'malformed DOI')
    for _, r in e.iterrows():
        mu, lo, hi = r['mu_per_site_per_generation'], r['mu_ci_low'], r['mu_ci_high']
        if mu and lo and hi:
            check(float(lo) <= float(mu) <= float(hi), f"{r['est_id']}: rate outside its interval")
        if r['source_doi'] == BERGERON_DOI:
            continue                                     # checked against the extracted tables below
        text = re.sub(r'[^0-9]', '', r['quote'] + ' ' + r['quote_design'])
        for col in ('mu_per_site_per_generation', 'mu_ci_low', 'mu_ci_high', 'mu_per_site_per_year'):
            if r[col]:
                check(digits_of(r[col]) in text, f"{r['est_id']}: {col} = {r[col]} is not in the row's quotations")
        if not mu:
            check(r['value_verified_in_primary'] != 'yes', f"{r['est_id']}: empty rate but marked verified")
    return e


def check_bergeron_rows(e):
    st2 = pd.read_csv(os.path.join(ROOT, 'data', 'bergeron2023_ST2_fish_reptile_trios.csv'))
    st9 = pd.read_csv(os.path.join(ROOT, 'data', 'bergeron2023_ST9_fish_reptile_species.csv'))
    st8 = pd.read_csv(os.path.join(ROOT, 'data', 'bergeron2023_ST8_fish_rows.csv'))
    b = e[e['source_doi'] == BERGERON_DOI]
    check(len(b) == len(st9) == 14, 'expected 14 fish and reptile species of Bergeron et al. 2023')
    check(sorted(b['est_id']) == [f'F{i:02d}' for i in range(5, 13)] + [f'R{i:02d}' for i in range(1, 7)],
          'the Bergeron rows are not R01-R06 and F05-F12 as RESULT.md says')
    col = 'Mutation rate per site per generation (m_generation)'
    for _, r in b.iterrows():
        key = r['species'].replace(' ', '_')
        t = st2[st2['Species name'] == key]
        s = st9[st9['Species name'] == key].iloc[0]
        mean = t[col].mean()
        check(abs(float(r['mu_per_site_per_generation']) - mean) <= 6e-4 * mean, f"{r['est_id']}: rate is not the mean of the trio rates")
        check(r['n_trios_or_offspring'].split()[0] == str(len(t)), f"{r['est_id']}: number of trios")
        check(int(r['n_de_novo_mutations']) == int(t['Number of de novo candidates'].sum()), f"{r['est_id']}: number of mutations")
        check(abs(float(r['generation_time_years']) - float(s['Generation time (years)'])) < 1e-9, f"{r['est_id']}: generation time")
        check(abs(float(r['mu_per_site_per_year']) - float(s['Average yearly mutation rate (m_yearly)'])) <= 6e-3 * float(s['Average yearly mutation rate (m_yearly)']),
              f"{r['est_id']}: yearly rate")
        check(s['Taxonomic group'] == ('Fish' if r['taxon_group'] == 'fish' else 'Reptile'), f"{r['est_id']}: group")
        m8 = st8[st8['Species name'] == r['species']]
        if len(m8):
            v8 = float(m8.iloc[0]['Estimated mutation rate per generation m_generation'])
            check(abs(float(r['mu_per_site_per_generation']) - v8) <= 2e-3 * v8, f"{r['est_id']}: differs from Supplementary Table 8")
            check(abs(float(r['mu_ci_low']) - float(m8.iloc[0]['Lower CI'])) <= 6e-3 * float(m8.iloc[0]['Lower CI']), f"{r['est_id']}: lower CI")
    out = {}
    for g in ('fish', 'reptile'):
        out[f'bergeron_{g}_mean_of_species_means_e9'] = e9(b[b['taxon_group'] == g]['mu_per_site_per_generation'].astype(float).mean())
    check(out['bergeron_fish_mean_of_species_means_e9'] == 5.97, 'fish species means do not average to the 5.97e-9 printed in the Nature paper')
    check(out['bergeron_reptile_mean_of_species_means_e9'] == 11.7, 'reptile species means do not average to the 1.17e-8 printed in the Nature paper')
    return out


# ----------------------------------------------------------------------------------------------- 2. DOIs
def resolve(doi):
    for attempt in range(3):
        try:
            r = requests.get('https://api.crossref.org/works/' + doi, headers=UA, timeout=40)
            if r.status_code == 200:
                m = r.json()['message']
                fam = [a.get('family', '') for a in m.get('author', [])]
                year = (m.get('issued', {}).get('date-parts') or [[None]])[0][0]
                return 'Crossref', fam, year, re.sub(r'<[^>]+>', '', (m.get('title') or [''])[0])
            if r.status_code == 404:
                break
        except Exception:
            pass
        time.sleep(2 + 2 * attempt)
    for attempt in range(3):
        try:
            r = requests.get('https://api.datacite.org/dois/' + doi, headers=UA, timeout=40)
            if r.status_code == 200:
                a = r.json()['data']['attributes']
                fam = [c.get('familyName') or c.get('name', '') for c in a.get('creators', [])]
                return 'DataCite', fam, a.get('publicationYear'), (a.get('titles') or [{}])[0].get('title', '')
            if r.status_code == 404:
                break
        except Exception:
            pass
        time.sleep(2 + 2 * attempt)
    return None, [], None, ''


def check_dois(e):
    n_ok = 0
    for doi, g in e.groupby('source_doi'):
        reg, fam, year, title = resolve(doi)
        if not check(reg is not None, f'DOI does not resolve through Crossref or DataCite: {doi}'):
            continue
        n_ok += 1
        first = plain(re.split(r'[ ,&]', g.iloc[0]['source_short'])[0])
        check(any(first in plain(f) for f in fam[:1]) or any(first == plain(f) for f in fam), f'{doi}: first author {first!r} not in the {reg} record {fam[:3]}')
        check(year is not None and abs(int(year) - int(g.iloc[0]['year'])) <= 1, f'{doi}: year {g.iloc[0]["year"]} against {reg} year {year}')
        NOTES.append(f'  {reg:8s} {doi:32s} {year}  {title[:70]}')
        time.sleep(0.2)
    return n_ok


# ----------------------------------------------------------------------------------------------- 3. the authors' files
def fetch(which, cache):
    commit, name, sheet, sha = PINNED[which]
    os.makedirs(cache, exist_ok=True)
    path = os.path.join(cache, f'verify_{which}_{commit[:10]}.xlsx')
    def digest():
        return hashlib.sha256(open(path, 'rb').read()).hexdigest()
    if not (os.path.exists(path) and digest() == sha):
        r = requests.get(f'https://raw.githubusercontent.com/Yiguan/mutation_literature/{commit}/{name}', headers=UA, timeout=120)
        r.raise_for_status()
        open(path, 'wb').write(r.content)
    check(digest() == sha, f'SHA-256 of the {which} file differs from the pinned value')
    d = pd.read_excel(path, sheet_name=sheet, dtype=str, engine='openpyxl').fillna('')
    d.columns = [c.strip() for c in d.columns]
    for c in d.columns:
        d[c] = d[c].astype(str).str.strip()
    return d[(d != '').any(axis=1)].reset_index(drop=True)


def add_class(d):
    tax = json.load(open(os.path.join(ROOT, 'data', 'ncbi_taxonomy.json'), encoding='utf-8'))
    def rec(name):
        return tax.get({'Tupaia chinensis belangeri': 'Tupaia belangeri'}.get(name, name)) or {}

    def cls(name):
        t = rec(name)
        if not t.get('taxid'):
            return 'unresolved'
        c, o = t.get('class'), t.get('order')
        if c in ('Mammalia', 'Aves', 'Amphibia', 'Chondrichthyes'):
            return c
        if c == 'Lepidosauria' or o in ('Testudines', 'Crocodylia'):
            return 'Reptilia'
        if c == 'Actinopteri':
            return 'Actinopterygii'
        return c or 'no class rank'
    d = d.copy()
    d['cls'] = d['Species'].map(cls)
    # second test for amphibians that does not depend on the class rank: the whole NCBI lineage
    d['amphibian_lineage'] = d['Species'].map(lambda x: 'Amphibia' in (rec(x).get('lineage') or ''))
    return d


def file_counts(d, prefix, with_from_bergeron):
    out = {}
    for c in CLASSES:
        sub = d[d['cls'] == c]
        snm = sub[(sub['TYPE'] == 'snp') & (sub['Unit'] == 'bp/generation')]
        k = c.lower()
        out[f'{prefix}_{k}_estimates'] = len(snm)
        out[f'{prefix}_{k}_species_labels'] = sub['Species'].nunique()
        out[f'{prefix}_{k}_studies'] = sub['PID'].nunique()
        if with_from_bergeron:
            out[f'{prefix}_{k}_estimates_from_bergeron'] = int((snm['PID'] == BERGERON_PID).sum())
    return out


def seed_numbers(cache):
    n = {}
    p = add_class(fetch('paper', cache))
    n['seed_file_rows'] = len(p)
    ana = p[p['Method'].isin(['MA', 'PO']) & ~p['PID'].isin(LATE_PIDS)]
    n['seed_analysis_rows'] = len(ana)
    n['seed_studies'] = ana['PID'].nunique()
    n['seed_species'] = ana['Species'].nunique()
    check(n['seed_studies'] == 140 and n['seed_species'] == 134, 'the pinned file does not reproduce the 140 studies and 134 species of the paper')
    n.update(file_counts(ana, 'seed', True))
    for c, key in (('Actinopterygii', 'fish'), ('Aves', 'bird'), ('Reptilia', 'reptile')):
        pids = set(ana[ana['cls'] == c]['PID'])
        n[f'seed_{key}_studies_with_bergeron'] = len(pids)
        n[f'seed_{key}_studies_without_bergeron'] = len(pids - {BERGERON_PID})
    n['seed_amphibia_species_anywhere_in_file'] = p[(p['cls'] == 'Amphibia') | p['amphibian_lineage']]['Species'].nunique()
    left_out = p[~p.index.isin(ana.index) & p['cls'].isin(['Actinopterygii', 'Chondrichthyes'])]
    n['seed_fish_studies_in_file_not_analysed'] = left_out['PID'].nunique()
    check(not (p['cls'] == 'unresolved').any(), 'a species label of the paper-time file is not resolved in NCBI Taxonomy')
    l = add_class(fetch('latest', cache))
    n['authors2026_file_rows'] = len(l)
    n['authors2026_studies'] = l['PID'].nunique()
    n['authors2026_species_labels'] = l['Species'].nunique()
    n.update(file_counts(l[l['Method'].isin(['MA', 'PO'])], 'authors2026', False))
    n['authors2026_amphibia_species_anywhere_in_file'] = l[(l['cls'] == 'Amphibia') | l['amphibian_lineage']]['Species'].nunique()
    check(not (l['cls'] == 'unresolved').any(), 'a species label of the October 2026 file is not resolved in NCBI Taxonomy')
    return n, ana, l


def species_medians(d):
    """Species medians of single-nucleotide per-generation rates in one of the authors' files, as their script filters them."""
    s = d[d['Method'].isin(['MA', 'PO']) & (d['TYPE'] == 'snp') & (d['Unit'] == 'bp/generation')]
    s = s[~s['Comments'].str.contains('exome|male|sperm')]
    s = s[s['u_mean'] != ''].copy()
    s['mu'] = s['u_mean'].astype(float)
    s['sp'] = s['Species'].replace({'Tupaia chinensis belangeri': 'Tupaia belangeri'})
    return s.groupby(['cls', 'sp'])['mu'].median().reset_index()


# ----------------------------------------------------------------------------------------------- 4. the update
def update_numbers(e, latest):
    n = {}
    one = e['n_species_covered'].astype(int) == 1
    direct = e['counts_as_direct_estimate'] == 'yes'
    n['update_rows'] = len(e)
    n['update_distinct_dois'] = e['source_doi'].nunique()
    n['amphibian_rows'] = int((e['taxon_group'] == 'amphibian').sum())
    rep = e[e['taxon_group'] == 'reptile']
    n['reptile_rows'] = len(rep)
    n['reptile_species'] = rep[direct & one]['species'].nunique()
    n['reptile_studies'] = rep[direct]['source_doi'].nunique()
    n['reptile_trios'] = int(rep['n_trios_or_offspring'].str.extract(r'^(\d+) trio')[0].astype(int).sum())
    n['reptile_mutations'] = int(rep['n_de_novo_mutations'].astype(int).sum())
    n['reptile_species_new_since_paper'] = len(set(rep[direct & one]['species']) - set(rep[direct & one & (e['in_seed_analysis_set'] == 'yes')]['species']))
    n['reptile_single_trio_species'] = rep[rep['n_trios_or_offspring'] == '1 trio']['species'].nunique()
    n['reptile_squamata_species'] = rep[rep['order'] == 'Squamata']['species'].nunique()
    n['reptile_testudines_species'] = rep[rep['order'] == 'Testudines']['species'].nunique()
    f = e[e['taxon_group'] == 'fish']
    fd = f[direct]
    spec = set(fd[one]['species'])
    paper = set(fd[one & (e['in_seed_analysis_set'] == 'yes')]['species'])
    pooled = set()
    for s in fd[~one]['species']:
        pooled |= set(re.findall(r'[A-Z][a-z]+ [a-z]+', s))
    border = set(f[(e['counts_as_direct_estimate'] == 'borderline') & one]['species'])
    n['fish_rows'] = len(f)
    n['fish_direct_rows'] = len(fd)
    n['fish_borderline_rows'] = len(f) - len(fd)
    n['fish_direct_rows_with_verified_rate'] = int(((fd['mu_per_site_per_generation'] != '') & (fd['value_verified_in_primary'] == 'yes')).sum())
    n['fish_direct_studies'] = fd['source_doi'].nunique()
    n['fish_species_specific'] = len(spec)
    n['fish_species_specific_actinopterygii'] = fd[one & (e['class'] == 'Actinopterygii')]['species'].nunique()
    n['fish_species_specific_chondrichthyes'] = fd[one & (e['class'] == 'Chondrichthyes')]['species'].nunique()
    n['fish_species_pooled_or_cross_only'] = len(pooled - spec)
    n['fish_species_borderline_only'] = len(border - spec)
    n['fish_species_specific_in_paper_set'] = len(paper)
    n['fish_species_new_since_paper'] = len(spec - paper)
    n['fish_single_trio_species'] = fd[one & (fd['n_trios_or_offspring'] == '1 trio')]['species'].nunique()
    n['fish_rows_absent_from_authors2026'] = int((f['in_authors_db_v20261026'] == 'no').sum())
    n['shark_mutations'] = int(e[e['class'] == 'Chondrichthyes']['n_de_novo_mutations'].iloc[0])
    dn = pd.to_numeric(f['n_de_novo_mutations'], errors='coerce')
    n['fish_estimates_with_at_most_3_mutations'] = int((dn <= 3).sum())
    tel = fd[one & (e['class'] == 'Actinopterygii')]
    n['teleost_named_orders'] = tel[tel['order'] != 'incertae sedis']['order'].nunique()
    n['teleost_species_without_ncbi_order'] = tel[tel['order'] == 'incertae sedis']['species'].nunique()
    wgs = f[(f['design_class'] == 'trio_pedigree_WGS') & (f['mu_per_site_per_generation'] != '')]['mu_per_site_per_generation'].astype(float)
    rad = float(e[e['design_class'] == 'pedigree_RAD']['mu_per_site_per_generation'].iloc[0])
    n['rad_estimate_over_highest_wgs_fish_estimate'] = round(rad / wgs.max(), 1)
    # flags against the two versions of the authors' file
    lat_fr = latest[latest['cls'].isin(['Reptilia', 'Actinopterygii', 'Chondrichthyes'])]
    diffs = []
    for _, r in e.iterrows():
        pid = PID_OF_DOI.get(r['source_doi'])
        in_latest = pid is not None and (latest['PID'] == pid).any()
        check((r['in_authors_db_v20261026'] == 'yes') == in_latest, f"{r['est_id']}: in_authors_db_v20261026 flag is wrong")
        if r['mu_per_site_per_generation'] and pid:
            label = 'Amphilophus' if int(r['n_species_covered']) > 1 else r['species']
            t = lat_fr[(lat_fr['PID'] == pid) & (lat_fr['Species'] == label) & (lat_fr['u_mean'] != '')]['u_mean'].astype(float)
            if len(t):
                diffs.append(abs(float(r['mu_per_site_per_generation']) - t.mean()) / t.mean())
    n['rows_compared_with_authors2026'] = len(diffs)
    n['max_difference_from_authors2026_percent'] = round(100 * max(diffs), 2)
    check(max(diffs) < 0.02, 'a checked rate differs by more than 2% from the authors\' October 2026 file')
    fish_labels = set(lat_fr[lat_fr['cls'].isin(['Actinopterygii', 'Chondrichthyes'])]['Species'])
    check(fish_labels - {'Amphilophus'} == spec, 'fish species of the authors\' October 2026 file differ from the species-specific rows here')
    check(set(lat_fr[lat_fr['cls'] == 'Reptilia']['Species']) == set(rep['species']), 'reptile species differ from the authors\' October 2026 file')
    return n


def check_seed_flags(e, paper_all, ana):
    for _, r in e.iterrows():
        pid = PID_OF_DOI.get(r['source_doi'])
        check((r['in_seed_file'] == 'yes') == (pid is not None and (paper_all['PID'] == pid).any()), f"{r['est_id']}: in_seed_file flag is wrong")
        check((r['in_seed_analysis_set'] == 'yes') == (pid is not None and (ana['PID'] == pid).any()), f"{r['est_id']}: in_seed_analysis_set flag is wrong")


def class_numbers(e, ana, latest):
    n, table = {}, {}
    use = e[(e['used_in_class_summary'] == 'yes') & (e['mu_per_site_per_generation'] != '')].copy()
    use['mu'] = use['mu_per_site_per_generation'].astype(float)
    mine = use.groupby(['class', 'species'])['mu'].median().reset_index().rename(columns={'class': 'cls', 'species': 'sp'})
    auth = species_medians(latest)
    comb = pd.concat([auth[auth['cls'].isin(['Mammalia', 'Aves'])], mine])
    n_est = {**{c: int(((latest['cls'] == c) & latest['Method'].isin(['MA', 'PO']) & (latest['TYPE'] == 'snp') & (latest['Unit'] == 'bp/generation')
                         & ~latest['Comments'].str.contains('exome|male|sperm') & (latest['u_mean'] != '')).sum()) for c in ('Mammalia', 'Aves')},
             **use.groupby('class').size().to_dict()}
    for c in CLASSES:
        v = comb[comb['cls'] == c]['mu']
        if len(v) == 0:
            table[c] = None
            continue
        k = c.lower()
        n[f'class_{k}_n_species'] = len(v)
        n[f'class_{k}_median_e9'] = e9(v.median())
        n[f'class_{k}_min_e9'] = e9(v.min())
        n[f'class_{k}_max_e9'] = e9(v.max())
        table[c] = (len(v), n_est[c], e9(v.median()), e9(v.min()), e9(v.max()))
    allr = e[e['mu_per_site_per_generation'] != ''].copy()
    allr['mu'] = allr['mu_per_site_per_generation'].astype(float)
    vb = allr[allr['class'] == 'Actinopterygii'].groupby('species')['mu'].median()
    n['class_actinopterygii_variantB_median_e9'] = e9(vb.median())
    n['class_actinopterygii_variantB_n_species'] = len(vb)
    pm = species_medians(ana)
    v = pm[pm['cls'] == 'Actinopterygii']['mu']
    n['class_actinopterygii_paper2023_max_e9'] = e9(v.max())
    n['class_actinopterygii_paper2023_median_e9'] = e9(v.median())
    return n, table


def bookkeeping_numbers(run_quotes, cache):
    n = {}
    a = pd.read_csv(os.path.join(ROOT, 'data', 'amphibian_papers_assumed_rates.csv'), dtype=str, keep_default_na=False)
    v = a[a['per_generation'] != '']['per_generation'].astype(float)
    n['amphibian_papers_opened'] = len(a)
    n['amphibian_papers_with_per_generation_value'] = len(v)
    n['amphibian_assumed_rate_min_e9'] = e9(v.min())
    n['amphibian_assumed_rate_max_e9'] = e9(v.max())
    n['amphibian_assumed_rate_max_over_min'] = round(v.max() / v.min(), 1)
    if run_quotes:
        sys.path.insert(0, os.path.join(ROOT, 'code'))
        import check_quotes
        total, bad = check_quotes.run(cache, quiet=True)
        check(bad == 0, f'{bad} quotation piece(s) not found in the freshly opened sources')
        NOTES.append(f'  quotations re-opened and checked now: {total} pieces, {bad} missing')
    q = pd.read_csv(os.path.join(ROOT, 'data', 'quote_check.csv'), dtype=str, keep_default_na=False)
    n['quotation_pieces_checked'] = len(q)
    n['quotation_pieces_missing'] = int((q['found'] != 'yes').sum())
    n['quotation_pieces_in_estimates'] = int(q['est_id'].str.match(r'^[RFA]\d\d$').sum())
    check(n['quotation_pieces_missing'] == 0, 'data/quote_check.csv records a missing quotation')
    e = pd.read_csv(os.path.join(ROOT, 'estimates.csv'), dtype=str, keep_default_na=False)
    pieces = sum(len([p for p in (r['quote'] + ' [...] ' + r['quote_design']).split(' [...] ') if p.strip()]) for _, r in e.iterrows())
    check(pieces == n['quotation_pieces_in_estimates'], 'data/quote_check.csv is older than estimates.csv (run code/check_quotes.py)')
    log = [json.loads(l) for l in open(os.path.join(ROOT, 'data', 'search_log.jsonl'), encoding='utf-8')]
    n['search_queries_logged'] = len(log)
    md = open(os.path.join(ROOT, 'search_log.md'), encoding='utf-8').read()
    check(len(re.findall(r'^\| \d+ \| ', md, flags=re.M)) == len(log), 'search_log.md does not list every logged query')
    check('## Inclusion rule' in md, 'search_log.md has no inclusion rule')
    c = pd.read_csv(os.path.join(ROOT, 'data', 'citing_works_openalex.tsv'), sep='\t', dtype=str, keep_default_na=False)
    n['citing_works_seed'] = int(c['cites'].isin(['seed paper', 'both']).sum())
    n['citing_works_bergeron'] = int(c['cites'].isin(['Bergeron 2023', 'both']).sum())
    n['citing_works_union'] = len(c)
    w = pd.read_csv(os.path.join(ROOT, 'data', 'wang2026_TableS1_type_counts.csv'))
    t = w['Type'].str.lower()
    n['wang2026_tableS1_rows'] = int(w['n_rows'].sum())
    n['wang2026_tableS1_reptile_rows'] = int(w[t.str.startswith('reptil')]['n_rows'].sum())
    n['wang2026_tableS1_fish_rows'] = int(w[t == 'fish']['n_rows'].sum())
    n['wang2026_tableS1_amphibian_rows'] = int(w[t.str.startswith('amphib')]['n_rows'].sum())
    return n


# ----------------------------------------------------------------------------------------------- 5. RESULT.md and result.json
def same(a, b):
    try:
        return abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(b)))
    except (TypeError, ValueError):
        return str(a) == str(b)


def md_table_after(md, heading):
    part = md[md.index(heading):]
    rows = []
    started = False
    for line in part.split('\n')[1:]:
        if line.startswith('|'):
            started = True
            rows.append([c.strip() for c in line.strip().strip('|').split('|')])
        elif started:
            break
    return rows[2:]                 # without header and separator


def check_report(n, e, class_table):
    res = json.load(open(os.path.join(ROOT, 'result.json'), encoding='utf-8'))
    check(res.get('pid') == 438125192509 and res.get('status') == 'evidence added', 'result.json: pid or status')
    for key in ('headline', 'numbers', 'sources', 'limits'):
        check(key in res, f'result.json lacks {key}')
    rn = res['numbers']
    for k, v in rn.items():
        if not check(k in n, f'result.json number {k} is not recomputed by verify.py'):
            continue
        check(same(v, n[k]), f'result.json {k} = {v}, recomputed {n[k]}')
    check(set(n) <= set(rn), f'numbers recomputed but absent from result.json: {sorted(set(n) - set(rn))}')
    md = open(os.path.join(ROOT, 'RESULT.md'), encoding='utf-8').read()
    block = md[md.index('<!-- numbers:begin -->'):md.index('<!-- numbers:end -->')]
    listed = dict(re.findall(r'^\| ([a-zA-Z0-9_]+) \| ([^|]+) \|$', block, flags=re.M))
    listed.pop('Name', None)
    check(set(listed) == set(rn), 'numbers block of RESULT.md and result.json list different names')
    for k, v in listed.items():
        check(k in n and same(v.strip(), n[k]), f'RESULT.md numbers block: {k} = {v.strip()}, recomputed {n.get(k)}')
    # headline sentence
    m = re.search(r'paper: (\d+) species, all from one study, (\d+) trios in total\. Fishes went from (\d+) to (\d+) species .*?\((\d+) ray-finned fishes and (\d+) shark\)', md)
    if check(m is not None, 'headline sentence of RESULT.md not found'):
        got = [int(x) for x in m.groups()]
        want = [n['reptile_species'], n['reptile_trios'], n['fish_species_specific_in_paper_set'], n['fish_species_specific'],
                n['fish_species_specific_actinopterygii'], n['fish_species_specific_chondrichthyes']]
        check(got == want, f'headline numbers {got} differ from the recomputed {want}')
    check('still no trio, pedigree or mutation-accumulation estimate' in md and n['amphibian_rows'] == 0, 'amphibian statement and data disagree')
    # table 1: the seed per class
    for row in md_table_after(md, '### 1. The gap as of the paper'):
        k = LABEL[row[0]].lower()
        want = [n[f'seed_{k}_estimates'], n[f'seed_{k}_species_labels'], n[f'seed_{k}_studies'], n[f'seed_{k}_estimates_from_bergeron']]
        check([int(x) for x in row[1:5]] == want, f'seed table row {row[0]}: {row[1:5]} against {want}')
    # table 2: the estimates
    rows = md_table_after(md, '### 2. The update to 27 November 2026')
    check(len(rows) == len(e), 'update table of RESULT.md and estimates.csv have different numbers of rows')
    by_id = e.set_index('est_id')
    for row in rows:
        if not check(row[0] in by_id.index, f'{row[0]}: row of RESULT.md is not in estimates.csv'):
            continue
        r = by_id.loc[row[0]]
        check(row[1].strip('*') == r['species'], f'{row[0]}: species in RESULT.md')
        check(row[2] == r['order'], f'{row[0]}: order in RESULT.md')
        if r['mu_per_site_per_generation']:
            check(same(row[3].split()[0], float(r['mu_per_site_per_generation']) * 1e9), f'{row[0]}: rate in RESULT.md')
        else:
            check(row[3] in ('not verified', 'range only'), f'{row[0]}: empty rate shown as {row[3]}')
        if r['mu_ci_low']:
            lo, hi = re.match(r'([0-9.]+) to ([0-9.]+)', row[4]).groups()
            check(same(lo, float(r['mu_ci_low']) * 1e9) and same(hi, float(r['mu_ci_high']) * 1e9), f'{row[0]}: interval in RESULT.md')
        else:
            check(row[4] == '', f'{row[0]}: interval shown but none in estimates.csv')
        check(row[5] == r['n_trios_or_offspring'] and row[6] == r['n_de_novo_mutations'], f'{row[0]}: sample size in RESULT.md')
        check(('doi:' + r['source_doi']) in row[7] and row[8] == r['quote_location'], f'{row[0]}: source in RESULT.md')
    # table 4: classes
    for row in md_table_after(md, '### 4. Descriptive comparison across classes'):
        want = class_table[LABEL[row[0]]]
        if want is None:
            check(row[1] == '0' and row[3] == 'none', f'class table row {row[0]} should be empty')
        else:
            check(int(row[1]) == want[0] and int(row[2]) == want[1] and all(same(row[3 + i], want[2 + i]) for i in range(3)),
                  f'class table row {row[0]}: {row[1:6]} against {want}')
    # structure
    order = ['## Problem', '## Status', '## Result', '## How it was checked', '## What is not done, and known limits',
             '## Prior and related work', '## How to reproduce', '## Draft note to the authors']
    heads = re.findall(r'^## .+$', md, flags=re.M)
    check(heads == order, f'section headings of RESULT.md are {heads}')
    check('"Even among charismatic megafauna, experimental mutation rate estimates remain unknown for amphibia and scarce for reptiles and fish."' in md,
          'the map sentence is not quoted verbatim')
    note = ' '.join(l[1:].strip() for l in md[md.index('## Draft note to the authors'):].split('\n') if l.startswith('>'))
    words = len(note.split())
    check(0 < words <= 150, f'draft note has {words} words (limit 150)')
    check('AI agent' in note and 'not been reviewed' in note, 'draft note does not say that an AI agent wrote it and that it is unreviewed')
    NOTES.append(f'  draft note: {words} words')
    check(set(e['source_doi']) <= {s.split()[0].replace('doi:', '') for s in res['sources'] if s.startswith('doi:')}, 'a DOI of estimates.csv is not in result.json sources')


def folder_size():
    total = 0
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        total += sum(os.path.getsize(os.path.join(base, f)) for f in files)
    check(total < 3_000_000, f'folder is {total} bytes (limit 3 MB)')
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=os.path.join(tempfile.gettempdir(), 'mutlit_cache_438125192509'))
    ap.add_argument('--quotes', action='store_true', help='re-open every source and re-find every quotation')
    a = ap.parse_args()
    t0 = time.time()
    e = load_estimates()
    n = {}
    n.update(check_bergeron_rows(e))
    n_doi = check_dois(e)
    seed_n, ana, latest = seed_numbers(a.cache)
    n.update(seed_n)
    paper_all = add_class(fetch('paper', a.cache))
    check_seed_flags(e, paper_all, ana)
    n.update(update_numbers(e, latest))
    cn, class_table = class_numbers(e, ana, latest)
    n.update(cn)
    n.update(bookkeeping_numbers(a.quotes, a.cache))
    check_report(n, e, class_table)
    size = folder_size()
    print('DOIs of estimates.csv resolved:', n_doi, 'of', e['source_doi'].nunique())
    print('\n'.join(NOTES))
    print(f"seed (paper-time file): {n['seed_studies']} studies, {n['seed_species']} species; amphibians {n['seed_amphibia_estimates']}, "
          f"reptiles {n['seed_reptilia_estimates']} estimates / {n['seed_reptilia_species_labels']} species, "
          f"ray-finned fishes {n['seed_actinopterygii_estimates']} estimates / {n['seed_actinopterygii_species_labels']} labels")
    print(f"update (estimates.csv): {n['update_rows']} rows; amphibians {n['amphibian_rows']}; reptile species {n['reptile_species']}; "
          f"fish species with their own estimate {n['fish_species_specific']} (was {n['fish_species_specific_in_paper_set']})")
    print(f'numbers recomputed and compared: {len(n)}; folder size {size} bytes; time {time.time() - t0:.0f} s')
    if FAIL:
        print(f'\nFAILED: {len(FAIL)} check(s)')
        for f in FAIL:
            print('  -', f)
        sys.exit(1)
    print('\nALL CHECKS PASSED')


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:                      # an unexpected error is a failed verification, not a pass
        import traceback
        traceback.print_exc()
        print(f'\nFAILED: verification stopped on an error ({type(exc).__name__}: {exc}); checks failed before it: {len(FAIL)}')
        for f in FAIL:
            print('  -', f)
        sys.exit(2)
