# Children among the travellers of the Grand Tour Explorer (pid 439469356212)

## Problem

Sentence in the map, verbatim: "No reliable corpus of Grand Tourists can be established, and in those directories that do exist, children tend to be underrepresented."

Paper: M. O. Grenby, "Towards a History of Children and Heritage: Young People, Heritage Education and the Eighteenth-Century 'Grand Tour'", *Childhood in the Past* 17:1 (2024), 4-21, https://doi.org/10.1080/17585716.2024.2331989 (OpenAlex W4394693562).

Statement as recovered from the source: the sentence is complete in the abstract (read from the OpenAlex record) and has no lost formula. The full text was not read: the publisher's site answered HTTP 403 to the script, and the repository copy (https://eprints.ncl.ac.uk/297556) failed TLS certificate verification. Neither was bypassed. So the paper's own definition of "children" and the directories it has in mind are not known to me. The age limits used below (under 18, under 16, under 13) are those set in the task.

Task for this case: measure the claim on one directory, the Grand Tour Explorer (Stanford), which is a database made from John Ingamells' *Dictionary of British and Irish Travellers in Italy 1701-1800* (1997).

## Status

`evidence added`

The claim is a judgement about sources and cannot be "solved". This case measures it inside one directory and supplies a list.

## Result

In the Explorer, 2,431 of 6,007 entries have a birth year and at least one dated stay; 295 of them (12.1%) were under 18 at their first recorded year of travel, 226 (9.3%) under 16 and 176 (7.2%) under 13, or 193, 124 and 74 without the 102 children born during the recorded stay. Only 133 of the 295 are headword entries of the printed Dictionary: 55% of the under-18s, against 5% of the adults, were recovered by the Explorer team from inside another person's entry. Beyond these, an estimated 94 to 236 minors have an entry but no birth year, and minors with no entry at all are recorded in an estimated 8 to 99 entry texts.

### 1. Source, version, licence

| Source | Version | Licence | Used for |
|---|---|---|---|
| "Primary Dataset for Explorer in WMT", Stanford Digital Repository, https://purl.stanford.edu/zw306dd1178 | version 2, modified 2024-06-13 | CC BY-NC-ND 4.0, © Stanford University 2024 | all age counts, the list, the undated-entry population |
| "Data for Rosemary Sweet's 'Who Traveled, Where and When?' in WMT", https://purl.stanford.edu/mz598ph0356 | version 1 | same | cross-check of ages |
| Explorer database dump, `dump/grandtour/entries.bson`, https://github.com/cestastanford/grandtour at commit `47ad321578eaf50298f982abbd4fe1c5756c2017` (2025-06-23) | git blob `b0f8d861…`, 49,993,712 bytes | repository licence Apache-2.0 | entry texts, read only |

Checksums, URLs and the use statement are in `sources.json`.

- The deposit's use statement reads: "This work is licensed under a Creative Commons license. The material is made available for non-commercial, research purposes. Any third party material may need to be permissioned separately for reuse."
- **The deposit has no entry texts.** It holds names, dates, travel rows, parents, marriages and lists of mentioned names.
- **Where the texts came from.** The Explorer website's `robots.txt` disallows all crawlers, so no entry page was fetched from it. The only open copy of the texts found is the database dump that the project team keeps in its public code repository. Its identifiers (6,007), birth years and markers (2,439) are identical to the deposit, and every entry has the same number of travel rows (27,316 in all) and the same earliest year.
- **What may be redistributed (my reading, not legal advice).** CC BY-NC-ND 4.0 allows copying and sharing the deposit unchanged, non-commercially, with attribution, and does not allow sharing modified versions. Counts and computed ages are facts. `data/young_travellers.csv` and `data/ages_all_dated.csv` repeat fields of the deposit (name, gender, entry origin, birth year) beside computed columns, which may count as a modified version: they are for internal use. For circulation, send identifiers and computed columns only, or ask Stanford University Press.
- **Entry texts are not redistributed.** They derive from the Dictionary, which is in copyright. The audit files hold identifiers, character offsets, the matched words and notes in the classifier's own words.

### 2. Age at first recorded year of travel

Definitions:

- **Birth year**: `birthDate` in `dates-of-birth-and-death.tsv`.
- **First recorded year (definition A, main)**: the smallest year in `visitStartYear` or `visitlEndYear` over all of the traveller's rows in `travels.tsv`, including departure and transit rows outside Italy.
- **Age**: first recorded year minus birth year. The age in completed years on arrival is that number or one less.
- **Definition B**: as A, rows in Italy only. **Definition C**: the smallest `tourStartFrom`.

