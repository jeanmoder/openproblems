#!/usr/bin/env python
"""Re-open every source of estimates.csv and check that each quotation is really in it.

Usage:  python code/check_quotes.py [--cache DIR] [--offline]

For text sources the script downloads the open full text or abstract again (Europe PMC REST, NCBI PMC efetch,
bioRxiv API; about 1.5 MB in total, cached in DIR) and tests that each quoted piece occurs in it. The comparison
ignores white space and treats the typographic variants of "x" and "-" as equal; nothing else is normalised.
For table sources (Bergeron et al. 2023 Supplementary Tables 2, 8, 9; Wang et al. 2026 Table S7) the quoted cell
values are compared with the extracted tables in data/.
Writes data/quote_check.csv and exits non-zero if any piece is missing.
"""
import argparse, csv, html, json, os, re, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SEP = ' [...] '
UA = {'User-Agent': 'research-script/1.0'}

# where each DOI was read (open sources only)
SOURCES = {
    '10.1534/g3.112.003897': [('epmc_fulltext', 'PMC3538344')],
    '10.7554/eLife.23907': [('epmc_fulltext', 'PMC5524536')],
    '10.1038/s41559-018-0717-x': [('ncbi_pmc', '6443041')],
    '10.1126/sciadv.abm4950': [('epmc_fulltext', 'PMC8906746')],
    '10.1093/molbev/msad192': [('epmc_fulltext', 'PMC10503787')],
    '10.1101/gr.277936.123': [('epmc_fulltext', 'PMC10547258')],
    '10.1111/1755-0998.13841': [('epmc_abstract', 'EXT_ID:37486035 AND SRC:MED'), ('epmc_abstract', 'EXT_ID:PPR527917 AND SRC:PPR')],
    '10.1038/s41467-023-42238-x': [('epmc_fulltext', 'PMC10587355')],
    '10.1038/s41437-025-00767-9': [('epmc_fulltext', 'PMC12218844')],
    '10.1038/s41437-026-00852-7': [('epmc_fulltext', 'PMC13354566')],
    '10.64898/2026.07.31.741990': [('epmc_abstract', 'EXT_ID:PPR1291782 AND SRC:PPR'), ('biorxiv_api', '10.64898/2026.07.31.741990')],
    '10.64898/2026.01.11.698928': [('epmc_abstract', 'EXT_ID:PPR1227198 AND SRC:PPR'), ('biorxiv_api', '10.64898/2026.01.11.698928')],
}


# quotations used in RESULT.md that are not in estimates.csv: (label, source kind, identifier, text)
EXTRA = [
    ('seed abstract', 'epmc_fulltext', 'PMC10355183', 'Even among charismatic megafauna, experimental mutation rate estimates remain unknown for amphibia and scarce for reptiles and fish.'),
    ('seed discussion', 'epmc_fulltext', 'PMC10355183', 'Even for vertebrates—and despite the recent large study by Bergeron et al. (2023) who examined 68 species—data are still scarce for reptiles and entirely lacking for amphibians.'),
    ('seed results, counts', 'epmc_fulltext', 'PMC10355183', 'In total, we included 140 studies using either MA or PO approaches, covering 134 species'),
    ('seed results, groups', 'epmc_fulltext', 'PMC10355183', 'Excluding the recent study of Bergeron et al. (2023), we only identified four studies on fish, two studies on birds, and one study on reptiles.'),
    ('seed methods, search date', 'epmc_fulltext', 'PMC10355183', 'We first searched Clarivate Web of Science up to 21 September 2022'),
    ('seed scope', 'epmc_fulltext', 'PMC10355183', 'published eukaryotic single-nucleotide mutation (SNM) and insertion–deletion (indel) mutation rate estimates that use direct sequencing of multiple generations, through either MA or PO comparisons'),
    ('seed exclusions', 'epmc_fulltext', 'PMC10355183', '20 studies that used phylogenetic approaches to infer mutation rates, 14 studies that used phenotypic markers, and 2 other studies that used recombination landscape or the site frequency spectrum'),
    ('seed analysis script, cichlid tip', 'github_raw', 'Yiguan/mutation_literature/68e8031900292d441bdaacf9db6d81f08d544e6d/mutation_meta3.R', "bb_snp[Species=='Amphilophus', Species2:='Amphilophus labiatus']"),
    ('seed analysis script, filter', 'github_raw', 'Yiguan/mutation_literature/68e8031900292d441bdaacf9db6d81f08d544e6d/mutation_meta3.R', "filter(! PID %in% c(2023002,2023003,2023004))"),
    ('authors README, coverage', 'github_raw', 'Yiguan/mutation_literature/d8c28f142336158ebe2db0b4f336967b686682cc/README.md', 'now to August 2026'),
    ('Bergeron on class differences', 'epmc_fulltext', 'PMC9995274', 'the difference among the four major classes of vertebrates is not overall statistically significant'),
    ('Bergeron class means, reptiles', 'epmc_fulltext', 'PMC9995274', 'reptiles (average of all species 1.17 × 10−8'),
    ('Bergeron class means, fishes', 'epmc_fulltext', 'PMC9995274', 'fishes (average of all species 5.97 × 10−9'),
    ('Bergeron abstract', 'epmc_fulltext', 'PMC9995274', '151 parent–offspring trios from 68 species of mammals, fishes, birds and reptiles'),
    ('Malinsky on the RAD estimate', 'ncbi_pmc', '6443041', 'from relatively low depth RADseq data that may have made accurate verification more difficult'),
    ('Lewin & Eyre-Walker 2025, update', 'epmc_fulltext', 'PMC11969216', 'This yielded an additional 30 estimates and brought the total number of species with genome-wide mutation rate estimates to 156'),
    ('Lewin & Eyre-Walker 2025, search window', 'epmc_fulltext', 'PMC11969216', 'for the period from 2022 September 22 to 2024 April 15'),
    ('tiger salamander microsatellites', 'epmc_abstract', 'EXT_ID:19107324 AND SRC:MED', 'These data on 7,906 allele transfers provide the first direct estimates of MMRs in amphibians'),
    ('Xenopus embryo reporter assay', 'epmc_abstract', 'EXT_ID:34939656 AND SRC:MED', 'We report the occurrence of a high mutation rate in Xenopus and show that it is dependent upon the translesion DNA synthesis (TLS) master regulator Rad18.'),
    ('zebrafish exome trios', 'epmc_fulltext', 'PMC6797590', 'Given the estimated 0.01% gene level baseline mutation rate in zebrafish (Mullins et al., 1994), we expect approximately 2-3 exonic changes per generation.'),
]


