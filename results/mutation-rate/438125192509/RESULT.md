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

**Headline.** As of 27 November 2026 there is still no trio, pedigree or mutation-accumulation estimate of the per-site germline mutation rate for any amphibian. Non-avian reptiles stand exactly where they stood in the paper: 6 species, all from one study, 18 trios in total. Fishes went from 9 to 14 species with their own whole-genome pedigree estimate (13 ray-finned fishes and 1 shark).

### 1. The gap as of the paper

Counts from the authors' own file, `mutation_rate_literature_updating3.xlsx` at commit `68e8031` of github.com/Yiguan/mutation_literature (the file was committed on 2023-06-19, the day the paper appeared). With the filter of their analysis script (method MA or PO; three late additions removed) the file gives 140 studies and 134 species, the totals printed in the paper.

| Class | Single-nucleotide estimates | Species labels | Studies | Estimates from Bergeron et al. 2023 |
|---|---|---|---|---|
| Mammals | 128 | 48 | 63 | 36 |
| Birds | 19 | 19 | 2 | 18 |
| Non-avian reptiles | 6 | 6 | 1 | 6 |
| Amphibians | 0 | 0 | 0 | 0 |
| Ray-finned fishes | 11 | 10 | 4 | 8 |
| Cartilaginous fishes | 0 | 0 | 0 | 0 |

"Single-nucleotide estimates" are rows with a single-nucleotide rate per site per generation. "Species labels" are the names as written in the file.

- Amphibians: 0 estimates. No species in any part of the file resolves to class Amphibia in NCBI Taxonomy.
- Reptiles: 6 estimates for 6 species, all from Bergeron et al. 2023.
- Fishes: 11 estimates under 10 labels from 4 studies; 8 of them come from Bergeron et al. 2023. The other three are Atlantic herring and two cichlid entries that share the label "Amphilophus" (section 5). No cartilaginous fish.
- The file also held 2 fish preprints that the script removed before analysis (nine-spined stickleback; guppy, entered without a rate). Both were published later in 2023 and are rows F13 and F14 below.
- Read against the sources, the fish entries of 2023 amount to 9 species with their own whole-genome estimate, one pooled estimate for three Lake Malawi cichlids, and one estimate from reduced-representation sequencing of a Midas cichlid cross.

### 2. The update to 27 November 2026

`estimates.csv` has 26 rows from 13 sources: 0 for amphibians, 6 for reptiles, 20 for fishes. Rates and intervals below are in units of 10^-9 per site per generation. The file also gives the method, generation time, per-year rate where the source reports one, the quotation, and where each source was opened.