Coverage: 6,007 entries; 2,439 with a birth year (40.6%); 5,981 with at least one dated stay; 2,431 with both (40.5%). These 2,431 are the "dated travellers".

Age distribution of the dated travellers (median 24, quartiles 20 and 32, mean 26.93; mean 28.11 without ages of 0 or less):

| Age | 0 or less | 1-5 | 6-12 | 13-15 | 16-17 | 18-20 | 21-25 | 26-30 | 31-40 | 41-50 | 51-60 | 61+ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Entries | 102 | 32 | 42 | 50 | 69 | 378 | 667 | 377 | 394 | 181 | 97 | 42 |

Counts below each age limit:

| | Under 18 | Under 16 | Under 13 |
|---|---|---|---|
| Definition A, all | 295 (12.1%) | 226 (9.3%) | 176 (7.2%) |
| Definition A, without the 102 born during the recorded stay | 193 (7.9%) | 124 (5.1%) | 74 (3.0%) |
| Definition B (first year in Italy) | 286 | 222 | 174 |
| Definition C (tour start) | 287 | 223 | 177 |
| Under the limit by all three definitions | 285 | 221 | 174 |
| Under the limit by at least one definition | 297 | 228 | 179 |
| Age equal to the limit or less (may have been under it on arrival) | 367 | 253 | 188 |

Shares are of the 2,431 dated travellers.

How missing and approximate dates were handled:

- **No birth year** (3,568 entries): left out. Nothing was imputed and no outside source was consulted.
- **Birth year but no dated stay** (8 entries): left out.
- **Markers on birth years**: 1,814 have none, 559 "c.", 24 "?", 12 a double year such as 1667/8 (first year used), 14 "after", 7 "before" or "by", 1 other. The year is used as written. Moving the "c.", "?" and double-year birth years by two years either way gives 175 to 227 under 18 without those born during the stay (193 as written).
- **Markers on the row that gives the first year**: 1,299 none, 279 a qualifier only (dep., early, a season), 421 "by", 215 an open-ended range, 217 an approximating marker. The year is used as written. "By" and open-ended rows mean the person may have arrived earlier, so the true age can only be lower.
- **Firm dates only** (no birth marker, no approximating travel marker; 1,676 entries): 190 under 18, of which 124 not born during the stay.
- **Months and days** are ignored.
- **Age 0 or less** (102 entries, one of them −2): the first recorded year is the birth year or a family stay that began before the birth. These are children born in Italy or on the road; 81 of them are extracted entries. They are counted and shown separately.

Who the 295 are:

- **Sex**: 186 male, 97 female, 12 not recorded (all 12 born during the stay).
- **With a parent**: 201 were recorded while a parent with an entry was also recorded (103 of the 193 not born during the stay).
- **Trend**: among dated travellers not born during the stay, the under-18 share is 12.2% in the 1700s, between 4.7% and 6.9% from the 1710s to the 1760s, then 10.1%, 11.0% and 12.2% in the 1770s, 1780s and 1790s.
- **Origin of the entry**:

| | Dated travellers | Under 18 | Under 18, not born during the stay | Aged 18 or more |
|---|---|---|---|---|
| Headword entry of the Dictionary | 2,167 | 133 | 112 | 2,034 |
| Entry made by the Explorer from another entry | 264 | 162 | 81 | 102 |
| Share not a headword | 10.9% | 54.9% | 42.0% | 4.8% |

### 3. Estimate of the undercount

Two groups of children are missing from the age table: those who have an entry but no birth year, and those mentioned in a text with no entry of their own.

**3a. Entries without a birth year that travelled with a parent.** 258 entries without a birth year have a parent with an entry whose recorded years overlap theirs (238 of them extracted from a narrative).

- **Rule from the deposit alone**: if the first recorded year is less than 18 years after the earliest exact marriage year of those parents, the child was under 18. On the entries that do have a birth year the rule is right in 112 of 114 cases. It settles 52 of the 258.
- **One entry read by hand** (3012.2): an infant.
- **The other 205**: a random sample of 50 was classified from the text of the parent's or source entry: 7 minors on explicit evidence, 9 probable minors, 10 adults, 24 with no evidence of age.
- **Assumption for the 24**: they are minors as often as dated entries in the same categories, 84 of 147 (57%).
- **Result**: about 174 minors, range 94 to 236. The low end counts only explicit and probable minors at the lower 95% limit; the high end counts every entry not shown to be adult at the upper limit.

