#!/usr/bin/env python
"""Extract two supplementary tables of Wang et al. 2026 (Heredity, doi:10.1038/s41437-026-00852-7, CC BY 4.0):
Table S7 (mutation rates of fishes) and the taxon counts of Table S1 (their literature list of pedigree studies).

Usage:  python code/extract_wang2026.py [--cache DIR]

The workbook 41437_2026_852_MOESM1_ESM.xlsx is taken from the Europe PMC supplementary-files archive of PMC13354566
(about 3 MB, downloaded once into DIR). Writes
    data/wang2026_TableS7_fish_rates.csv
    data/wang2026_TableS1_type_counts.csv
    data/wang2026_TableS1_fish_reptile_rows.csv
"""
import argparse, csv, io, os, tempfile, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
URL = 'https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13354566/supplementaryFiles'
NAME = '41437_2026_852_MOESM1_ESM.xlsx'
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
    return path


def rows_of(ws):
    return [r for r in ws.iter_rows(values_only=True) if not all(c is None for c in r)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', default=os.path.join(tempfile.gettempdir(), 'mutlit_cache_438125192509'))
    a = ap.parse_args()
    import openpyxl
    wb = openpyxl.load_workbook(workbook(a.cache), read_only=True, data_only=True)
    d = os.path.join(ROOT, 'data')
    s7 = rows_of(wb['TableS7. Mutation rate of fish'])
    hdr = [c for c in s7[0] if c is not None]
    with open(os.path.join(d, 'wang2026_TableS7_fish_rates.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(hdr)
        for r in s7[1:]:
            w.writerow([('' if c is None else str(c).replace('﻿', '').replace('\xa0', ' ').strip()) for c in r[:len(hdr)]])
    s1 = rows_of(wb['TableS1. Literature search'])
    h1 = [c for c in s1[0] if c is not None]
    counts = {}
    for r in s1[1:]:
        k = str(r[1]).strip()
        counts[k] = counts.get(k, 0) + 1
    with open(os.path.join(d, 'wang2026_TableS1_type_counts.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['Type', 'n_rows'])
        for k in sorted(counts):
            w.writerow([k, counts[k]])
    with open(os.path.join(d, 'wang2026_TableS1_fish_reptile_rows.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(h1)
        for r in s1[1:]:
            if str(r[1]).strip().lower() in ('fish', 'reptiles', 'amphibians', 'amphibian', 'amphibia'):
                w.writerow([('' if c is None else str(c).replace('\xa0', ' ').strip()) for c in r[:len(h1)]])
    print('Table S1 rows:', len(s1) - 1, counts)
    print('Table S7 rows:', len(s7) - 1)


if __name__ == '__main__':
    main()