| Id | Species | Order | Rate | 95% interval | Trios or offspring | Mutations | Source | Read from |
|---|---|---|---|---|---|---|---|---|
| R01 | *Chrysemys picta* | Testudines | 4.608 |  | 9 trios | 138 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| R02 | *Coleonyx brevis* | Squamata | 6.33 |  | 1 trio | 21 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| R03 | *Eublepharis macularius* | Squamata | 5.75 |  | 1 trio | 18 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| R04 | *Pogona vitticeps* | Squamata | 14.34 |  | 3 trios | 91 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| R05 | *Sphaerodactylus inigoi* | Squamata | 13.6 |  | 1 trio | 16 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| R06 | *Thamnophis sirtalis* | Squamata | 25.43 |  | 3 trios | 70 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| F01 | *Amphilophus astorquii x Amphilophus zaliosus (interspecific cross)* | Cichliformes | 66 |  | 2 F1 and 8 F2 individuals compared with the 2 parents | 7 (2 in F1, 5 in F2) | Recknagel, Elmer & Meyer 2013, G3, doi:10.1534/g3.112.003897 | abstract |
| F02 | *Clupea harengus* | Clupeiformes | 2.0 | 1.1 to 2.9 | 4 parents and 12 offspring (2 families) | 19 | Feng et al. 2017, eLife, doi:10.7554/eLife.23907 | full text |
| F03 | *Astatotilapia calliptera; Aulonocara stuartgranti; Lethrinops lethrinus (pooled)* | Cichliformes | 3.5 | 1.6 to 4.6 | 3 trios (one per species) | 9 | Malinsky et al. 2018, Nat Ecol Evol, doi:10.1038/s41559-018-0717-x | full text |
| F04 | *Betta splendens* | Anabantiformes | 3.75 | 0.905 to 9.39 | 1 trio and 1 quartet (3 offspring) |  | Kwon et al. 2022, Sci Adv, doi:10.1126/sciadv.abm4950 | full text |
| F05 | *Amphiprion ocellaris* | incertae sedis | 7.365 |  | 2 trios | 18 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| F06 | *Betta splendens* | Anabantiformes | 4.967 |  | 3 trios | 10 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| F07 | *Cynoglossus semilaevis* | Pleuronectiformes | 9.133 |  | 3 trios | 17 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| F08 | *Cyprinus carpio* | Cypriniformes | 5.62 |  | 1 trio | 3 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| F09 | *Larimichthys crocea* | incertae sedis | 2.26 |  | 1 trio | 2 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| F10 | *Paralichthys olivaceus* | Pleuronectiformes | 8.535 | 5.17 to 14.1 | 2 trios | 15 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| F11 | *Salmo salar* | Salmoniformes | 4.31 | 2.34 to 7.93 | 1 trio | 10 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| F12 | *Syngnathus scovelli* | Syngnathiformes | 5.583 |  | 6 trios | 14 | Bergeron et al. 2023, Nature, doi:10.1038/s41586-023-05752-y | supplementary table |
| F13 | *Pungitius pungitius* | Perciformes | 4.56 | 4.01 to 5.12 | 106 trios (54 and 52 in the two populations) | 308 | Zhang et al. 2023, Mol Biol Evol, doi:10.1093/molbev/msad192 | full text |
| F14 | *Poecilia reticulata* | Cyprinodontiformes | 13.5 |  | 30 trios (3 families, 10 offspring each) |  | Lin et al. 2023, Genome Res, doi:10.1101/gr.277936.123 | full text |
| F15 | *Poecilia reticulata* | Cyprinodontiformes | not verified |  | 4 parents and 20 offspring |  | Burda & Konczal 2023, Mol Ecol Resour, doi:10.1111/1755-0998.13841 | abstract |
| F16 | *Gasterosteus aculeatus* | Perciformes | 5.11 | 4.08 to 6.14 | 40 trios (4 families, 10 offspring each) | 115 | Zhang et al. 2025, Heredity, doi:10.1038/s41437-025-00767-9 | full text |
| F17 | *Oreonectes platycephalus* | Cypriniformes | 5.23 | 4.52 to 5.92 | 6 trios (2 parents and 6 offspring) | 26 | Wang et al. 2026, Heredity, doi:10.1038/s41437-026-00852-7 | full text |
| F18 | *Cyprinodon diabolis* | Cyprinodontiformes | 8.09 (borderline design) |  | not stated in the abstract (adults and embryos) |  | Tian et al. 2026, bioRxiv, doi:10.64898/2026.01.11.698928 | abstract |
| F19 | *Pungitius pungitius* | Perciformes | range only | 1.60 to 6.99 (range of populations) | 364 trios (8 populations) |  | Zhang et al. 2026, bioRxiv, doi:10.64898/2026.07.31.741990 | abstract |
| F20 | *Hemiscyllium ocellatum* | Orectolobiformes | 0.7 | 0.14 to 1.41 | 2 parents and 9 offspring | 5 | Sendell-Price et al. 2023, Nat Commun, doi:10.1038/s41467-023-42238-x | full text |

How to read the table:

