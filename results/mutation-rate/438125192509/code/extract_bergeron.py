#!/usr/bin/env python
"""Extract the fish and reptile rows of Bergeron et al. 2023 (Nature, doi:10.1038/s41586-023-05752-y, CC BY 4.0)
Supplementary Tables 2, 8 and 9 into small CSV files.

Usage:  python code/extract_bergeron.py [--cache DIR]

The supplementary workbook (41586_2023_5752_MOESM5_ESM.xlsx, 885,604 bytes, MD5 cb40d84b25209f23d66bae70598ab065 as
declared in the PMC record PMC9995274) is taken from the Europe PMC supplementary-files archive (about 6 MB,
downloaded once into DIR). Writes
    data/bergeron2023_ST2_fish_reptile_trios.csv     one row per trio
    data/bergeron2023_ST9_fish_reptile_species.csv   one row per species (life history, yearly and modelled rates)
    data/bergeron2023_ST8_fish_rows.csv              the two fish rows with a species-level observed rate and interval
    data/bergeron2023_group_counts.csv               species per "Taxonomic group" (all 68 species)
"""
import argparse, csv, hashlib, io, os, sys, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
URL = 'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9995274/supplementaryFiles'
NAME = '41586_2023_5752_MOESM5_ESM.xlsx'
MD5 = 'cb40d84b25209f23d66bae70598ab065'
UA = {'User-Agent': 'research-script/1.0'}


def workbook(cache):
    os.makedirs(cache, exist_ok=True)
    path = os.path.join(cache, NAME)
    if not os.path.exists(path):
        import requests
        r = requests.get(URL, headers=UA, timeout=600)
        r.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            with open(path, 'wb') as f:
                f.write(z.read(NAME))
    got = hashlib.md5(open(path, 'rb').read()).hexdigest()
    if got != MD5:
        raise SystemExit('MD5 mismatch for the supplementary workbook: ' + got)
    return path


def sheet(wb, name, header_row=1):
    rows = [r for r in wb[name].iter_rows(values_only=True)]
    hdr = rows[header_row]
    ncol = max(i for i, c in enumerate(hdr) if c is not None) + 1
    cols = [str(c).replace('_x000D_', '').replace('\r', '').strip() for c in hdr[:ncol]]
    out = []
    for r in rows[header_row + 1:]:
        if all(c is None for c in r[:ncol]):
            continue
        out.append(dict(zip(cols, r[:ncol])))
    return cols, out


def write(path, cols, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: ('' if v is None else v) for k, v in r.items()})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=os.path.join(tempfile.gettempdir(), 'mutlit_cache_438125192509'))
    a = ap.parse_args()
    import openpyxl
    wb = openpyxl.load_workbook(workbook(a.cache), read_only=True, data_only=True)
    c9, s9 = sheet(wb, 'Supplementary Table 9')
    c2, s2 = sheet(wb, 'Supplementary Table 2')
    c8, s8 = sheet(wb, 'Supplementary Table 8')
    groups = {}
    for r in s9:
        groups[r['Taxonomic group']] = groups.get(r['Taxonomic group'], 0) + 1
    keep = {r['Species name'] for r in s9 if r['Taxonomic group'] in ('Fish', 'Reptile')}
    d = os.path.join(ROOT, 'data')
    drop9 = {'mean_x', 'sd', 'lower_x', 'upper_x', 'n_eff', 'Rhat4', 'Assembly from'}
    c9k = [c for c in c9 if c not in drop9]
    write(os.path.join(d, 'bergeron2023_ST9_fish_reptile_species.csv'), c9k,
          [{k: r[k] for k in c9k} for r in s9 if r['Species name'] in keep])
    write(os.path.join(d, 'bergeron2023_ST2_fish_reptile_trios.csv'), c2, [r for r in s2 if r['Species name'] in keep])
    keep8 = {k.replace('_', ' ') for k in keep}
    write(os.path.join(d, 'bergeron2023_ST8_fish_rows.csv'), c8, [r for r in s8 if r['Species name'] in keep8])
    write(os.path.join(d, 'bergeron2023_group_counts.csv'), ['Taxonomic group', 'n_species'],
          [{'Taxonomic group': k, 'n_species': v} for k, v in sorted(groups.items())])
    print('species per group:', groups, '| trios in ST2:', len(s2), '| fish+reptile trios:', sum(1 for r in s2 if r['Species name'] in keep))


if __name__ == '__main__':
    main()