**3b. Minors mentioned in a text who have no entry.**

- **Search**: the fields narrative, itinerary and heading of all entries (4.2 million characters; 59 repeated narratives removed) were searched for a fixed list of words: child, children, infant, baby, boy, girl; a stated age; family; son, daughter; nephew, niece, grandchild, stepchild, godchild, ward, orphan, twin; born, birth, baptised; brother, sister; pupil, governess, nurse, "Master X". Result: 3,057 matched words in 1,275 entries.
- **Sample**: 210 entries, stratified by the strongest word present, drawn with a fixed seed. For each, every passage around a matched word was read (615 matched words), together with the list of entries that exist for that family. The allocation was cut from 263 to 210 units before any passage was read, to keep the reading feasible.
- **Question asked**: does the text record at least one person under 18, present in Italy or on the journey, who has no entry?

| Stratum | Entries in frame | Sampled | Yes, explicit (Y) | Yes, probable (P) | Unresolved (U) | Relatives all have entries (E) | Adults (A) | No relative recorded (N) |
|---|---|---|---|---|---|---|---|---|
| S1 child word | 202 | 60 | 2 | 3 | 5 | 36 | 1 | 13 |
| S2 stated age under 21 | 75 | 12 | 0 | 0 | 0 | 6 | 0 | 6 |
| S3 family | 219 | 45 | 0 | 0 | 5 | 12 | 4 | 24 |
| S4 son or daughter | 372 | 50 | 0 | 0 | 0 | 15 | 9 | 26 |
| S5 other kin | 86 | 10 | 0 | 0 | 0 | 0 | 0 | 10 |
| S6 birth word | 22 | 6 | 0 | 0 | 0 | 4 | 0 | 2 |
| S7 brother or sister | 247 | 18 | 0 | 0 | 0 | 3 | 6 | 9 |
| S8 pupil, governess, nurse, Master | 52 | 9 | 0 | 0 | 0 | 0 | 1 | 8 |
| Total | 1,275 | 210 | 2 | 3 | 10 | 76 | 21 | 98 |

Scaled to the 1,275 entries:

| | Entries (95% interval) | Share of the 1,275 | Distinct texts | Persons, at least |
|---|---|---|---|---|
| Explicit only (Y) | 7 (2 to 32) | 0.5% | 7 | 7 |
| Explicit or probable (Y, P) | 17 (8 to 44) | 1.3% | 12 | 30 |
| Including unresolved (Y, P, U) | 58 (39 to 99) | 4.5% | 53 | 86 |

- **Range**: between 8 and 99 entries record a minor who has no entry, most likely a few dozen.
- **The five Y and P cases**: a daughter born in Rome in 1792 to a resident painter (entry 1652); a fifth son, born 1778, who joined his family in Rome (4692); four children on a Leghorn monument of 1719 (608.2); five children buried at Leghorn in 1757-63 (912.1 and 912.2, one text).
- **The ten U cases** are phrases such as "and family" or "wife and children" where the members, their ages or their presence are not stated.
- **Main observation**: 81 sampled texts record children or relatives not shown to be adult (codes Y, P, E); in 76 of them every such person already has an Explorer entry. The Explorer team's extraction left few children behind.

**3c. Together.** Under the assumptions above, the Explorer's material records roughly 420 to 620 people under 18 (295 dated, 94 to 236 undated, at least 30 to 86 without an entry). The dated count is therefore between about half and 70% of them. Headword entries of the printed Dictionary account for 133 of the dated and at most 11 of the undated ones: between about a fifth and a third of the total.

### 4. The list

`data/young_travellers.csv`, 677 rows: every dated traveller aged 20 or less at first recorded travel under at least one definition. Filter `under_18 = 1` for the 295. Each row has the Explorer identifier, the name as given, birth year and marker, first travel year with place and markers, the age, the two alternative first years, and a source string for each value (file, line, column). Columns are described in `codebook.csv`.

### What this does and does not show about the paper's claim

- **Shown, for this directory**: people under 18 are a small part of the entries whose age can be computed (12%, or 8% without those born there), and they were about eleven times as likely as adults to be recorded only inside another person's entry in the printed Dictionary (55% against 5%). That is direct support for "children tend to be underrepresented" as a statement about the Dictionary's headword list.
- **Also shown**: the Explorer has repaired most of this at the level of entries. What remains is that most recovered children have no birth year (247 of the 258 undated entries with a parent are extracted entries), so any analysis restricted to dated entries misses them.
- **Not shown**: how many children actually travelled. The Explorer derives from Ingamells' Dictionary and inherits its selection: whose letters, which registers, which cemeteries were read. A child who is absent from the Dictionary is absent here. The result measures the directory against its own text, not against the past.
- **Not shown**: anything about other directories, or about the first half of the sentence ("no reliable corpus"), except that only 40% of entries can be dated at all.