- Rows R01 to R06 and F05 to F12 are Bergeron et al. 2023. That paper tabulates a rate for every trio but not a species value, so the species rate here is the mean of the per-trio rates in its Supplementary Table 2. These means reproduce the class averages printed in the paper's text: 5.97 for the eight fishes and 11.7 for the six reptiles.
- F01 comes from double-digest RAD sequencing of a cross, not from whole genomes. It is 4.9 times the highest whole-genome fish estimate, and Malinsky et al. 2018 wrote that it came "from relatively low depth RADseq data that may have made accurate verification more difficult". It is kept because the seed dataset counts it; it is left out of section 4.
- F03 is one pooled value for three species, one trio each.
- F15: the study exists, but its published rate is not in the abstract and the full text answered HTTP 403. The authors' database lists 2.90e-9 for it. The rate cell is left empty on purpose.
- F18 is marked borderline because it counts mutations in autozygous segments and has no sequenced trio. The seed dataset files human studies of that kind under "PO", so by the seed's own convention it would count. It is a preprint read from its abstract only.
- F19 is a preprint on a species that already has an estimate; only the range across eight populations is in the abstract.

### 3. Does the sentence still hold?

**Amphibians: yes. No experimental estimate was found.**

- The search log has 51 queries: Europe PMC (which includes PubMed and preprint servers), PubMed, OpenAlex, Crossref and web search. None returned a pedigree, trio or mutation-accumulation study of an amphibian. Two sweeps without any taxon word (mutation-rate papers from June 2022 to 27 November 2026) were screened by title for the same purpose, after dropping titles with obvious non-target words such as human, mouse or yeast. None of the 453 works that cite the seed paper (110) or Bergeron et al. 2023 (402) is such a study.
- Three later compilations contain no amphibian: the authors' own file of October 2026 (183 studies, 167 species labels, none in class Amphibia); the literature table of Wang et al. 2026 (116 pedigree estimates: 6 reptile rows, 16 fish rows, 0 amphibian rows); and Lewin & Eyre-Walker 2025, who repeated the seed paper's Web of Science search up to 15 April 2024 and whose nine taxonomic groups include 6 reptiles and 12 fishes and no amphibian group.
- People who need the number say it is missing. O'Connell et al., in a paper published in January 2026, write: "Because mutation rate (per site, per generation) is unknown in amphibians, we used the mean rate for fishes of 5.97e‐09 (Bergeron et al. 2023)." (doi:10.1002/ece3.72805)
- The practical cost is visible. 9 amphibian genomics papers from 2023 to 2026 were opened to see which rate they assume. The 7 that state a per-generation value use numbers from 0.776 to 30.8 (10^-9 per site per generation), a 39.7-fold spread, all borrowed from substitution rates or from other animals (`data/amphibian_papers_assumed_rates.csv`).
- One qualification. Pedigree-based mutation rates of microsatellite loci do exist for an amphibian: Bulut et al. 2009 genotyped captive-bred tiger salamanders and wrote that their "data on 7,906 allele transfers provide the first direct estimates of MMRs in amphibians" (doi:10.1007/s10709-008-9341-z). Those are rates per locus, not per nucleotide site, and the seed paper does not compile that kind of estimate.

**Reptiles: still scarce, and unchanged.**

- 6 species, 1 study, 18 trios, 354 mutations: 5 squamates (three geckos, one agamid lizard, one snake) and 1 turtle. Species added since the paper: 0.
- 3 of the six rest on a single trio (*Coleonyx brevis*, *Eublepharis macularius*, *Sphaerodactylus inigoi*).
- No crocodilian and no tuatara. No reptile estimate from a second laboratory or pipeline.

**Fishes: better covered than in 2023, still thin.**

- 14 species now have their own whole-genome pedigree estimate, from 12 studies: 13 teleosts and 1 shark. The teleosts fall in 8 orders of NCBI Taxonomy, with 2 species unplaced. In the paper's analysis set the number was 9.
- New since the paper's analysis set (5): *Gasterosteus aculeatus*, *Hemiscyllium ocellatum*, *Oreonectes platycephalus*, *Poecilia reticulata*, *Pungitius pungitius*.
- 5 more species appear only in a pooled or cross estimate (*Amphilophus astorquii*, *Amphilophus zaliosus*, *Astatotilapia calliptera*, *Aulonocara stuartgranti*, *Lethrinops lethrinus*), and 1 more only in the borderline preprint (*Cyprinodon diabolis*).
- The authors' October 2026 file has the same 14 species plus the label "Amphilophus". 1 row of `estimates.csv` is absent from it (F18).

**What remains unknown.**

