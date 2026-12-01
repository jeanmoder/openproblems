# Experimental germline mutation rates in amphibians, reptiles and fishes: the gap in 2023 and on 27 November 2026

Case 438125192509. Produced by an AI agent on 2026-11-27. Not reviewed by a specialist. Nobody was contacted.

## Problem

**Sentence in the map (verbatim).** "Even among charismatic megafauna, experimental mutation rate estimates remain unknown for amphibia and scarce for reptiles and fish."

**Paper.** Wang Y, Obbard DJ (2023). Experimental estimates of germline mutation rate in eukaryotes: a phylogenetic meta-analysis. *Evolution Letters* 7(4): 216-226. doi:10.1093/evlett/qrad027 (OpenAlex W4381251925; full text PMC10355183).

**Statement as recovered from the source.** The sentence is the last sentence of the abstract and lost nothing in extraction. The Discussion repeats it: "Even for vertebrates—and despite the recent large study by Bergeron et al. (2023) who examined 68 species—data are still scarce for reptiles and entirely lacking for amphibians."

**Definitions, from the paper.** The paper compiles "published eukaryotic single-nucleotide mutation (SNM) and insertion–deletion (indel) mutation rate estimates that use direct sequencing of multiple generations, through either MA or PO comparisons", that is, mutation-accumulation lines (MA) or parent-offspring sequencing (PO). It left out "20 studies that used phylogenetic approaches to infer mutation rates, 14 studies that used phenotypic markers, and 2 other studies that used recombination landscape or the site frequency spectrum". Its search ran in Web of Science "up to 21 September 2022", and one later study was added by hand: Bergeron et al. 2023, which sequenced "151 parent–offspring trios from 68 species of mammals, fishes, birds and reptiles".

**What this report does.** The sentence describes a gap in data. This report counts the gap in the paper's own dataset, updates the three groups to 27 November 2026 with every value quoted from its source, and says whether the sentence still holds.

## Status

`evidence added`

The gap can only be closed by sequencing families, and nobody has done that for an amphibian. The dataset update that the triage plan proposed already exists: the authors keep their database current on GitHub (last change 2026-10-16). What this report adds is a table for the three groups in which each number is tied to a quotation, a documented search up to 27 November 2026, and three points for the authors (section 5): a mislabelled entry, a sentence that does not match the repository, and one preprint to consider.

## Result

**Headline.** As of 27 November 2026 there is still no trio, pedigree or mutation-accumulation estimate of the per-site germline mutation rate for any amphibian. Non-avian reptiles stand exactly where they stood in the paper: {{reptile_species}} species, all from one study, {{reptile_trios}} trios in total. Fishes went from {{fish_species_specific_in_paper_set}} to {{fish_species_specific}} species with their own whole-genome pedigree estimate ({{fish_species_specific_actinopterygii}} ray-finned fishes and {{fish_species_specific_chondrichthyes}} shark).

### 1. The gap as of the paper

Counts from the authors' own file, `mutation_rate_literature_updating3.xlsx` at commit `68e8031` of github.com/Yiguan/mutation_literature (the file was committed on 2023-06-19, the day the paper appeared). With the filter of their analysis script (method MA or PO; three late additions removed) the file gives {{seed_studies}} studies and {{seed_species}} species, the totals printed in the paper.

{{seed_table}}

"Single-nucleotide estimates" are rows with a single-nucleotide rate per site per generation. "Species labels" are the names as written in the file.

