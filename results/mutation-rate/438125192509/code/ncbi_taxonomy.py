#!/usr/bin/env python
"""Resolve species names to NCBI Taxonomy (class, order, family) through E-utilities and cache the answers.

Usage:  python code/ncbi_taxonomy.py names.txt [cache.json]

One name per line. Already cached names are skipped, so the script can be re-run. Used once to build
data/ncbi_taxonomy.json for every species label in the two versions of Wang & Obbard's dataset and for the
species of estimates.csv. About one second per new name (two requests, no API key).
"""
import json, os, sys, time, warnings
import xml.etree.ElementTree as ET

warnings.filterwarnings('ignore')
import requests

UA = {'User-Agent': 'research-script/1.0'}
BASE = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/'


def get(url, params):
    for attempt in range(5):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=60)
            if r.status_code == 200:
                return r
        except Exception:
            pass
        time.sleep(1.5 + attempt)
    raise SystemExit('NCBI request failed: ' + url)


def main():
    names = [l.strip() for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
    cache_fn = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'ncbi_taxonomy.json')
    cache = json.load(open(cache_fn, encoding='utf-8')) if os.path.exists(cache_fn) else {}
    for nm in names:
        if nm in cache:
            continue
        q = nm
        ids = get(BASE + 'esearch.fcgi', {'db': 'taxonomy', 'term': q, 'retmode': 'json'}).json()['esearchresult'].get('idlist', [])
        time.sleep(0.4)
        if not ids:                       # retry with genus + species only
            q = ' '.join(nm.split()[:2])
            ids = get(BASE + 'esearch.fcgi', {'db': 'taxonomy', 'term': q, 'retmode': 'json'}).json()['esearchresult'].get('idlist', [])
            time.sleep(0.4)
        if not ids:
            cache[nm] = {'query': q, 'taxid': None}
            continue
        x = get(BASE + 'efetch.fcgi', {'db': 'taxonomy', 'id': ids[0], 'retmode': 'xml'})
        time.sleep(0.4)
        t = ET.fromstring(x.content).find('Taxon')
        lin = {}
        for e in t.find('LineageEx').findall('Taxon'):
            lin.setdefault(e.findtext('Rank'), []).append(e.findtext('ScientificName'))
        cache[nm] = {'query': q, 'taxid': ids[0], 'scientific_name': t.findtext('ScientificName'), 'rank': t.findtext('Rank'),
                     'lineage': t.findtext('Lineage'), 'class': (lin.get('class') or [None])[0],
                     'order': (lin.get('order') or [None])[0], 'family': (lin.get('family') or [None])[0],
                     'superclass': (lin.get('superclass') or [None])[0]}
        json.dump(cache, open(cache_fn, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(cache, open(cache_fn, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('resolved', sum(1 for n in names if cache.get(n, {}).get('taxid')), 'of', len(names))


if __name__ == '__main__':
    main()