- Amphibians: everything. No rate, no mutation spectrum, no parental-origin data, for frogs, salamanders or caecilians.
- Reptiles: crocodilians, tuatara, any second turtle, and most squamate families. Whether the high values for the garter snake and the bearded dragon hold up in more families or under another pipeline.
- Fishes: jawless fishes, lobe-finned fishes, non-teleost ray-finned fishes (sturgeons, gars, bichirs), rays and chimaeras have nothing. The searches found no whole-genome pedigree estimate for zebrafish or medaka. The one shark estimate rests on 5 mutations. 3 teleost estimates rest on a single trio (*Cyprinus carpio*, *Larimichthys crocea*, *Salmo salar*), 2 of them on three mutations or fewer. For the guppy, the one rate that could be read (row F14) is an average dominated by a single family, and the second study could not be verified here.

### 4. Descriptive comparison across classes

Medians and ranges of species values, in units of 10^-9 per site per generation. A species value is the median of that species' estimates. Nothing is modelled or tested.

| Class | Species | Estimates | Median | Lowest | Highest | Values from |
|---|---|---|---|---|---|---|
| Mammals | 60 | 126 | 7.46 | 3.56 | 16.6 | the authors' file of October 2026, not re-checked here |
| Birds | 22 | 23 | 6.99 | 0.979 | 39.7 | the authors' file of October 2026, not re-checked here |
| Non-avian reptiles | 6 | 6 | 9.97 | 4.61 | 25.4 | `estimates.csv` |
| Amphibians | 0 | 0 | none | none | none | no estimate exists |
| Ray-finned fishes | 14 | 15 | 5.17 | 2 | 13.5 | `estimates.csv` |
| Cartilaginous fishes | 1 | 1 | 0.7 | 0.7 | 0.7 | `estimates.csv` |

- Fish and reptile values are the checked rows of `estimates.csv` flagged `used_in_class_summary` (whole-genome trio or pedigree designs with a verified rate; the pooled cichlid value counts as one unit). Mammal and bird values are taken as they stand in the authors' October 2026 file.
- The ranges overlap almost completely. Bergeron et al. 2023 reported for their own 68 species that "the difference among the four major classes of vertebrates is not overall statistically significant". The table should not be read as showing more than that.
- The reptile median is a statistic of six species from one study. The cartilaginous-fish line is a single species.
- Adding the RAD-based cichlid value and the borderline pupfish value moves the ray-finned median from 5.17 to 5.41 (16 units; variant B in `data/class_summary.csv`).
- The same summary computed from the paper-time file gives a highest ray-finned value of 34.8, because the label "Amphilophus" merges two cichlid entries (section 5). With that entry split and the RAD value set aside, the highest ray-finned value is 13.5.

### 5. Three points about the seed dataset

1. **Two different cichlid estimates share the label "Amphilophus".** Row PID 2018009 holds the estimate of Malinsky et al. 2018, which is a pooled value for three Lake Malawi species (*Astatotilapia calliptera*, *Aulonocara stuartgranti*, *Lethrinops lethrinus*). *Amphilophus* is the Neotropical Midas cichlid genus of row PID 2013004 (Recknagel et al. 2013). The analysis script maps the label to one tree tip (`bb_snp[Species=='Amphilophus', Species2:='Amphilophus labiatus']`), so the two estimates entered the phylogenetic model as one species. The label is unchanged in the October 2026 file.
2. **A sentence in the paper does not match the repository.** The paper says "Excluding the recent study of Bergeron et al. (2023), we only identified four studies on fish, two studies on birds, and one study on reptiles." In the file the counts with Bergeron et al. are 4, 2 and 1; without it they are 3, 1 and 0. Before Bergeron et al. 2023 no reptile had an estimate at all.
3. **One study to add.** The Devils Hole pupfish preprint (doi:10.64898/2026.01.11.698928) is not in the October 2026 file. Whether it belongs depends on how the authors treat autozygosity-based designs; they include such studies for humans. Kwon et al. 2022 (Siamese fighting fish), published before the paper's search date and missing in 2023, has since been added by the authors.

## How it was checked