- Amphibians: {{seed_amphibia_estimates}} estimates. No species in any part of the file resolves to class Amphibia in NCBI Taxonomy.
- Reptiles: {{seed_reptilia_estimates}} estimates for {{seed_reptilia_species_labels}} species, all from Bergeron et al. 2023.
- Fishes: {{seed_actinopterygii_estimates}} estimates under {{seed_actinopterygii_species_labels}} labels from {{seed_actinopterygii_studies}} studies; {{seed_actinopterygii_estimates_from_bergeron}} of them come from Bergeron et al. 2023. The other three are Atlantic herring and two cichlid entries that share the label "Amphilophus" (section 5). No cartilaginous fish.
- The file also held {{seed_fish_studies_in_file_not_analysed}} fish preprints that the script removed before analysis (nine-spined stickleback; guppy, entered without a rate). Both were published later in 2023 and are rows F13 and F14 below.
- Read against the sources, the fish entries of 2023 amount to {{fish_species_specific_in_paper_set}} species with their own whole-genome estimate, one pooled estimate for three Lake Malawi cichlids, and one estimate from reduced-representation sequencing of a Midas cichlid cross.

### 2. The update to 27 November 2026

`estimates.csv` has {{update_rows}} rows from {{update_distinct_dois}} sources: {{amphibian_rows}} for amphibians, {{reptile_rows}} for reptiles, {{fish_rows}} for fishes. Rates and intervals below are in units of 10^-9 per site per generation. The file also gives the method, generation time, per-year rate where the source reports one, the quotation, and where each source was opened.

{{update_table}}

How to read the table:

- Rows R01 to R06 and F05 to F12 are Bergeron et al. 2023. That paper tabulates a rate for every trio but not a species value, so the species rate here is the mean of the per-trio rates in its Supplementary Table 2. These means reproduce the class averages printed in the paper's text: {{bergeron_fish_mean_of_species_means_e9}} for the eight fishes and {{bergeron_reptile_mean_of_species_means_e9}} for the six reptiles.
- F01 comes from double-digest RAD sequencing of a cross, not from whole genomes. It is {{rad_estimate_over_highest_wgs_fish_estimate}} times the highest whole-genome fish estimate, and Malinsky et al. 2018 wrote that it came "from relatively low depth RADseq data that may have made accurate verification more difficult". It is kept because the seed dataset counts it; it is left out of section 4.
- F03 is one pooled value for three species, one trio each.
- F15: the study exists, but its published rate is not in the abstract and the full text answered HTTP 403. The authors' database lists 2.90e-9 for it. The rate cell is left empty on purpose.
- F18 is marked borderline because it counts mutations in autozygous segments and has no sequenced trio. The seed dataset files human studies of that kind under "PO", so by the seed's own convention it would count. It is a preprint read from its abstract only.
- F19 is a preprint on a species that already has an estimate; only the range across eight populations is in the abstract.

### 3. Does the sentence still hold?

**Amphibians: yes. No experimental estimate was found.**

- The search log has {{search_queries_logged}} queries: Europe PMC (which includes PubMed and preprint servers), PubMed, OpenAlex, Crossref and web search. None returned a pedigree, trio or mutation-accumulation study of an amphibian. Two sweeps without any taxon word (mutation-rate papers from June 2022 to 27 November 2026) were screened by title for the same purpose, after dropping titles with obvious non-target words such as human, mouse or yeast. None of the {{citing_works_union}} works that cite the seed paper ({{citing_works_seed}}) or Bergeron et al. 2023 ({{citing_works_bergeron}}) is such a study.
- Three later compilations contain no amphibian: the authors' own file of October 2026 ({{authors2026_studies}} studies, {{authors2026_species_labels}} species labels, none in class Amphibia); the literature table of Wang et al. 2026 ({{wang2026_tableS1_rows}} pedigree estimates: {{wang2026_tableS1_reptile_rows}} reptile rows, {{wang2026_tableS1_fish_rows}} fish rows, {{wang2026_tableS1_amphibian_rows}} amphibian rows); and Lewin & Eyre-Walker 2025, who repeated the seed paper's Web of Science search up to 15 April 2024 and whose nine taxonomic groups include 6 reptiles and 12 fishes and no amphibian group.
- People who need the number say it is missing. O'Connell et al., in a paper published in January 2026, write: "Because mutation rate (per site, per generation) is unknown in amphibians, we used the mean rate for fishes of 5.97e‐09 (Bergeron et al. 2023)." (doi:10.1002/ece3.72805)
- The practical cost is visible. {{amphibian_papers_opened}} amphibian genomics papers from 2023 to 2026 were opened to see which rate they assume. The {{amphibian_papers_with_per_generation_value}} that state a per-generation value use numbers from {{amphibian_assumed_rate_min_e9}} to {{amphibian_assumed_rate_max_e9}} (10^-9 per site per generation), a {{amphibian_assumed_rate_max_over_min}}-fold spread, all borrowed from substitution rates or from other animals (`data/amphibian_papers_assumed_rates.csv`).
- One qualification. Pedigree-based mutation rates of microsatellite loci do exist for an amphibian: Bulut et al. 2009 genotyped captive-bred tiger salamanders and wrote that their "data on 7,906 allele transfers provide the first direct estimates of MMRs in amphibians" (doi:10.1007/s10709-008-9341-z). Those are rates per locus, not per nucleotide site, and the seed paper does not compile that kind of estimate.

