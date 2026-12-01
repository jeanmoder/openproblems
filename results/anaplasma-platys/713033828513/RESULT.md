# A public-sequence map of *Anaplasma platys*: host genotypes and tick vectors

pid 713033828513 · worked 2026-11-27 · all GenBank counts are as of **2026-11-27**

## Problem

The map's sentence, verbatim from the abstract:

> "Critical knowledge gaps remain regarding host-specific genotypes and the role of tick species in transmission."

Source: Mnisi ZTH, Makgabo SM, Byaruhanga C. *Anaplasma platys beyond canines: a
systematic review of host range, phylogenetic relatedness, and knowledge gaps in
Africa.* Parasites & Vectors 2026. doi:[10.1186/s13071-026-07278-4](https://doi.org/10.1186/s13071-026-07278-4)
(OpenAlex W7130338285, PMC13020140, open access; full text read in this session
via Europe PMC).

**Exact statement, as recovered from the paper.** The sentence is the last of the
abstract's Conclusions and is not a formal problem statement, so the two gaps
have to be read off the body. The paper's own framing:

- *Host-specific genotypes.* "The circulating organisms detected across various
  hosts may represent true *A. platys* strains or distinct species, but this
  distinction is unresolved." The groEL tree "resolved distinct bovine- and
  canine-associated lineages", and the authors ask "whether these represent
  cryptic species or host-adapted lineages", concluding that *A. platys* may be
  "a species complex comprising multiple host-adapted ecotypes". They note 16S
  "may not adequately resolve intra-species or strain-level diversity" and that
  "there are scant data about *A. platys* gltA sequences from Africa".
- *Role of tick species.* The review lists 12 tick species plus 3 flea taxa
  carrying *A. platys* DNA in Africa, but observes that "most reviewed studies
  did not identify beyond *R. sanguineus* s.l.", that nine members of the
  *R. sanguineus* complex occur in Africa, and that "most studies did not report
  how they excluded the possibility of detecting *A. platys* DNA from residual
  blood meals". It calls for work "to explore the vectorial capacity for
  *A. platys* by other tick species".

So the answerable question from public sequence data is: **do the deposited
sequences support host-associated genotypes within *A. platys*, and do they
identify which tick species carry it?** That is what this case tests.

## Status

`evidence added` — with one component **already solved elsewhere** (see *Prior
and related work*: the ruminant/camel "*A. platys*-like" lineages were already
assigned to separate *Candidatus* species on groEL and gltA by Zobba et al.).

## Result

**Headline.** Every GenBank nucleotide record for *A. platys* and for records
described as *A. platys*-like was harvested (1,375 records; 1,804 after an
identity-based extension) and mapped by marker, host group, tick species and
country. The strong host–genotype association that the public data show
(groEL Cramér's V = 0.85, 95% CI 0.82–0.89, permutation p < 1e-4 even
within country and after collapsing to one record per study) is **between
taxa, not within *A. platys***: the cattle- and dog-associated groEL
haplotypes are only 86.2% identical and the gltA ones 74.1%, divergences far too
large for one species. Restricted to records GenBank calls *Anaplasma platys*,
the host signal does not survive controlling for country and study
(groEL p = 0.073–0.12, gltA p = 0.17, 16S p = 0.50). On the vector question the
public data are close to empty: **all of Africa has 15 tick-derived *A. platys*
sequences, every one of them 16S or unclassified, and not a single groEL or gltA
sequence from any African tick**; worldwide, exactly **3 *R. sanguineus* s.l.
groEL sequences** carry the canine haplotype. And **no sequence from a human
host exists at all**.

### 1. The harvest

Entrez queries, NCBI `nuccore`, run 2026-11-27 (no API key, ≤2.5 requests/second,
tool name `research-script`, no email):

| | query | records |
|---|---|---|
| **Q1** *A. platys* s.s. | `"Anaplasma platys"[Organism]` | **1,251** |
| **Q2** described as *-like* | `("Anaplasma platys-like"[All Fields]) OR ("platys-like"[All Fields])` | **130** |
| **Q1 ∪ Q2** = the core set | | **1,375** |

Q1 is the species taxon (NCBI taxid 949, whose synonyms include *Ehrlichia
platys*, so `"Ehrlichia platys"` returns the same records). Q2 is needed because
the *-like* records are filed under other organism names; 1,245 records are Q1
only, 124 Q2 only, 6 both. Entrez splits the hyphenated phrase, hence the two
spellings. **7 records are not *Anaplasma* sequences at all** (tick COI barcodes
and host genes submitted alongside the surveys) and are flagged
`NOT_AN_ANAPLASMA_SEQUENCE` and excluded from every count: 1,368 usable.

Metadata completeness of the core set is the main limit on everything below:
host stated 1,296/1,375, country 1,177/1,375, collection date 637/1,375, a linked
PubMed ID only **406/1,375**.

Markers and host groups (core set, worldwide) — full matrices in
`map_marker_x_hostgroup_core_world.csv` and `..._core_africa.csv`:

| marker | dog | other carniv. | cattle | sheep/goat | camel | wild rum. | **human** | tick | other | unknown | total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 16S rRNA | 348 | 9 | 207 | 13 | 37 | 29 | **0** | 125 | 35 | 46 | **849** |
| groEL | 158 | 19 | 48 | 24 | 9 | 0 | **0** | 40 | 10 | 11 | **319** |
| gltA | 79 | 0 | 14 | 0 | 1 | 0 | **0** | 9 | 3 | 6 | **112** |
| 23S rRNA | 20 | 0 | 1 | 0 | 3 | 0 | **0** | 2 | 0 | 0 | 26 |
| msp2/p44 | 21 | 2 | 1 | 0 | 0 | 0 | **0** | 0 | 0 | 8 | 32 |
| rpoB | 3 | 0 | 1 | 3 | 0 | 0 | **0** | 0 | 0 | 0 | 7 |
| genome | 1 | 0 | 0 | 0 | 0 | 0 | **0** | 0 | 0 | 0 | 1 |
| unclassified | 6 | 1 | 2 | 0 | 0 | 0 | **0** | 5 | 0 | 8 | 22 |
| **total** | **636** | **31** | **274** | **40** | **50** | **29** | **0** | **181** | **48** | **79** | **1,368** |

Only **200 of 1,368** records (15%) come from Africa. The three best-sampled
markers are 16S rRNA, groEL and gltA, exactly as the task assumed. Host and tick
normalisation is in `mapping_hosts.csv` (every exact GenBank string, every regex
fallback, every tick synonym and typo) and marker assignment in
`mapping_markers.csv`; `records_metadata.csv` carries one row per accession with
the rule that fired (`host_rule`) so any single decision can be overruled.

**An extension was necessary.** Of the 44 accessions the review itself names in
its 16S section, **17 are not in the core set at all**: they are filed as
`uncultured Anaplasma sp.` (Philippines dogs KP006397–KP006405; South African
cattle "Ap-like" clones OQ348130–OQ348131; Colombia dog MK138362),
`Anaplasma sp.` (South African impala OQ909458/468/471), `Candidatus Anaplasma
cinensis` (KU586051, MH762079) or `Candidatus Anaplasma camelii` (PQ482491), so
no organism-level query reaches them. Without them a gap table would
wrongly report "no sequence" for impala. So the review's own criterion ("BLAST …
at least 99% identity with *A. platys*") was mechanised: marker-restricted pools
of non-*platys* *Anaplasma* records (16S n=1,547, groEL n=3,299, gltA n=1,188)
were each aligned against an 8-sequence *A. platys* reference panel with
Biopython's `PairwiseAligner` (no external aligner), and the threshold was set
**above the highest identity reached by any validly named non-*platys*
*Anaplasma* species** (`calibration.json`):

| marker | highest named outgroup | its identity | next record above it | gap |
|---|---|---|---|---|
| 16S | *A. phagocytophilum* MF289483 | 99.51% | 99.52% | **0.01 pp** |
| groEL | *A. bovis* KU585946 | 84.18% | 86.35% (*Ca.* A. africanum) | 2.2 pp |
| gltA | *A. bovis* PP133750 | 66.96% | 69.47% | 2.5 pp |

This is itself a result: **at 16S there is no threshold that delimits the
*A. platys* complex** — the identity distribution is continuous across the
boundary — whereas groEL and gltA separate it cleanly. The extension added 425
records by identity and 4 more cited by the review, giving 1,804. Both datasets
are reported throughout and the `dataset` column distinguishes them.

### 2. The map and the gap table

`gap_table.csv` compares each host×country and vector×country positive the review
reports (transcribed from its Tables 1 and 2 into
`review_reported_positives.csv`) against the sequences:

| | combinations in the review | with **no** sequence | with no groEL | with no gltA |
|---|---|---|---|---|
| vertebrate host × country | 61 | **30** | 46 | 53 |
| tick/flea × country | 26 | **23** | **26** | **26** |

- **9 of the review's 25 countries have no *A. platys* sequence at all**:
  Cameroon, Chad, Côte d'Ivoire, Gabon, Ghana, Guinea, Mauritius, Sudan, Uganda.
- Only **3** of the 26 vector×country positives have any sequence:
  *R. sanguineus* s.l. from dogs in Malawi (3 records, all `UNVERIFIED`
  submissions with no marker assignable), *R. sanguineus* s.l. from dogs in South
  Africa (2, 16S), and *R. evertsi* from livestock in Kenya (2, 16S). **No
  African tick has a groEL or gltA sequence**, so all 26 combinations lack both.
- Tick-derived sequences from Africa total **15** (core; 18 extended) across 6
  countries — see `map_tickspecies_x_country_core_africa.csv`. Of the 181 core
  tick records worldwide, 21 do not state a tick species at all; worldwide the
  tick species named are listed in `maps_summary.json`.
- **Human: zero.** No record in the harvest has a human host, and
  `"Anaplasma platys"[Organism] AND "Homo sapiens"[Host]` returns 0, as does
  `"Anaplasma"[Organism] AND "Homo sapiens"[Host] AND platys[All Fields]`.
  The nucleotide records that Entrez links to the two human case-report PMIDs
  (23587334 Maggi 2013; 25266348 Arraga-Alvarado 2014) are spurious — tobacco,
  mouse, *Brassica*, *Ciona* and a fungal genome. The sequences behind the
  published human cases are not findable in GenBank.

### 3. Host-specific genotypes

For each marker, every sequence was projected onto the coordinates of the longest
sequence by end-gap-free pairwise alignment, the common window that retains the
most sequences at a stated minimum length was chosen, identical window strings
were collapsed into haplotypes, and the haplotype × host-group table was tested
by permutation — both unconditionally and **permuting host labels only within
country**, and both on all sequences and after **collapsing to one record per
(study, haplotype, host group)**, because records from one submission are not
independent. Statistic: the haplotype-sharing difference
P(same haplotype | same host group) − P(same haplotype | different host group),
which, unlike χ², is not dominated by singleton haplotypes. Effect size:
Cramér's V with a 2,000-sample bootstrap CI. Full output in
`haplotype_analysis.json`, `haplotypes_{16S,groEL,gltA}.csv`.

**Whole complex (core + identity-extended):**

| marker | window | seqs | haplos | Cramér's V (95% CI) | p, uncond. | p, within country | p, study-collapsed | p, collapsed + within country |
|---|---|---|---|---|---|---|---|---|
| 16S | 840 bp | 219 | 51 | 0.730 (0.695–0.804) | 5e-5 | 2e-4 | 2e-4 | **0.44** |
| groEL | 410 bp | 293 | 55 | **0.847 (0.820–0.891)** | 5e-5 | **5e-5** | 2e-4 | **6e-4** |
| gltA | 460 bp | 192 | 40 | 0.931 (0.897–0.981) | 5e-5 | 0.0075 | 4e-4 | 0.067 |

groEL is robust to every stress test, and a shorter 380-bp window on 320
sequences reproduces it (V = 0.843). The 16S association is not robust: it
vanishes once study and country are both controlled, and on a 350-bp window with
516 sequences the unconditional test is p = 0.89 with V = 0.454.

The dominant haplotypes are plainly host-structured (groEL):

| haplotype | n | composition | countries |
|---|---|---|---|
| H001 | 86 | dog 65, tick 9, other carnivore 5, camel 1, unknown 6 | 20 |
| H003 | 73 | sheep/goat 70, tick 2, wild ruminant 1 | 3 |
| H019 | 18 | cattle 11, tick 4, other 2, unknown 1 | 5 |
| H043 / H034 | 10 / 9 | camel only | 1 / 1 |

**But the divergences say these are different organisms, not host-adapted
genotypes of one.** Between dominant haplotypes (`marker_resolution.json`):
groEL dog vs cattle 85.85%, dog vs sheep/goat 92.44%, dog vs camel 86.34%;
gltA dog vs cattle 74.13%. For comparison, *A. platys* and *A. phagocytophilum*
— separate species — are 97.47% identical over the full 16S gene. A 14–26%
protein-coding divergence is between-species, not within.

**So the test was repeated restricted to records GenBank calls *Anaplasma
platys*** (`haplotype_analysis_platys_ss.json`), which is the question the review
actually poses:

| marker | window | seqs | haplos | Cramér's V | p, within country | p, collapsed + within country |
|---|---|---|---|---|---|---|
| 16S | 710 bp | 95 | 28 | 0.840 | 0.065 | **0.50** |
| groEL | 420 bp | 111 | 14 | 0.627 | 0.073 | **0.12** (short window: 0.033) |
| gltA | 460 bp | 94 | 15 | 0.864 | 0.17 | **0.17** |

**Within *A. platys* sensu stricto, the public sequences do not establish
host-associated genotypes once country and study are controlled.** The marker
with the most data, 16S, gives the weakest evidence; groEL is borderline and
window-dependent; gltA has only 94 usable sequences.

Marker resolution inside *A. platys* s.s. — why 16S cannot answer this:

| marker | segregating sites / 100 bp | nucleotide diversity π |
|---|---|---|
| 16S | 5.49 | 0.0033 |
| groEL | 18.1 | 0.0427 |
| gltA | 33.9 | 0.0634 |

**A curation finding that partly explains the above.** The GenBank label
*Anaplasma platys* spans far more divergence than a species should
(`genbank_label_spread.json`): **20 of 111 (18%) groEL records and 13 of 94 (14%)
gltA records submitted as *A. platys* are less than 95% identical to the canine
haplotype**, down to 85.5% (groEL) and **73.7%** (gltA). They are cattle from
Bolivia (LC645225–LC645232), cattle, ticks and mosquitoes from China
(KU585926–KU585947, MH716424, PV173663, OQ185241), and cattle from Malawi
(LC664060). At 16S none fall below 95% (minimum 98.45%), which is exactly why the
problem is invisible to a 16S-only analysis.

### 4. What the public sequences do and do not say about the two gaps

**Gap 1 — host-specific genotypes.**

*What the data do say.* There are at least four well-separated, strongly
host-associated lineages in the *A. platys* complex, resolvable at groEL and
gltA but not at 16S: a canine lineage (groEL H001, 86 records, 20 countries, also
in dogs' ticks and in cats), a small-ruminant lineage (H003, 73 records, Italy /
Senegal / Tunisia), a bovine lineage (H019, cattle and *R. microplus*), and
camel-restricted haplotypes. The association is not an artefact of country
(p < 1e-4 permuting within country) or of repeated submissions (p = 6e-4
study-collapsed).

*What the data do not say.* They do not show host-adapted genotypes **of
*A. platys***. The lineages are 74–92% identical at protein-coding markers, i.e.
as distant as recognised *Anaplasma* species, so the right description is a
species complex of distinct taxa with different host ranges — which is already
the published position (Zobba et al., below) — rather than intraspecific host
adaptation. Within *A. platys* sensu stricto no host association survives
controlling for country and study. The data also cannot support the review's
wildlife and human host range: screening all 395 *Anaplasma* records from the
wildlife and human hosts the review reports positive (`screen_wildlife_human.csv`)
shows **not one** has a groEL or gltA sequence inside the complex — best hits are
African buffalo 78.9%, lion 81.6% groEL / 64.1% gltA, warthog 77.1%, human 82.9%
groEL / 66.0% gltA, all below the respective thresholds; the named best matches
are *A. phagocytophilum* (human groEL AF033101), *A. bovis* (human gltA
OQ693620) and *A. centrale*, the rest being `uncultured Anaplasma sp.`. On 16S
the same hosts appear to qualify (lion
99.66%, leopard 99.73%, kudu 99.69%, buffalo 99.80%, elephant 99.59%), and so do
four unpublished human-blood amplicons that are **100% identical to *A. platys*
over 397–419 bp** (OR945157, geo-tagged Colombia; MW547477/78/80, no country
field, submission titled from Chachapoyas, Amazonas, i.e. Peru). Those records
are the closest thing to a human *A. platys*-complex sequence in GenBank, and
they are filed as `uncultured Anaplasma sp.` with no publication — so they
neither establish human infection nor can be dismissed.

*What would close it.* groEL **and** gltA (and ideally msp4 or a multi-locus set)
from the same DNA extracts as the existing 16S positives, especially from African
cattle, small ruminants, camels, and the Kruger and Etosha wildlife; a formal
decision on whether the bovine, ovine/caprine and camel lineages are species,
with type material; and deposition of the sequences behind the published human
cases. Because country confounds host, the decisive design is one study
sequencing several host species at the same sites with the same primers.

**Gap 2 — which tick species carry it.**

*What the data do say.* Worldwide, the canine groEL haplotype H001 is present in
just **6** tick-derived sequences: 3 *R. sanguineus* s.l.
(JN121382 Philippines, KR909453 Argentina, KY581623 Taiwan), 1 unspecified tick
(KR011926, China), and — notably — *Hyalomma marginatum* KY709326 and
*Hyalomma lusitanicum* KY709327, both from Italy. The bovine lineage H019 is
carried only by *R. microplus* (4 records, China), the small-ruminant lineage
H003 only by *Rhipicephalus bursa* (2, Italy), and *Ca.* A. turritanum appears in
*R. sanguineus* s.l. in Costa Rica (KU534871). So the sequence data are
consistent with each lineage circulating in the tick that feeds on its host,
rather than with one vector for all of them.

*What the data do not say.* They say almost nothing about Africa: **15 tick
sequences for the continent (18 in the extended set), none at groEL or gltA**, so
not one African tick record can be placed in a lineage. Only **3 of the 12** tick
species the review reports positive in Africa have any sequence at all:
*R. sanguineus* s.l. (Egypt 2, Malawi 3 — the Malawi three are `UNVERIFIED`
submissions with no marker assignable — plus South Africa 2 in the extended set),
*R. evertsi* (Kenya 2) and *Hyalomma dromedarii* (Tunisia 1).
*R. pulchellus*, *R. pravus*, *R. annulatus*, *R. camicasi*, *R. humeralis*,
*R. simus*, *Hae. leachi*, *Hy. excavatum* and African *R. microplus* have
**none**. The converse gap also exists: *R. decoloratus* (Kenya 3),
*Rhipicephalus* sp. (Kenya 1) and *Amblyomma* sp. (Kenya 1) carry sequences but
are not in the review's list. Nothing here distinguishes members of the
*R. sanguineus* complex: no record names *R. linnaei* from Africa, and 21 of 181
tick records worldwide do not name a species. And detection in a tick is not
vectorial capacity — the review's own blood-meal objection applies to every one
of these records, several of which are questing or field-collected ticks.

*What would close it.* groEL/gltA sequencing of the African tick pools that
already tested 16S-positive, with the ticks identified to species within the
*R. sanguineus* complex by molecular barcoding; reporting of engorgement status
or a host-DNA control so blood-meal carry-over can be excluded; and, for
vectorial capacity, transmission experiments — which no amount of sequence data
can substitute for. Only one controlled vector-competence study exists for the
whole pathogen (*R. sanguineus* s.s.; Snellgrove et al. 2020).

## How it was checked

- `verify.py` (runs in about 40 s with the network, a few seconds with
  `--offline`) re-runs the three Entrez count queries and compares them with the
  counts recorded at harvest, treating growth as expected and reporting it, and
  failing on shrinkage or >25% growth; re-checks live that the two
  "no human sequence" queries still return 0; re-derives every record count,
  marker count and host-group count from `records_metadata.csv`; recomputes the
  divergence and segregating-site numbers **by a second method** (direct column
  comparison of the published haplotype window strings, no alignment at all);
  rebuilds the contingency tables from the published haplotype CSVs and
  recomputes Cramér's V and the permutation p in pure Python with no numpy or
  scipy; and recomputes the gap-table headline counts. All checks pass; exit 0.
- The identity screen was calibrated against named outgroup species rather than a
  threshold chosen by hand, and the 20 review-cited accessions that no
  organism-level query reaches were confirmed one by one.
- Both the full complex and the *A. platys*-only subset were analysed, at two
  window lengths each, and the window/sample-size trade-off is recorded in
  `haplotype_analysis.json` (`window_tradeoff`).
- The claim that a short 16S amplicon is the weak link was tested directly
  (`16s_power.json`): *A. platys* LC269820 vs *A. phagocytophilum* KC470064 is
  97.47% identical over the full gene with 23 diagnostic positions, and **all
  1,088 possible 400-bp windows contain at least one** of them. So 16S *can*
  separate those two species; what it cannot do is resolve lineages inside the
  complex (5.49 segregating sites/100 bp vs 18.1 for groEL).

## What is not done, and known limits

- **The records are not a random sample.** They are what research groups chose to
  deposit. Dogs are 46% of the core set and Africa only 15%; 9 of the review's 25
  countries have none. Every count here is a count of deposition effort as much
  as of biology.
- **Studies differ in primers and regions**, so the common window is a
  compromise: for 16S it keeps 219 of 849 sequences. A different window gives a
  different answer for 16S (V = 0.730 vs 0.454), which is reported rather than
  smoothed over.
- **Country confounds host**, and the within-country permutation test only
  removes between-country structure; it cannot remove within-country confounding
  by study, site or breed. The study-collapsed analyses are coarse — study
  identity had to be proxied by PubMed ID where available (406/1,375), else
  reference title, else country + submission date.
- **Haplotypes are identical-sequence groups, not a phylogeny.** No tree was
  built (the task made it optional) and no model-based test of lineage structure
  was run. Sequencing error and intragenomic variation will inflate singleton
  haplotype counts (31 of 51 for 16S).
- **Host and tick metadata are frequently wrong or missing** and were normalised
  by rule, not by reading the source papers. 5 records had the host inferred from
  free text and 7 tick species from a common name; those are flagged. I did not
  do the triage plan's step of checking each record's host against its
  publication — only 406 records have a PubMed link, so that is a manual job.
- **The identity screen is single-marker and reference-panel-based**, not a
  phylogenetic placement, and at 16S its threshold is meaningless (gap 0.01 pp);
  it admits one *A. phagocytophilum* and one *A. bovis* record, both flagged.
- The `Candidatus` taxa were deliberately kept inside the complex, since their
  status is unresolved; excluding them would change the between-lineage
  divergences reported in section 3.
- No chimera detection was run. No attempt was made to recover the Khoza et al.
  BioProject PRJNA1031221 reads.

## Prior and related work

- **Zobba R, et al. "gltA typing of *Anaplasma* strains related to *A. platys*:
  taxonomical and one health implications." Ticks Tick Borne Dis 2021;12:101850.**
  doi:[10.1016/j.ttbdis.2021.101850](https://doi.org/10.1016/j.ttbdis.2021.101850)
  — **this partly settles gap 1.** On groEL and gltA comparisons it assigned the
  Mediterranean and Chinese *A. platys*-like strains to two new species,
  *Candidatus* Anaplasma turritanum and *Ca.* A. cinensis. Both names are listed
  in LPSN as Zobba et al. 2022. I did not read the full text (paywalled; I have
  the title, year and DOI from OpenAlex, which I opened, and the substance from a
  search snippet — **snippet only**). My analysis independently reproduces the
  conclusion from all public data and quantifies it (groEL 85.9% dog-vs-cattle),
  and adds the within-*A. platys* test, the vector gap map and the annotation
  audit.
- **Zobba R, et al. "Emergence of *Anaplasma* species related to
  *A. phagocytophilum* and *A. platys* in Senegal." Int J Mol Sci 2022;24:35.**
  doi:[10.3390/ijms24010035](https://doi.org/10.3390/ijms24010035) (PMC9820347).
  Abstract read in this session via Europe PMC; the MDPI page refuses automated
  access (HTTP 403) and was not pursued. Reports *Ca.* A. turritanum in Senegal,
  "possibly originating by founder effect", and novel strains related to
  *Ca.* A. cinensis in cattle which it proposes to place in *Ca.* A. africanum
  "based on groEL and gltA molecular comparisons", plus *Ca.* A. boleense. This
  is the same picture my groEL/gltA haplotype table shows, and all four taxa are
  present in my dataset (*Ca.* A. turritanum 111 records, *Ca.* A. camelii 84,
  *Ca.* A. cinensis 55, *Ca.* A. boleense 4, *Ca.* A. africanum 2).
- **Snellgrove AN, et al. "Vector competence of *Rhipicephalus sanguineus* sensu
  stricto for *Anaplasma platys*." Ticks Tick Borne Dis 2020;11:101517.**
  doi:[10.1016/j.ttbdis.2020.101517](https://doi.org/10.1016/j.ttbdis.2020.101517)
  — the review's ref 16; the only recent controlled vector-competence study, for
  one tick species. Confirms gap 2 is open. Snippet only.
- **Rar V, Tkachev S, Tikunova N. "Genetic diversity of *Anaplasma* bacteria:
  twenty years later." Infect Genet Evol 2021;91:104833.**
  doi:[10.1016/j.meegid.2021.104833](https://doi.org/10.1016/j.meegid.2021.104833)
  — the review contrasts its own two groEL clusters with this review's single
  cluster. Not opened in this session.
- **Caudill MT, Brayton KA. "The use and limitations of the 16S rRNA sequence for
  species classification of *Anaplasma* samples." Microorganisms 2022;10:605.**
  doi:[10.3390/microorganisms10030605](https://doi.org/10.3390/microorganisms10030605)
  — the review's ref 24; makes the 16S-limitation argument on general grounds.
  My `16s_power.json` and the 0.01-pp calibration gap are a quantification of it
  specific to *A. platys*. Not opened in this session.
- **Works citing the review** (OpenAlex, `filter=cites:W7130338285`, 6 as of
  2026-11-27, all 2026): a book chapter on tick-borne rickettsial diseases
  (doi:10.1016/bs.mim.2026.03.004); camels in the UAE
  (10.1016/j.vprsr.2026.101552); Vietnamese dogs and cattle
  (10.1590/1678-5150-pvb-7796); a Southeast Asian cattle/buffalo meta-analysis
  (10.14202/vetworld.2026.4054-4068); cats in Zhengzhou
  (10.3390/vetsci13111229); dogs and cats in El Salvador
  (10.1007/s11259-026-11613-6). **None assembles a curated public-sequence
  host/vector map or tests host–genotype association**, so the specific task here
  is not already done. Titles and DOIs read from the OpenAlex API; abstracts not
  individually opened.
- Searches run: OpenAlex citing-works list; two web searches
  ("*Anaplasma platys* GenBank curated dataset host-specific genotypes groEL gltA
  haplotype host association"; "*Candidatus* Anaplasma turritanum *Candidatus*
  Anaplasma cinensis new species proposal Zobba groEL gltA platys-like"); one on
  vector competence ("*Anaplasma platys* vector competence which tick species
  transmission *Rhipicephalus linnaei* experimental 2024 2025 2026"). **Nothing
  found** that compiles all public *A. platys* sequences with host and vector
  metadata or that tests the host–haplotype association statistically.

## How to reproduce

```sh
# Python 3 with biopython, numpy, scipy. No external aligner, no NCBI API key.
cd code
WORK=/tmp/ap_work OUT=.. PY=/path/to/python3 ./run_all.sh
# then, from the output directory:
python3 verify.py              # live Entrez re-check + offline recomputation
python3 verify.py --offline    # no network
```

`run_all.sh` lists every step in order. The harvest downloads ~63 MB of GenBank
XML into `WORK` (sequences stay there; only accession-level metadata is
published). Total runtime is a few minutes, dominated by the identity screen
(~153 s) and the permutation tests (~100 s per haplotype run).

Files here: `records_metadata.csv` (1,804 accessions × 29 fields),
`mapping_hosts.csv`, `mapping_markers.csv`, `review_reported_positives.csv`,
`gap_table.csv`, `map_*.csv`, `haplotypes_*.csv`,
`haplotype_sequences_*.fasta` (the window string per haplotype),
`screen_wildlife_human.csv`, `haplotype_analysis*.json`,
`marker_resolution*.json`, `genbank_label_spread.json`, `calibration.json`,
`16s_power.json`, `claims.json` (what `verify.py` checks), `code/`.

## Draft note to the authors (not sent)

Dear authors, on the two gaps your review names, we harvested every GenBank
record for *A. platys* and for *A. platys*-like organisms (1,375 on 2026-11-27)
with host, tick, country and marker metadata, and tested haplotype–host
association. groEL and gltA show four strongly host-associated lineages, but they
are only 74–92% identical — distinct taxa rather than genotypes of *A. platys*;
within records GenBank labels *A. platys*, no host association survives
controlling for country and study. On vectors the data are nearly empty: Africa
has 15 tick-derived sequences, none at groEL or gltA, and 23 of your Table 2's 26
tick×country positives have no sequence. No human-derived sequence exists. Also,
18% of groEL records submitted as *A. platys* are under 95% identical to the
canine haplotype. An AI agent produced this draft; no specialist has reviewed it.
Tables, code and a verification script are available; criticism of our host
normalisation would be welcome.