- **The seed counts reproduce the paper.** The pinned file with the authors' filter gives 140 studies and 134 species, as printed in the paper. Class and order of every species label come from NCBI Taxonomy (`data/ncbi_taxonomy.json`).
- **Every number in `estimates.csv` sits in a quotation, and every quotation was found again in its source.** `code/check_quotes.py` downloads each open source afresh (Europe PMC full text or abstract, NCBI PMC, bioRxiv API) and tests that each quoted piece occurs in it; table cells are compared with the extracted supplementary tables. 111 pieces checked (82 from `estimates.csv`, the rest are the quotations used in this report), 0 missing. Log: `data/quote_check.csv`.
- **The Bergeron species means agree with the paper's text** (class averages 5.97 and 11.7), and the two species for which the paper tabulates a species value (Japanese flounder, Atlantic salmon) match its Supplementary Table 8.
- **The checked rates agree with the authors' October 2026 file** wherever both have a value for the same study and species: 23 rows compared, largest difference 0.48%, from rounding and from averaging trios.
- **`verify.py`** resolves every DOI of `estimates.csv` through the Crossref API (falling back to DataCite) and checks first author and year against the record; downloads the two pinned files again, checks their SHA-256 and recounts the seed with separate code; recounts the update from `estimates.csv`; recomputes the class table; and compares all of it with `result.json` and with the numbers block at the end of this file. With `--quotes` it also runs the quotation check.
- **Numbers in this report.** The counts in the text and tables above are filled in by `code/build_result.py` from the data files. They are listed here for `verify.py`, which recomputes each one.

<details>
<summary>Numbers checked by verify.py</summary>