def squash(s, markup=True):
    if markup:                      # XML or HTML sources: drop tags and decode entities
        s = re.sub(r'<[^>]+>', '', s)
        s = html.unescape(s)
    for a, b in (('−', '-'), ('–', '-'), ('—', '-'), ('‐', '-'), ('‑', '-'), ('×', 'x'), ('’', "'"),
                 ('‘', "'"), ('µ', 'μ'), ('{micro}', 'μ')):
        s = s.replace(a, b)
    return re.sub(r'\s+', '', s)


def fetch(kind, ident, cache, offline):
    import requests
    os.makedirs(cache, exist_ok=True)
    path = os.path.join(cache, 'src_' + re.sub(r'[^A-Za-z0-9]+', '_', f'{kind}_{ident}') + '.txt')
    if os.path.exists(path):
        return open(path, encoding='utf-8').read()
    if offline:
        raise SystemExit(f'offline and not cached: {kind} {ident}')
    if kind == 'epmc_fulltext':
        url, params = f'https://www.ebi.ac.uk/europepmc/webservices/rest/{ident}/fullTextXML', None
    elif kind == 'ncbi_pmc':
        url, params = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi', {'db': 'pmc', 'id': ident, 'retmode': 'xml'}
    elif kind == 'epmc_abstract':
        url, params = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search', {'query': ident, 'format': 'json', 'resultType': 'core', 'pageSize': 1}
    elif kind == 'biorxiv_api':
        url, params = f'https://api.biorxiv.org/details/biorxiv/{ident}', None
    elif kind == 'github_raw':
        url, params = f'https://raw.githubusercontent.com/{ident}', None
    else:
        raise SystemExit('unknown source kind ' + kind)
    text = None
    for attempt in range(4):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=180)
            if r.status_code == 200 and len(r.content) > 300:
                text = r.content.decode('utf-8', 'replace')
                break
        except Exception:
            pass
        time.sleep(3 + 3 * attempt)
    if text is None:
        raise SystemExit(f'could not fetch {kind} {ident}')
    if kind == 'epmc_abstract':
        res = json.loads(text).get('resultList', {}).get('result', [])
        text = (res[0].get('title', '') + '\n' + (res[0].get('abstractText') or '')) if res else ''
    if kind == 'biorxiv_api':
        text = '\n'.join((c.get('title', '') + '\n' + c.get('abstract', '')) for c in json.loads(text).get('collection', []))
    open(path, 'w', encoding='utf-8').write(text)
    time.sleep(0.5)
    return text


def table_rows(name):
    return list(csv.DictReader(open(os.path.join(ROOT, 'data', name), encoding='utf-8')))


def same(a, b):
    try:
        return abs(float(a) - float(b)) <= 1e-12 * max(1.0, abs(float(b))) or abs(float(a) - float(b)) <= 5e-4 * abs(float(b))
    except ValueError:
        return str(a).strip() == str(b).strip()