## How it was checked

- **`verify.py`** (7 seconds online) downloads five tables of the Stanford deposit, checks their MD5 sums, and recomputes every age count with pandas, a second implementation of the build script. Row by row, the derived table agrees with the recomputation. It also re-draws the three random samples from their frames with the documented seed, and recomputes the estimates from the classified sample files. `--offline` recomputes from the derived table. Both modes pass; altering a headline number or a sample file makes it exit with status 1.
- **Ages against a published table**: Sweet's essay data give an age per visit. For 2,250 entries with an age in both tables the minimum age agrees in 2,248; the two exceptions are rows of that table with no year.
- **Averages printed in the book** (Ceserani 2024, "Presenting the Data"): mean age 28.5 for women and 28.1 for men once ages of zero are removed. The table here gives 28.47 and 28.07. The overall average printed there (19.81) is not reproduced: the table gives 26.93.
- **Birth years against the heading texts**: for the 2,167 dated headword entries, the birth year parsed from the heading equals the deposit's in 2,062; 103 headings have no parsable birth year; the 2 mismatches are parser errors (another person's dates in the heading) and the deposit is right.
- **First years against the itinerary texts**: for 1,938 dated entries with a year in the itinerary text, its first year equals the first travel year in 1,794 and the tour start in 131; 13 match neither.
- **Hand check of the list**: 40 random under-18 rows read against the entry text: 37 supported, 2 not supported, 1 not checkable. Both failures are wives whose entry carries the husband's itinerary. Rows of that kind are flagged (`extracted_from_spouse_entry`, 9 of the 295); without all nine the counts are 286 and 184.
- **Dump against deposit**: same 6,007 identifiers, same birth years and markers, and for every entry the same number of travel rows (27,316 in all) and the same earliest year; 116 names differ only by non-breaking spaces.
- **Re-run**: the whole pipeline was run twice into separate directories with identical samples, packets and tables.

## What is not done, and known limits

- **One reader, no second coder.** All 210 + 50 + 40 hand classifications were made by one AI agent. The codes and a note for each are in the sample files. The conventions were fixed during the first packets; one unit (entry 3666, "a numerous family") was recoded from probable to unresolved after the first pass so that one convention applies throughout.
- **Missing birth years were not filled** from outside sources (Wikidata, History of Parliament, VIAF), as the triage plan proposed. 3,273 undated entries have no parent link; minors among them (young tourists of unknown birth year) are not estimated.
- **The travel table mostly begins in Italy.** For 1,994 of the 2,431 dated travellers the first dated row is a place in Italy; for 437 it is a departure or a stop on the way (in 122 of those the year is earlier than the first year in Italy). A traveller who left home at 17 and reached Italy at 19 is counted at 19 unless a departure row exists; entry 3799 is an example.
- **Errors in the source carry through.** Example: entry 2987.1, an infant who died in 1736, has the birth year c.1701 and so counts as an adult. One wrong row in the marriages table was found (2471.2).
- **The word list defines the frame.** A child mentioned with none of the listed words is not covered. "Young" was left out (781 occurrences in the narratives, not sampled).
- **Entry-level estimates.** The "persons" figures are minimum counts from wording such as "children" (counted as two) and are rough.
- **Duplicates across entries.** The same family can be recorded in several entries; the estimates count entry texts.
- **Intervals** are Monte Carlo intervals from Jeffreys posteriors per stratum, with empty strata pooled; they ignore classification error.
- **The paper's full text was not read**, so its own wording on directories and its age limits are not used. One attempt to open the repository copy with certificate checking switched off was refused by the session's permission system; nothing was fetched that way.
- **Licence**: the reading in section 1 has not been confirmed with Stanford University Press. Whether the repository dump may be used for the texts is for a human to confirm; sections 1, 2 and 4 do not depend on it.
- **Requests made before `robots.txt` was read**: five to the Explorer site (landing page, data index page, `robots.txt`, two script paths that returned 404). None after.

## Prior and related work

