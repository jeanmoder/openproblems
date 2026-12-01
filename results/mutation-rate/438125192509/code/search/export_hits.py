"""Export the screened hit lists (titles only) and the citing-works list to the case folder. Usage: export_hits.py OUT"""
import json, glob, csv, re, os, sys
OUT = sys.argv[1]
def clean(s): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s or '')).strip()
rows = []
for fn in sorted(glob.glob('search/epmc_*.jsonl')):
    lab = os.path.basename(fn)[5:-6]
    for l in open(fn, encoding='utf-8'):
        x = json.loads(l); rows.append(['Europe PMC', lab, f"{x.get('source')}:{x.get('id')}", x.get('doi') or '', x.get('date') or x.get('year') or '', clean(x.get('title'))[:220]])
for fn in sorted(glob.glob('search/pubmed_*.jsonl')):
    lab = os.path.basename(fn)[7:-6]
    for l in open(fn, encoding='utf-8'):
        x = json.loads(l); rows.append(['PubMed', lab, f"PMID:{x.get('pmid')}", x.get('doi') or '', x.get('pubdate') or '', clean(x.get('title'))[:220]])
for fn in sorted(glob.glob('search/openalex_*.jsonl')):
    lab = os.path.basename(fn)[9:-6]
    for l in open(fn, encoding='utf-8'):
        x = json.loads(l); rows.append(['OpenAlex', lab, x.get('id', '').replace('https://openalex.org/', ''), (x.get('doi') or '').replace('https://doi.org/', ''), x.get('publication_date') or '', clean(x.get('title'))[:220]])
for fn in sorted(glob.glob('search/crossref_*.jsonl')):
    lab = os.path.basename(fn)[9:-6]
    for l in open(fn, encoding='utf-8'):
        x = json.loads(l); y = (x.get('issued', {}).get('date-parts') or [[None]])[0]
        rows.append(['Crossref (top-ranked only)', lab, '', x.get('DOI') or '', '-'.join(str(v) for v in y if v), clean((x.get('title') or [''])[0])[:220]])
with open(os.path.join(OUT, 'data', 'search_hits.tsv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter='\t'); w.writerow(['engine', 'query_label', 'record_id', 'doi', 'date', 'title']); w.writerows(rows)
print('hit rows', len(rows))