**Reptiles: still scarce, and unchanged.**

- {{reptile_species}} species, {{reptile_studies}} study, {{reptile_trios}} trios, {{reptile_mutations}} mutations: {{reptile_squamata_species}} squamates (three geckos, one agamid lizard, one snake) and {{reptile_testudines_species}} turtle. Species added since the paper: {{reptile_species_new_since_paper}}.
- {{reptile_single_trio_species}} of the six rest on a single trio ({{reptile_single_trio_list}}).
- No crocodilian and no tuatara. No reptile estimate from a second laboratory or pipeline.

**Fishes: better covered than in 2023, still thin.**

- {{fish_species_specific}} species now have their own whole-genome pedigree estimate, from {{fish_direct_studies}} studies: {{fish_species_specific_actinopterygii}} teleosts and {{fish_species_specific_chondrichthyes}} shark. The teleosts fall in {{teleost_named_orders}} orders of NCBI Taxonomy, with {{teleost_species_without_ncbi_order}} species unplaced. In the paper's analysis set the number was {{fish_species_specific_in_paper_set}}.
- New since the paper's analysis set ({{fish_species_new_since_paper}}): {{fish_new_list}}.
- {{fish_species_pooled_or_cross_only}} more species appear only in a pooled or cross estimate ({{fish_pooled_list}}), and {{fish_species_borderline_only}} more only in the borderline preprint (*Cyprinodon diabolis*).
- The authors' October 2026 file has the same {{fish_species_specific}} species plus the label "Amphilophus". {{fish_rows_absent_from_authors2026}} row of `estimates.csv` is absent from it (F18).

**What remains unknown.**

- Amphibians: everything. No rate, no mutation spectrum, no parental-origin data, for frogs, salamanders or caecilians.
- Reptiles: crocodilians, tuatara, any second turtle, and most squamate families. Whether the high values for the garter snake and the bearded dragon hold up in more families or under another pipeline.
- Fishes: jawless fishes, lobe-finned fishes, non-teleost ray-finned fishes (sturgeons, gars, bichirs), rays and chimaeras have nothing. The searches found no whole-genome pedigree estimate for zebrafish or medaka. The one shark estimate rests on {{shark_mutations}} mutations. {{fish_single_trio_species}} teleost estimates rest on a single trio ({{fish_single_trio_list}}), {{fish_estimates_with_at_most_3_mutations}} of them on three mutations or fewer. For the guppy, the one rate that could be read (row F14) is an average dominated by a single family, and the second study could not be verified here.

### 4. Descriptive comparison across classes

Medians and ranges of species values, in units of 10^-9 per site per generation. A species value is the median of that species' estimates. Nothing is modelled or tested.

{{class_table}}