def check_table_piece(piece):
    """Quoted table cells against the extracted tables. Returns (ok, where)."""
    if piece.startswith('Supplementary Table 2'):
        col = re.search(r"column '([^']+)'", piece).group(1)
        st2 = {r['Sample ID']: r for r in table_rows('bergeron2023_ST2_fish_reptile_trios.csv')}
        pairs = re.findall(r'([A-Za-z0-9._]+) ([0-9.eE+-]+)(?:;|$)', piece.split(':', 1)[1])
        ok = bool(pairs) and all(sid in st2 and same(val, st2[sid][col]) for sid, val in pairs)
        m = re.search(r'rows for (\w+)', piece)
        if ok and m:   # every trio of the species must be quoted
            ok = {sid for sid, _ in pairs} == {k for k, r in st2.items() if r['Species name'] == m.group(1)}
        return ok, 'data/bergeron2023_ST2_fish_reptile_trios.csv'
    if piece.startswith('Supplementary Table 9'):
        sp = re.search(r'row (\w+):', piece).group(1)
        row = next(r for r in table_rows('bergeron2023_ST9_fish_reptile_species.csv') if r['Species name'] == sp)
        cells = re.findall(r"'([^']+)' ([^;]+)(?:;|$)", piece.split(':', 1)[1])
        return bool(cells) and all(same(v.strip(), row[k]) for k, v in cells), 'data/bergeron2023_ST9_fish_reptile_species.csv'
    if piece.startswith('Supplementary Table 8'):
        sp = re.search(r'row ([A-Za-z ]+):', piece).group(1)
        row = next(r for r in table_rows('bergeron2023_ST8_fish_rows.csv') if r['Species name'] == sp)
        cells = re.findall(r"'([^']+)' ([^;]+)(?:;|$)", piece.split(':', 1)[1])
        return bool(cells) and all(same(v.strip(), row[k]) for k, v in cells), 'data/bergeron2023_ST8_fish_rows.csv'
    if piece.startswith('Table S7 row:'):
        cells = [c.strip() for c in piece.split(':', 1)[1].split('|')]
        for r in table_rows('wang2026_TableS7_fish_rates.csv'):
            vals = [str(v).strip() for v in r.values()]
            if all(any(same(c, v) for v in vals) for c in cells):
                return True, 'data/wang2026_TableS7_fish_rates.csv'
        return False, 'data/wang2026_TableS7_fish_rates.csv'
    return None, ''


def run(cache, offline=False, quiet=False):
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'estimates.csv'), encoding='utf-8')))
    out, bad = [], 0
    texts = {}
    for r in rows:
        pieces = [p for col in ('quote', 'quote_design') for p in r[col].split(SEP) if p.strip()]
        for i, piece in enumerate(pieces, 1):
            ok, where = check_table_piece(piece)
            if ok is None:
                doi = r['source_doi']
                if doi not in texts:
                    texts[doi] = [(f'{k}:{i_}', squash(fetch(k, i_, cache, offline))) for k, i_ in SOURCES[doi]]
                hit = [name for name, t in texts[doi] if squash(piece) in t]
                ok, where = bool(hit), '; '.join(hit)
            bad += (not ok)
            out.append({'est_id': r['est_id'], 'source_doi': r['source_doi'], 'piece': i, 'found': 'yes' if ok else 'NO',
                        'found_in': where, 'text': piece[:160]})
    # quotations in data/amphibian_papers_assumed_rates.csv (Europe PMC full text) and the EXTRA list above
    ctx = os.path.join(ROOT, 'data', 'amphibian_papers_assumed_rates.csv')
    extra = [(f"context:{r['doi']}", 'epmc_fulltext', r['epmc_id'], r['quote']) for r in csv.DictReader(open(ctx, encoding='utf-8'))] if os.path.exists(ctx) else []
    for label, kind, ident, text in extra + EXTRA:
        ok = squash(text, False) in squash(fetch(kind, ident, cache, offline), markup=(kind != 'github_raw'))
        bad += (not ok)
        out.append({'est_id': label, 'source_doi': '', 'piece': 1, 'found': 'yes' if ok else 'NO', 'found_in': f'{kind}:{ident}', 'text': text[:160]})
    with open(os.path.join(ROOT, 'data', 'quote_check.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['est_id', 'source_doi', 'piece', 'found', 'found_in', 'text'])
        w.writeheader()
        w.writerows(out)
    if not quiet:
        for o in out:
            if o['found'] != 'yes':
                print('MISSING', o['est_id'], o['source_doi'], '|', o['text'])
        print(f'quotation pieces checked: {len(out)}; missing: {bad}')
    return len(out), bad


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=os.path.join(tempfile.gettempdir(), 'mutlit_cache_438125192509'))
    ap.add_argument('--offline', action='store_true')
    a = ap.parse_args()
    n, bad = run(a.cache, a.offline)
    sys.exit(1 if bad else 0)
