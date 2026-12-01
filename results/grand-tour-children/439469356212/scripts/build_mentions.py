#!/usr/bin/env python3
"""Step 3a of case 439469356212: find, in the Explorer entry texts, the words that can signal accompanying
relatives and children; build the sampling frame (one unit = one distinct entry text).

Input : entries_latest.jsonl  (latest revision of each entry, reduced from dump/grandtour/entries.bson of
        github.com/cestastanford/grandtour at commit 47ad321578eaf50298f982abbd4fe1c5756c2017)
Output: mention_hits.csv    one row per matched term: entry id, field, character offsets, term, group
        mention_frame.csv   one row per entry: stratum, number of hits per group, duplicate-text group
        mention_frame_summary.json
No entry text is written to any output.

Usage : python build_mentions.py <entries_latest.jsonl> <output dir>
"""
import csv, json, re, sys, os, collections

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
FIELDS = ['narrative', 'tours', 'biography']        # 'notes' (source footnotes) deliberately not searched

NUMWORD = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
           'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17,
           'eighteen': 18, 'nineteen': 19, 'twenty': 20}
NW = '|'.join(sorted(NUMWORD, key=len, reverse=True))
TENS = 'twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety'

PATTERNS = collections.OrderedDict([
    # words that name a child as such
    ('child', r'\b(?:child(?:ren)?|infants?|bab(?:y|ies)|new-?born|boys?|girls?|schoolboys?|schoolgirls?|toddlers?)\b'),
    # a stated age
    ('age', r'\b(?:aged|age of|age)\s+(?:about\s+|only\s+|just\s+|c\.\s*)?(?P<n1>\d{1,2}|(?:%s)(?:-(?:%s))?|%s)\b'
            r'|\b(?P<n2>\d{1,2}|%s)[- ]years?[- ]old\b'
            r'|\b(?P<n3>\d{1,2}|%s)\s+years\s+of\s+age\b'
            r'|\bin\s+(?:his|her)\s+(?P<n4>\d{1,2})(?:st|nd|rd|th)\s+year\b' % (TENS, NW, NW, NW, NW)),
    ('family', r'\bfamil(?:y|ies)\b'),
    ('son_daughter', r'\b(?:sons?|daughters?)\b(?!-in-law)'),
    ('other_kin', r'\b(?:nephews?|nieces?|grand-?(?:sons?|daughters?|child(?:ren)?)|step-?(?:sons?|daughters?|child(?:ren)?)'
                  r'|god-?(?:sons?|daughters?|child(?:ren)?)|wards?|orphans?|twins?)\b'),
    ('birth', r'\b(?:born|birth|gave\s+birth|pregnan(?:t|cy)|bapti[sz]ed|christened|confinement|lying-in)\b'),
    ('sibling', r'\b(?:brothers?|sisters?)\b(?!-in-law)'),
    ('pupil', r'\b(?:pupils?|governess(?:es)?|nurse(?:maid)?s?|nursery)\b|\bMaster\s+(?!of\b)[A-Z]'),
])
RX = {k: re.compile(v, re.I if k != 'pupil' else 0) for k, v in PATTERNS.items()}
RX['pupil'] = re.compile(r'\b(?:[Pp]upils?|[Gg]overness(?:es)?|[Nn]urse(?:maid)?s?|[Nn]ursery)\b|\bMaster\s+(?!of\b)[A-Z]')


def parsed_age(m):
    for g in ('n1', 'n2', 'n3', 'n4'):
        v = m.groupdict().get(g)
        if v:
            v = v.lower()
            if v.isdigit():
                return int(v)
            if v in NUMWORD:
                return NUMWORD[v]
            return 99          # a tens word (twenty ... ninety), i.e. an adult age
    return None


