# Used on 2026-11-27 for the searches in search_log.md. Run from a scratch folder: results go to ./search/ (and ./api/ for
# openalex_cites.py), and every query is appended to ./search/log.jsonl, which became data/search_log.jsonl.
"""Fetch Europe PMC full text XML for a PMID/PMCID/DOI and save XML + plain text.
Usage: epmc_fulltext.py <outdir> <ext_id e.g. MED:123 | PMC:PMC123 | DOI:10.x>"""
import sys, os, re, html, json, time, requests, warnings
warnings.filterwarnings('ignore')
outdir = sys.argv[1]
os.makedirs(outdir, exist_ok=True)
UA = {'User-Agent': 'research-script/1.0'}
def to_text(s):
    s = re.sub(r'</(p|title|sec|table-wrap|tr|caption|ref|abstract|label|list-item)>', '\n', s)
    s = re.sub(r'</(td|th)>', ' | ', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t   ]+', ' ', s)
    return re.sub(r'\n\s*\n+', '\n', s)
for ext in sys.argv[2:]:
    kind, val = ext.split(':', 1)
    q = {'MED': f'EXT_ID:{val} AND SRC:MED', 'PMC': f'PMCID:{val}', 'DOI': f'DOI:"{val}"', 'PPR': f'EXT_ID:{val} AND SRC:PPR'}[kind]
    r = requests.get('https://www.ebi.ac.uk/europepmc/webservices/rest/search', params={'query': q, 'format': 'json', 'resultType': 'core', 'pageSize': 5}, headers=UA, timeout=60)
    res = r.json().get('resultList', {}).get('result', [])
    if not res:
        print(ext, 'NOT FOUND'); continue
    x = res[0]
    pmcid = x.get('pmcid'); src = x.get('source'); xid = x.get('id')
    meta = {k: x.get(k) for k in ['id', 'source', 'pmid', 'pmcid', 'doi', 'title', 'authorString', 'pubYear', 'firstPublicationDate', 'isOpenAccess', 'inEPMC', 'hasSuppl']}
    meta['journal'] = (x.get('journalInfo') or {}).get('journal', {}).get('title')
    meta['abstract'] = x.get('abstractText')
    tag = (pmcid or f'{src}_{xid}')
    json.dump(meta, open(os.path.join(outdir, tag + '.meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    url = None
    if pmcid:
        url = f'https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML'
    elif src == 'PPR':
        url = f'https://www.ebi.ac.uk/europepmc/webservices/rest/{xid}/fullTextXML'
    got = False
    if url:
        fr = requests.get(url, headers=UA, timeout=120)
        if fr.status_code == 200 and len(fr.content) > 2000:
            open(os.path.join(outdir, tag + '.xml'), 'wb').write(fr.content)
            open(os.path.join(outdir, tag + '.txt'), 'w', encoding='utf-8').write(to_text(fr.content.decode('utf-8', 'replace')))
            got = True
    print(ext, '->', tag, '| OA:', meta['isOpenAccess'], '| fulltext:', got, '|', (meta['title'] or '')[:90], '|', meta['doi'])
    time.sleep(0.4)
