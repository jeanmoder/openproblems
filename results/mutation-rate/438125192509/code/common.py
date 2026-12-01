"""Shared constants and helpers (case 438125192509). Standard library + pandas/openpyxl/requests only."""
import hashlib, os, re

UA = {'User-Agent': 'research-script/1.0'}

# Wang & Obbard's public repository (github.com/Yiguan/mutation_literature), pinned commits.
SEED = {
    # blob first committed 2023-06-19 (publication day of the Evolution Letters paper), unchanged at this commit (2023-06-20)
    'paper': {
        'commit': '68e8031900292d441bdaacf9db6d81f08d544e6d',
        'file': 'mutation_rate_literature_updating3.xlsx',
        'sheet': 'raw',
        'sha256': '03b6b7ef8074765971c2d438d4bce238bd8bba03967ed6857f7bbcbe37bc12ca',
    },
    # the authors' own running update, last commit touching the data file before 2026-11-27
    'latest': {
        'commit': 'd8c28f142336158ebe2db0b4f336967b686682cc',
        'file': 'eukaryotic_mutDB_v20261026.xlsx',
        'sheet': 'mutate_rate',
        'sha256': 'f594f21ad1809627daf68b12673eb38f8564918bf718576624908bb29ade22fc',
    },
}
RAW = 'https://raw.githubusercontent.com/Yiguan/mutation_literature/{commit}/{file}'

# PIDs that the authors' analysis script (mutation_meta3.R, line 78) removes before analysis:
# 2023002 silkworm (Han et al. 2023), 2023003 sticklebacks preprint, 2023004 guppy preprint.
EXCLUDED_PIDS = {'2023002', '2023003', '2023004'}

# Study identifiers (PID) of the authors' file for the sources of estimates.csv
PID_DOI = {
    '2013004': '10.1534/g3.112.003897', '2017004': '10.7554/eLife.23907', '2018009': '10.1038/s41559-018-0717-x',
    '2022010': '10.1126/sciadv.abm4950', '2023001': '10.1038/s41586-023-05752-y', '2023003': '10.1093/molbev/msad192',
    '2023004': '10.1101/gr.277936.123', '2023006': '10.1111/1755-0998.13841', '2023008': '10.1038/s41467-023-42238-x',
    '2025002': '10.1038/s41437-025-00767-9', '2026002': '10.1038/s41437-026-00852-7', '2026006': '10.64898/2026.07.31.741990',
}

VERT_GROUPS = ['human', 'primates', 'mammals', 'birds', 'reptiles', 'fish']

# labels in the authors' file that are not plain binomials
NAME_ALIAS = {
    'Tupaia chinensis belangeri': 'Tupaia belangeri',
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def conventional_class(ncbi_class, ncbi_order):
    """Map NCBI Taxonomy ranks to the conventional vertebrate classes used in the report."""
    if ncbi_class == 'Mammalia':
        return 'Mammalia'
    if ncbi_class == 'Aves':
        return 'Aves'
    if ncbi_class == 'Amphibia':
        return 'Amphibia'
    if ncbi_class == 'Lepidosauria' or ncbi_order in ('Testudines', 'Crocodylia'):
        return 'Reptilia'            # non-avian reptiles (NCBI has no class Reptilia)
    if ncbi_class == 'Actinopteri':
        return 'Actinopterygii'      # ray-finned fishes (NCBI class Actinopteri)
    if ncbi_class == 'Chondrichthyes':
        return 'Chondrichthyes'
    return ncbi_class or ''


def read_sheet(path, sheet):
    """Read one sheet of the authors' xlsx into a list of dicts (all values as stripped strings)."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet]
    rows = [r for r in ws.iter_rows(values_only=True) if not all(c is None or str(c).strip() == '' for c in r)]
    hdr = [str(c).strip() if c is not None else f'col{i}' for i, c in enumerate(rows[0])]
    out = []
    for r in rows[1:]:
        out.append({h: ('' if c is None else str(c).strip()) for h, c in zip(hdr, r)})
    return out


def analysis_subset(rows):
    """The filter of the authors' script: Method in {MA, PO} and the three late PIDs removed."""
    return [r for r in rows if r['Method'] in ('MA', 'PO') and r['PID'] not in EXCLUDED_PIDS]


def is_snm_per_generation(r):
    return r['TYPE'] == 'snp' and r['Unit'] == 'bp/generation'


def comment_excluded(r):
    """The authors' script drops rows whose Comments contain 'exome', 'male' or 'sperm' from the SNM analysis."""
    c = r.get('Comments', '')
    return any(w in c for w in ('exome', 'male', 'sperm'))


def norm(s):
    """Whitespace/minus normalisation used when checking that a quotation occurs in a source text."""
    s = s.replace('−', '-').replace('–', '-').replace('—', '-').replace('×', 'x').replace(' ', ' ').replace(' ', ' ').replace(' ', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def sig3(x):
    """Three significant digits, ties rounded up, free of binary-float noise (9.965e-09 -> 9.97e-09). Returns a float."""
    from decimal import Decimal, ROUND_HALF_UP
    if x in ('', None):
        return None
    d = Decimal(f'{float(x):.6e}')          # six digits first, to remove representation noise
    if d == 0:
        return 0.0
    exp = d.adjusted()
    q = Decimal(1).scaleb(exp - 2)
    return float(d.quantize(q, rounding=ROUND_HALF_UP))


def e9(x):
    """A rate as text in units of 1e-9 per site per generation, three significant digits."""
    if x in ('', None):
        return ''
    v = sig3(float(x) * 1e9)
    return f'{v:g}'