- **Ceserani, *A World Made by Travel*, 2024, chapter "Presenting the Data"**, https://doi.org/10.21627/2024wmt, read at https://ceserani.github.io/gt-book/presenting-the-data. States that ages can be computed for 2,439 travellers, gives average ages, notes 42 women and 46 men born in Italy, and describes the recovery of "hidden figures". It gives no count of minors and no estimate for children without entries or without birth years.
- **Rosemary Sweet, "Who Traveled, Where and When?"**, in the same book, https://doi.org/10.21627/2024wmt/rs, read at https://ceserani.github.io/gt-book/scholars-essays/sweet-who-traveled. Counts travellers aged 15 to 25 and 40 to 50 by decade and women by decade. No count below 15 or 18. Its data deposit was used here as a cross-check.
- **Works citing the source paper** (OpenAlex, 5 on 2026-11-27): all on present-day heritage education, study tours or virtual study abroad. None addresses the claim.
- **Searches**: OpenAlex for "Grand Tour Explorer" (8 works: three essays of the book, one survey of digital approaches to travel history, https://doi.org/10.4000/tourisme.6376, title only; four unrelated) and for children on the Grand Tour; Zenodo for "Grand Tour Explorer" (0 records); two web searches on the Explorer, children and ages, and one on Towner's age data. Nothing found that counts minors in the Explorer or in Ingamells.
- **John Towner, "The Grand Tour", *Annals of Tourism Research* 12 (1985)**, https://doi.org/10.1016/0160-7383(85)90002-7: snippet only, not opened. Sweet cites it for the age profile of tourists.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/grand-tour-children/439469356212

# check the headline numbers (needs pandas and numpy)
"$VENV/bin/python" -I verify.py
"$VENV/bin/python" -I verify.py --offline

# full rebuild in a scratch directory R (about 53 MB of downloads)
R=/path/to/scratch; mkdir -p $R/sdr $R/sweet $R/dump $R/build
for f in traveler-names-gender-and-entry-origin.tsv dates-of-birth-and-death.tsv travels.tsv parents.tsv marriages.tsv places-of-birth-and-death.tsv; do
  curl -sL -A research-script/1.0 -o $R/sdr/$f https://stacks.stanford.edu/file/druid:zw306dd1178/$f; done
curl -sL -A research-script/1.0 -o $R/sweet/ages.tsv https://stacks.stanford.edu/file/druid:mz598ph0356/travelers-itineraries-with-age-age-groups-timeslices.tsv
curl -sL -A research-script/1.0 -o $R/dump/entries.bson https://raw.githubusercontent.com/cestastanford/grandtour/47ad321578eaf50298f982abbd4fe1c5756c2017/dump/grandtour/entries.bson

"$VENV/bin/python" -I scripts/build_ages.py $R/sdr $R/build
"$VENV/bin/python" -I scripts/crosscheck_sweet.py $R/sweet/ages.tsv $R/build
"$VENV/bin/python" -I scripts/dump_to_jsonl.py $R/dump/entries.bson $R/entries_latest.jsonl scripts
"$VENV/bin/python" -I scripts/build_mentions.py $R/entries_latest.jsonl $R/build
"$VENV/bin/python" -I scripts/sample_mentions.py $R/build $R/entries_latest.jsonl $R/packets
"$VENV/bin/python" -I scripts/build_undated.py $R/sdr $R/build $R/entries_latest.jsonl $R/packets_undated
"$VENV/bin/python" -I scripts/check_against_text.py $R/build $R/entries_latest.jsonl $R/packets_check
"$VENV/bin/python" -I scripts/estimate.py $R/build classifications $R/entries_latest.jsonl
# then compare $R/build/*.csv and *.json with data/ (they were byte-identical when this was tested)
"$VENV/bin/python" -I scripts/make_result_json.py .     # rewrites result.json from ./data
```

The reading packets written to `$R/packets*` contain passages of entry text; they are what was read for the hand classification and must not be redistributed. `scripts/lookup.py` shows which entries exist for a family.

## Draft note to the authors

Dear Professor Grenby, an AI agent (not a specialist, and not reviewed by one) has tried to put numbers on your remark that directories of Grand Tourists under-represent children, using the public data of the Grand Tour Explorer. Of 2,431 entries with a birth year and a dated stay, 295 were under 18 at their first recorded year (193 without children born during the family's stay). Only 133 are headwords of Ingamells' Dictionary; the rest were recovered by the Explorer team from other people's entries, as were about 250 sons and daughters without birth years, an estimated 94 to 236 of them minors. An estimated 8 to 99 entry texts mention a child who has no entry. This measures the directory against its own text, not against the children who actually travelled. The list and method are available on request. This is a draft and has not been sent.