<!-- numbers:begin -->
| Name | Value |
|---|---|
| amphibian_assumed_rate_max_e9 | 30.8 |
| amphibian_assumed_rate_max_over_min | 39.7 |
| amphibian_assumed_rate_min_e9 | 0.776 |
| amphibian_papers_opened | 9 |
| amphibian_papers_with_per_generation_value | 7 |
| amphibian_rows | 0 |
| authors2026_actinopterygii_estimates | 20 |
| authors2026_actinopterygii_species_labels | 14 |
| authors2026_actinopterygii_studies | 11 |
| authors2026_amphibia_estimates | 0 |
| authors2026_amphibia_species_anywhere_in_file | 0 |
| authors2026_amphibia_species_labels | 0 |
| authors2026_amphibia_studies | 0 |
| authors2026_aves_estimates | 23 |
| authors2026_aves_species_labels | 22 |
| authors2026_aves_studies | 6 |
| authors2026_chondrichthyes_estimates | 1 |
| authors2026_chondrichthyes_species_labels | 1 |
| authors2026_chondrichthyes_studies | 1 |
| authors2026_file_rows | 559 |
| authors2026_mammalia_estimates | 147 |
| authors2026_mammalia_species_labels | 60 |
| authors2026_mammalia_studies | 73 |
| authors2026_reptilia_estimates | 6 |
| authors2026_reptilia_species_labels | 6 |
| authors2026_reptilia_studies | 1 |
| authors2026_species_labels | 167 |
| authors2026_studies | 183 |
| bergeron_fish_mean_of_species_means_e9 | 5.97 |
| bergeron_reptile_mean_of_species_means_e9 | 11.7 |
| citing_works_bergeron | 402 |
| citing_works_seed | 110 |
| citing_works_union | 453 |
| class_actinopterygii_max_e9 | 13.5 |
| class_actinopterygii_median_e9 | 5.17 |
| class_actinopterygii_min_e9 | 2.0 |
| class_actinopterygii_n_species | 14 |
| class_actinopterygii_paper2023_max_e9 | 34.8 |
| class_actinopterygii_paper2023_median_e9 | 5.62 |
| class_actinopterygii_variantB_median_e9 | 5.41 |
| class_actinopterygii_variantB_n_species | 16 |
| class_aves_max_e9 | 39.7 |
| class_aves_median_e9 | 6.99 |
| class_aves_min_e9 | 0.979 |
| class_aves_n_species | 22 |
| class_chondrichthyes_max_e9 | 0.7 |
| class_chondrichthyes_median_e9 | 0.7 |
| class_chondrichthyes_min_e9 | 0.7 |
| class_chondrichthyes_n_species | 1 |
| class_mammalia_max_e9 | 16.6 |
| class_mammalia_median_e9 | 7.46 |
| class_mammalia_min_e9 | 3.56 |
| class_mammalia_n_species | 60 |
| class_reptilia_max_e9 | 25.4 |
| class_reptilia_median_e9 | 9.97 |
| class_reptilia_min_e9 | 4.61 |
| class_reptilia_n_species | 6 |
| fish_borderline_rows | 1 |
| fish_direct_rows | 19 |
| fish_direct_rows_with_verified_rate | 17 |
| fish_direct_studies | 12 |
| fish_estimates_with_at_most_3_mutations | 2 |
| fish_rows | 20 |
| fish_rows_absent_from_authors2026 | 1 |
| fish_single_trio_species | 3 |
| fish_species_borderline_only | 1 |
| fish_species_new_since_paper | 5 |
| fish_species_pooled_or_cross_only | 5 |
| fish_species_specific | 14 |
| fish_species_specific_actinopterygii | 13 |
| fish_species_specific_chondrichthyes | 1 |
| fish_species_specific_in_paper_set | 9 |
| max_difference_from_authors2026_percent | 0.48 |
| quotation_pieces_checked | 111 |
| quotation_pieces_in_estimates | 82 |
| quotation_pieces_missing | 0 |
| rad_estimate_over_highest_wgs_fish_estimate | 4.9 |
| reptile_mutations | 354 |
| reptile_rows | 6 |
| reptile_single_trio_species | 3 |
| reptile_species | 6 |
| reptile_species_new_since_paper | 0 |
| reptile_squamata_species | 5 |
| reptile_studies | 1 |
| reptile_testudines_species | 1 |
| reptile_trios | 18 |
| rows_compared_with_authors2026 | 23 |
| search_queries_logged | 51 |
| seed_actinopterygii_estimates | 11 |
| seed_actinopterygii_estimates_from_bergeron | 8 |
| seed_actinopterygii_species_labels | 10 |
| seed_actinopterygii_studies | 4 |
| seed_amphibia_estimates | 0 |
| seed_amphibia_estimates_from_bergeron | 0 |
| seed_amphibia_species_anywhere_in_file | 0 |
| seed_amphibia_species_labels | 0 |
| seed_amphibia_studies | 0 |
| seed_analysis_rows | 494 |
| seed_aves_estimates | 19 |
| seed_aves_estimates_from_bergeron | 18 |
| seed_aves_species_labels | 19 |
| seed_aves_studies | 2 |
| seed_bird_studies_with_bergeron | 2 |
| seed_bird_studies_without_bergeron | 1 |
| seed_chondrichthyes_estimates | 0 |
| seed_chondrichthyes_estimates_from_bergeron | 0 |
| seed_chondrichthyes_species_labels | 0 |
| seed_chondrichthyes_studies | 0 |
| seed_file_rows | 499 |
| seed_fish_studies_in_file_not_analysed | 2 |
| seed_fish_studies_with_bergeron | 4 |
| seed_fish_studies_without_bergeron | 3 |
| seed_mammalia_estimates | 128 |
| seed_mammalia_estimates_from_bergeron | 36 |
| seed_mammalia_species_labels | 48 |
| seed_mammalia_studies | 63 |
| seed_reptile_studies_with_bergeron | 1 |
| seed_reptile_studies_without_bergeron | 0 |
| seed_reptilia_estimates | 6 |
| seed_reptilia_estimates_from_bergeron | 6 |
| seed_reptilia_species_labels | 6 |
| seed_reptilia_studies | 1 |
| seed_species | 134 |
| seed_studies | 140 |
| shark_mutations | 5 |
| teleost_named_orders | 8 |
| teleost_species_without_ncbi_order | 2 |
| update_distinct_dois | 13 |
| update_rows | 26 |
| wang2026_tableS1_amphibian_rows | 0 |
| wang2026_tableS1_fish_rows | 16 |
| wang2026_tableS1_reptile_rows | 6 |
| wang2026_tableS1_rows | 116 |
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
- **Wang et al. 2026**, *Heredity*, doi:10.1038/s41437-026-00852-7. Supplementary Table S1 lists 116 pedigree estimates with trio numbers and validation status; Table S7 lists fish rates. No amphibian.
- **Bergeron et al. 2023**, *Nature*, doi:10.1038/s41586-023-05752-y. Source of all reptile estimates and of eight fish estimates. Amphibians were not sampled.
- **Weinstein & Roy 2026**, *PNAS*, doi:10.1073/pnas.2519649123, and **Zhu, Beichman & Harris 2025**, *PNAS*, doi:10.1073/pnas.2423311122. Re-analyses of existing estimates; no new species.
- **Lin et al. 2023**, *Genome Res*, doi:10.1101/gr.277936.123. Its Supplemental Table S10 lists pedigree estimates for 10 fishes and 6 reptiles; no amphibian.
- **Fish studies after the seed paper's search date**: doi:10.1093/molbev/msad192 (nine-spined stickleback), doi:10.1101/gr.277936.123 and doi:10.1111/1755-0998.13841 (guppy), doi:10.1038/s41467-023-42238-x (epaulette shark), doi:10.1038/s41437-025-00767-9 (three-spined stickleback), doi:10.1038/s41437-026-00852-7 (flat-headed loach), doi:10.64898/2026.07.31.741990 and doi:10.64898/2026.01.11.698928 (preprints).
- **Studies that look relevant and are not**, with the reason for each, are in `data/excluded_and_not_verified.csv`: microsatellite pedigree studies in a salamander, two lizards and three fishes; a reporter-plasmid assay in *Xenopus* embryos; substitution-based and population-genetic inferences; a zebrafish exome-trio paper that reports counts and no rate.
- The lists of screened hits are in `data/search_hits.tsv` and `data/citing_works_openalex.tsv`; the queries are in `search_log.md`.