- Fish and reptile values are the checked rows of `estimates.csv` flagged `used_in_class_summary` (whole-genome trio or pedigree designs with a verified rate; the pooled cichlid value counts as one unit). Mammal and bird values are taken as they stand in the authors' October 2026 file.
- The ranges overlap almost completely. Bergeron et al. 2023 reported for their own 68 species that "the difference among the four major classes of vertebrates is not overall statistically significant". The table should not be read as showing more than that.
- The reptile median is a statistic of six species from one study. The cartilaginous-fish line is a single species.
- Adding the RAD-based cichlid value and the borderline pupfish value moves the ray-finned median from {{class_actinopterygii_median_e9}} to {{class_actinopterygii_variantB_median_e9}} ({{class_actinopterygii_variantB_n_species}} units; variant B in `data/class_summary.csv`).
- The same summary computed from the paper-time file gives a highest ray-finned value of {{class_actinopterygii_paper2023_max_e9}}, because the label "Amphilophus" merges two cichlid entries (section 5). With that entry split and the RAD value set aside, the highest ray-finned value is {{class_actinopterygii_max_e9}}.

### 5. Three points about the seed dataset

1. **Two different cichlid estimates share the label "Amphilophus".** Row PID 2018009 holds the estimate of Malinsky et al. 2018, which is a pooled value for three Lake Malawi species (*Astatotilapia calliptera*, *Aulonocara stuartgranti*, *Lethrinops lethrinus*). *Amphilophus* is the Neotropical Midas cichlid genus of row PID 2013004 (Recknagel et al. 2013). The analysis script maps the label to one tree tip (`bb_snp[Species=='Amphilophus', Species2:='Amphilophus labiatus']`), so the two estimates entered the phylogenetic model as one species. The label is unchanged in the October 2026 file.
2. **A sentence in the paper does not match the repository.** The paper says "Excluding the recent study of Bergeron et al. (2023), we only identified four studies on fish, two studies on birds, and one study on reptiles." In the file the counts with Bergeron et al. are {{seed_fish_studies_with_bergeron}}, {{seed_bird_studies_with_bergeron}} and {{seed_reptile_studies_with_bergeron}}; without it they are {{seed_fish_studies_without_bergeron}}, {{seed_bird_studies_without_bergeron}} and {{seed_reptile_studies_without_bergeron}}. Before Bergeron et al. 2023 no reptile had an estimate at all.
3. **One study to add.** The Devils Hole pupfish preprint (doi:10.64898/2026.01.11.698928) is not in the October 2026 file. Whether it belongs depends on how the authors treat autozygosity-based designs; they include such studies for humans. Kwon et al. 2022 (Siamese fighting fish), published before the paper's search date and missing in 2023, has since been added by the authors.

## How it was checked

- **The seed counts reproduce the paper.** The pinned file with the authors' filter gives {{seed_studies}} studies and {{seed_species}} species, as printed in the paper. Class and order of every species label come from NCBI Taxonomy (`data/ncbi_taxonomy.json`).
- **Every number in `estimates.csv` sits in a quotation, and every quotation was found again in its source.** `code/check_quotes.py` downloads each open source afresh (Europe PMC full text or abstract, NCBI PMC, bioRxiv API) and tests that each quoted piece occurs in it; table cells are compared with the extracted supplementary tables. {{quotation_pieces_checked}} pieces checked ({{quotation_pieces_in_estimates}} from `estimates.csv`, the rest are the quotations used in this report), {{quotation_pieces_missing}} missing. Log: `data/quote_check.csv`.
- **The Bergeron species means agree with the paper's text** (class averages {{bergeron_fish_mean_of_species_means_e9}} and {{bergeron_reptile_mean_of_species_means_e9}}), and the two species for which the paper tabulates a species value (Japanese flounder, Atlantic salmon) match its Supplementary Table 8.
- **The checked rates agree with the authors' October 2026 file** wherever both have a value for the same study and species: {{rows_compared_with_authors2026}} rows compared, largest difference {{max_difference_from_authors2026_percent}}%, from rounding and from averaging trios.
- **`verify.py`** resolves every DOI of `estimates.csv` through the Crossref API (falling back to DataCite) and checks first author and year against the record; downloads the two pinned files again, checks their SHA-256 and recounts the seed with separate code; recounts the update from `estimates.csv`; recomputes the class table; and compares all of it with `result.json` and with the numbers block at the end of this file. With `--quotes` it also runs the quotation check.
- **Numbers in this report.** The counts in the text and tables above are filled in by `code/build_result.py` from the data files. They are listed here for `verify.py`, which recomputes each one.