entries = [json.loads(l) for l in open(SRC, encoding='utf-8')]
seen = {}
hits_rows = []
frame = []
for e in entries:
    eid = e['id']
    texts = {f: (e.get(f) or '') for f in FIELDS}
    has_text = any(t.strip() for t in texts.values())
    key = texts['narrative'].strip()
    dup_of = ''
    if key:
        if key in seen:
            dup_of = seen[key]
        else:
            seen[key] = eid
    counts = collections.Counter()
    young_age = False
    for f in FIELDS:
        t = texts[f]
        for g, rx in RX.items():
            for m in rx.finditer(t):
                term = m.group(0)
                grp = g
                # a capitalised kin word in mid-sentence is a surname or a title of a work (Child, Ward, Boys,
                # 'Madonna and Child'), not a relative: skip it
                if g in ('child', 'other_kin', 'birth') and term[0].isupper():
                    before = t[:m.start()].rstrip()
                    if before and before[-1] not in '.!?;:(["\u2018\u201c\'':
                        continue
                if g == 'age':
                    a = parsed_age(m)
                    grp = 'age_under21' if (a is not None and a < 21) else 'age_21plus'
                counts[grp] += 1
                hits_rows.append({'entry_id': eid, 'field': f, 'char_start': m.start(), 'char_end': m.end(),
                                  'term': re.sub(r'\s+', ' ', term).lower() if g != 'pupil' else re.sub(r'\s+', ' ', term),
                                  'group': grp, 'duplicate_text_of': dup_of})
    if counts['child']:
        s = 'S1 child word'
    elif counts['age_under21']:
        s = 'S2 stated age under 21'
    elif counts['family']:
        s = 'S3 family'
    elif counts['son_daughter']:
        s = 'S4 son or daughter'
    elif counts['other_kin']:
        s = 'S5 other kin'
    elif counts['birth']:
        s = 'S6 birth word'
    elif counts['sibling']:
        s = 'S7 brother or sister'
    elif counts['pupil']:
        s = 'S8 pupil, governess, nurse, Master'
    else:
        s = 'S0 none' if has_text else 'S0 no text'
    frame.append({'entry_id': eid, 'stratum': s, 'duplicate_text_of': dup_of,
                  'entry_origin': (e.get('origin') or {}).get('entryOrigin', ''),
                  'chars_searched': sum(len(t) for t in texts.values()),
                  **{'hits_' + g: counts[g] for g in ['child', 'age_under21', 'age_21plus', 'family', 'son_daughter',
                                                    'other_kin', 'birth', 'sibling', 'pupil']}})

with open(os.path.join(OUT, 'mention_hits.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['entry_id', 'field', 'char_start', 'char_end', 'term', 'group', 'duplicate_text_of'],
                       lineterminator='\n')
    w.writeheader(); w.writerows(hits_rows)
with open(os.path.join(OUT, 'mention_frame.csv'), 'w', encoding='utf-8', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(frame[0].keys()), lineterminator='\n')
    w.writeheader(); w.writerows(frame)

uniq = [r for r in frame if not r['duplicate_text_of']]
summ = collections.OrderedDict()
summ['entries'] = len(frame)
summ['entries_with_any_text_searched'] = sum(1 for r in frame if r['chars_searched'] > 0)
summ['entries_with_narrative'] = sum(1 for e in entries if (e.get('narrative') or '').strip())
summ['entries_whose_narrative_duplicates_an_earlier_entry'] = sum(1 for r in frame if r['duplicate_text_of'])
summ['characters_searched'] = {f: sum(len(e.get(f) or '') for e in entries) for f in FIELDS}
summ['strata_units_after_removing_duplicate_texts'] = dict(sorted(collections.Counter(r['stratum'] for r in uniq).items()))
hu = [h for h in hits_rows if not h['duplicate_text_of']]
summ['hits_all'] = len(hits_rows)
summ['hits_after_removing_duplicate_texts'] = len(hu)
summ['hits_by_group_after_removing_duplicate_texts'] = dict(collections.Counter(h['group'] for h in hu).most_common())
summ['hits_by_field_after_removing_duplicate_texts'] = dict(collections.Counter(h['field'] for h in hu).most_common())
core = ('child', 'age_under21', 'family', 'son_daughter', 'other_kin', 'birth')
summ['core_hits_after_removing_duplicate_texts'] = sum(1 for h in hu if h['group'] in core)
summ['entries_with_core_hit_after_removing_duplicate_texts'] = len({h['entry_id'] for h in hu if h['group'] in core})
terms = collections.Counter(h['term'] for h in hu if h['group'] in core)
summ['most_frequent_core_terms'] = dict(terms.most_common(40))
with open(os.path.join(OUT, 'mention_frame_summary.json'), 'w', encoding='utf-8') as f:
    json.dump(summ, f, indent=1, ensure_ascii=False)
print(json.dumps(summ, indent=1, ensure_ascii=False))