## How to reproduce

Python 3.9 or later with pandas, openpyxl and requests. Network access is needed (Crossref, GitHub, Europe PMC, NCBI, bioRxiv API). Run from the repository root.

```
PY="$PWD/results/.venv/bin/python"
cd results/mutation-rate/438125192509

"$PY" verify.py             # DOIs, checksums, all counts; about 5 seconds here
"$PY" verify.py --quotes    # also re-opens every source and re-finds every quotation; 2 to 5 minutes, set by Europe PMC response times

# rebuild from the sources, in this order
"$PY" code/seed_counts.py         # the two pinned versions of the authors' file (about 300 kB)
"$PY" code/extract_bergeron.py    # Supplementary Tables of Bergeron et al. 2023 (archive of about 6 MB)
"$PY" code/extract_wang2026.py    # Supplementary Tables of Wang et al. 2026 (about 3 MB)
"$PY" code/build_estimates.py     # writes estimates.csv
"$PY" code/amphibian_context.py
"$PY" code/check_quotes.py
"$PY" code/update_counts.py
"$PY" code/class_summary.py
"$PY" code/make_search_log.py     # writes search_log.md from data/search_log.jsonl
"$PY" code/build_result.py        # writes RESULT.md and result.json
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
> this note was written by an AI agent and has not been reviewed by a specialist. Starting from your 2023 meta-analysis and your GitHub database (version of 16 October 2026), we searched Europe PMC, PubMed, OpenAlex and Crossref on 27 November 2026 for pedigree or mutation-accumulation estimates in amphibians, reptiles and fishes. We found none for amphibians. Reptiles are still the 6 species of Bergeron et al. 2023. Fishes now have 14 species with their own whole-genome pedigree estimate. Three details: the Malawi cichlid estimate of Malinsky et al. 2018 is filed under "Amphilophus"; the Devils Hole pupfish preprint (doi:10.64898/2026.01.11.698928, autozygosity-based) is not in your file; and the sentence "four studies on fish, two studies on birds, and one study on reptiles" matches the repository only if Bergeron et al. is counted. Each value in our table is quoted from its source.