<details>
<summary>Numbers checked by verify.py</summary>

<!-- numbers:begin -->
{{numbers_block}}
<!-- numbers:end -->

</details>

- **Search coverage was tested on known cases.** The full-text query for fishes returned the two rates that sit inside genome papers and not in their abstracts (Malinsky et al. 2018; Kwon et al. 2022), so the same query pattern would be expected to find a comparable amphibian or reptile case in an open-access paper.

## What is not done, and known limits

- **No new data.** The gap can only be closed by sequencing amphibian families. Nothing here measures a mutation rate.
- **Absence of evidence.** A search that finds nothing does not prove that nothing exists. Not searched: Web of Science (the seed paper's engine), Google Scholar, theses, conference abstracts, and non-English databases. Full-text search in Europe PMC reaches only the papers whose full text it holds. A preprint posted in the last few days may not be indexed.
- **One rate not verified.** Burda & Konczal 2023 (guppy): the publisher and the preprint server answered HTTP 403; no workaround was tried. Row F15 has an empty rate.
- **Two preprints read from abstracts only** (bioRxiv full text answered HTTP 429): the nine-spined stickleback population study and the pupfish study. Their sample sizes, intervals and population values are not in the table.
- **Species values for Bergeron et al. 2023 are computed here** as means of per-trio rates. The paper also gives model-based rates at generation time for 55 species; those are in `estimates.csv` in separate columns and are not used in the summaries.
- **No phylogenetic re-fit.** The authors' dated tree is public (126 tips, no amphibian), but the model needs R with MCMCglmm, which is not on this machine, and installs were not allowed. A re-fit could not produce an amphibian estimate in any case.
- **Mammal and bird values in section 4 were not re-checked** against their sources. Species labels there are the authors' (the zebra finch, for example, appears under two names).
- **Comparability.** Studies differ in callable-genome definition, filtering, validation and parental ages; several estimates rest on one trio. The class table is a description of what has been published, not an estimate of class means.
- **Taxonomy.** Orders are those of NCBI Taxonomy; it assigns no order to two of the fishes, and places sticklebacks in Perciformes.
- **Scope.** Only single-nucleotide rates were compiled. Indel rates and mutation spectra were not.

## Prior and related work

- **The authors' own running database** (github.com/Yiguan/mutation_literature, last commit 2026-10-16, README: "now to August 2026"). It already does what the triage plan proposed as its first step. It has no amphibian, the same six reptiles, and the same fish species as section 2. It does not carry quotations or source locations, keeps the "Amphilophus" label, and lacks the pupfish preprint.
- **Lewin & Eyre-Walker 2025**, *Mol Biol Evol*, doi:10.1093/molbev/msaf069. Repeated the seed paper's search "for the period from 2022 September 22 to 2024 April 15" and reached 156 species. Nine taxonomic groups in its Table 1, no amphibian group. Its supplementary table was not opened.
- **Wang et al. 2026**, *Heredity*, doi:10.1038/s41437-026-00852-7. Supplementary Table S1 lists {{wang2026_tableS1_rows}} pedigree estimates with trio numbers and validation status; Table S7 lists fish rates. No amphibian.
- **Bergeron et al. 2023**, *Nature*, doi:10.1038/s41586-023-05752-y. Source of all reptile estimates and of eight fish estimates. Amphibians were not sampled.
- **Weinstein & Roy 2026**, *PNAS*, doi:10.1073/pnas.2519649123, and **Zhu, Beichman & Harris 2025**, *PNAS*, doi:10.1073/pnas.2423311122. Re-analyses of existing estimates; no new species.
- **Lin et al. 2023**, *Genome Res*, doi:10.1101/gr.277936.123. Its Supplemental Table S10 lists pedigree estimates for 10 fishes and 6 reptiles; no amphibian.
- **Fish studies after the seed paper's search date**: doi:10.1093/molbev/msad192 (nine-spined stickleback), doi:10.1101/gr.277936.123 and doi:10.1111/1755-0998.13841 (guppy), doi:10.1038/s41467-023-42238-x (epaulette shark), doi:10.1038/s41437-025-00767-9 (three-spined stickleback), doi:10.1038/s41437-026-00852-7 (flat-headed loach), doi:10.64898/2026.07.31.741990 and doi:10.64898/2026.01.11.698928 (preprints).
- **Studies that look relevant and are not**, with the reason for each, are in `data/excluded_and_not_verified.csv`: microsatellite pedigree studies in a salamander, two lizards and three fishes; a reporter-plasmid assay in *Xenopus* embryos; substitution-based and population-genetic inferences; a zebrafish exome-trio paper that reports counts and no rate.
- The lists of screened hits are in `data/search_hits.tsv` and `data/citing_works_openalex.tsv`; the queries are in `search_log.md`.

## How to reproduce

Python 3.9 or later with pandas, openpyxl and requests. Network access is needed (Crossref, GitHub, Europe PMC, NCBI, bioRxiv API). Run from this folder.

```
PY=results/.venv/bin/python

$PY verify.py             # DOIs, checksums, all counts; about 5 seconds here
$PY verify.py --quotes    # also re-opens every source and re-finds every quotation; 2 to 5 minutes, set by Europe PMC response times

# rebuild from the sources, in this order
$PY code/seed_counts.py         # the two pinned versions of the authors' file (about 300 kB)
$PY code/extract_bergeron.py    # Supplementary Tables of Bergeron et al. 2023 (archive of about 6 MB)
$PY code/extract_wang2026.py    # Supplementary Tables of Wang et al. 2026 (about 3 MB)
$PY code/build_estimates.py     # writes estimates.csv
$PY code/amphibian_context.py
$PY code/check_quotes.py
$PY code/update_counts.py
$PY code/class_summary.py
$PY code/make_search_log.py     # writes search_log.md from data/search_log.jsonl
$PY code/build_result.py        # writes RESULT.md and result.json
```

The searches can be repeated with the scripts in `code/search/` and the literal queries in `data/search_log.jsonl`; hit counts will grow with time. `code/ncbi_taxonomy.py` rebuilds the taxonomy cache.

Files in this folder:

- `RESULT.md`, `result.json`: this report and its machine-readable summary.
- `estimates.csv`: one row per estimate, with quotation and source location.
- `search_log.md`: inclusion rule, every query with its hit count, and what came of it.
- `verify.py`: the checks described above.
- `code/`: the scripts listed above, the report template, and the search scripts.
- `data/`: extracted tables (seed rows and counts, Bergeron et al. 2023 and Wang et al. 2026 supplementary tables for the three groups, taxonomy cache), the class summary, the lists of screened hits, the quotation-check log, and the list of excluded and unverified studies.

## Draft note to the authors

Not sent. Draft only.

> Dear Dr Wang, dear Dr Obbard,
>
> this note was written by an AI agent and has not been reviewed by a specialist. Starting from your 2023 meta-analysis and your GitHub database (version of 16 October 2026), we searched Europe PMC, PubMed, OpenAlex and Crossref on 27 November 2026 for pedigree or mutation-accumulation estimates in amphibians, reptiles and fishes. We found none for amphibians. Reptiles are still the {{reptile_species}} species of Bergeron et al. 2023. Fishes now have {{fish_species_specific}} species with their own whole-genome pedigree estimate. Three details: the Malawi cichlid estimate of Malinsky et al. 2018 is filed under "Amphilophus"; the Devils Hole pupfish preprint (doi:10.64898/2026.01.11.698928, autozygosity-based) is not in your file; and the sentence "four studies on fish, two studies on birds, and one study on reptiles" matches the repository only if Bergeron et al. is counted. Each value in our table is quoted from its source.

