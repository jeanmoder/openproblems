#!/usr/bin/env python
"""Render search_log.md from data/search_log.jsonl (one JSON object per query, written while the searches ran).

Usage:  python code/make_search_log.py

The long OR-blocks of the Europe PMC and PubMed queries are replaced by named blocks defined at the top of the log;
the literal query strings stay in data/search_log.jsonl.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BLOCKS = [  # (name, literal text in the query) -- longest first so that the replacements do not overlap
    ('TITLE_FISH_2', '(TITLE:fish OR TITLE:fishes OR TITLE:teleost OR TITLE:teleosts OR TITLE:shark OR TITLE:sharks OR TITLE:zebrafish OR TITLE:medaka OR TITLE:stickleback OR TITLE:sticklebacks OR TITLE:salmon OR TITLE:trout OR TITLE:cichlid OR TITLE:cichlids OR TITLE:guppy OR TITLE:guppies OR TITLE:killifish OR TITLE:herring OR TITLE:cod OR TITLE:carp OR TITLE:lamprey OR TITLE:sturgeon OR TITLE:pupfish OR TITLE:loach OR TITLE:eel OR TITLE:seahorse OR TITLE:pipefish OR TITLE:flounder OR TITLE:tilapia OR TITLE:catfish OR TITLE:lungfish OR TITLE:coelacanth OR TITLE:hagfish OR TITLE:cavefish OR TITLE:swordtail OR TITLE:molly OR TITLE:pufferfish OR TITLE:Danio OR TITLE:Oryzias OR TITLE:Gasterosteus OR TITLE:Poecilia OR TITLE:Xiphophorus OR TITLE:Nothobranchius OR TITLE:Astyanax OR TITLE:Oncorhynchus OR TITLE:Salmo OR TITLE:Gadus OR TITLE:Clupea OR TITLE:Betta OR TITLE:skate OR TITLE:ray OR TITLE:bass OR TITLE:perch OR TITLE:goby OR TITLE:wrasse OR TITLE:tuna OR TITLE:sole OR TITLE:croaker OR TITLE:char OR TITLE:whitefish OR TITLE:minnow OR TITLE:goldfish OR TITLE:pike OR TITLE:gar OR TITLE:bichir OR TITLE:seabream OR TITLE:bream OR TITLE:grouper OR TITLE:snapper OR TITLE:anchovy OR TITLE:sardine OR TITLE:mackerel OR TITLE:halibut OR TITLE:turbot OR TITLE:clownfish OR TITLE:anemonefish OR TITLE:damselfish OR TITLE:darter OR TITLE:sculpin OR TITLE:rockfish OR TITLE:icefish OR TITLE:platyfish OR TITLE:mosquitofish OR TITLE:mudskipper OR TITLE:barramundi OR TITLE:fugu)'),
    ('TITLE_FISH', '(TITLE:fish OR TITLE:fishes OR TITLE:teleost OR TITLE:teleosts OR TITLE:shark OR TITLE:sharks OR TITLE:zebrafish OR TITLE:medaka OR TITLE:stickleback OR TITLE:sticklebacks OR TITLE:salmon OR TITLE:trout OR TITLE:cichlid OR TITLE:cichlids OR TITLE:guppy OR TITLE:guppies OR TITLE:killifish OR TITLE:herring OR TITLE:cod OR TITLE:carp OR TITLE:lamprey OR TITLE:sturgeon OR TITLE:pupfish OR TITLE:loach OR TITLE:eel OR TITLE:seahorse OR TITLE:pipefish OR TITLE:flounder OR TITLE:tilapia OR TITLE:catfish OR TITLE:lungfish OR TITLE:coelacanth OR TITLE:hagfish OR TITLE:cavefish OR TITLE:swordtail OR TITLE:molly OR TITLE:pufferfish OR TITLE:Danio OR TITLE:Oryzias OR TITLE:Gasterosteus OR TITLE:Poecilia OR TITLE:Xiphophorus OR TITLE:Nothobranchius OR TITLE:Astyanax OR TITLE:Oncorhynchus OR TITLE:Salmo OR TITLE:Gadus OR TITLE:Clupea OR TITLE:Betta OR TITLE:skate OR TITLE:ray OR TITLE:bass OR TITLE:perch OR TITLE:goby OR TITLE:wrasse OR TITLE:tuna OR TITLE:sole OR TITLE:croaker OR TITLE:char OR TITLE:whitefish OR TITLE:minnow OR TITLE:goldfish OR TITLE:pike OR TITLE:gar OR TITLE:bichir OR TITLE:seabream OR TITLE:bream OR TITLE:grouper OR TITLE:snapper OR TITLE:anchovy OR TITLE:sardine OR TITLE:mackerel OR TITLE:halibut OR TITLE:turbot OR TITLE:clownfish OR TITLE:anemonefish OR TITLE:damselfish)'),
    ('FISH', '(TITLE_ABS:fish OR TITLE_ABS:fishes OR TITLE_ABS:teleost OR TITLE_ABS:teleosts OR TITLE_ABS:shark OR TITLE_ABS:sharks OR TITLE_ABS:elasmobranch OR TITLE_ABS:zebrafish OR TITLE_ABS:medaka OR TITLE_ABS:stickleback OR TITLE_ABS:sticklebacks OR TITLE_ABS:salmon OR TITLE_ABS:trout OR TITLE_ABS:cichlid OR TITLE_ABS:cichlids OR TITLE_ABS:guppy OR TITLE_ABS:guppies OR TITLE_ABS:killifish OR TITLE_ABS:herring OR TITLE_ABS:cod OR TITLE_ABS:carp OR TITLE_ABS:lamprey OR TITLE_ABS:sturgeon OR TITLE_ABS:pupfish OR TITLE_ABS:loach OR TITLE_ABS:eel OR TITLE_ABS:seahorse OR TITLE_ABS:pipefish OR TITLE_ABS:flounder OR TITLE_ABS:tilapia OR TITLE_ABS:catfish OR TITLE_ABS:lungfish OR TITLE_ABS:coelacanth OR TITLE_ABS:hagfish OR TITLE_ABS:cavefish OR TITLE_ABS:swordtail OR TITLE_ABS:molly OR TITLE_ABS:pufferfish OR TITLE_ABS:Danio OR TITLE_ABS:Oryzias OR TITLE_ABS:Gasterosteus OR TITLE_ABS:Poecilia OR TITLE_ABS:Xiphophorus OR TITLE_ABS:Nothobranchius OR TITLE_ABS:Astyanax OR TITLE_ABS:Oncorhynchus OR TITLE_ABS:Salmo OR TITLE_ABS:Gadus OR TITLE_ABS:Clupea OR TITLE_ABS:Betta OR TITLE_ABS:skate OR TITLE_ABS:Actinopterygii OR TITLE_ABS:Chondrichthyes)'),
    ('TITLE_REPT_2', '(TITLE:reptile OR TITLE:reptiles OR TITLE:lizard OR TITLE:lizards OR TITLE:snake OR TITLE:snakes OR TITLE:turtle OR TITLE:turtles OR TITLE:tortoise OR TITLE:tortoises OR TITLE:crocodile OR TITLE:crocodiles OR TITLE:alligator OR TITLE:gecko OR TITLE:geckos OR TITLE:anole OR TITLE:Anolis OR TITLE:squamate OR TITLE:tuatara OR TITLE:skink OR TITLE:viper OR TITLE:python OR TITLE:rattlesnake OR TITLE:dragon OR TITLE:iguana OR TITLE:chameleon)'),
    ('TITLE_REPT', '(TITLE:reptile OR TITLE:reptiles OR TITLE:lizard OR TITLE:lizards OR TITLE:snake OR TITLE:snakes OR TITLE:turtle OR TITLE:turtles OR TITLE:tortoise OR TITLE:tortoises OR TITLE:crocodile OR TITLE:crocodiles OR TITLE:crocodilian OR TITLE:alligator OR TITLE:gecko OR TITLE:geckos OR TITLE:anole OR TITLE:anoles OR TITLE:Anolis OR TITLE:squamate OR TITLE:squamates OR TITLE:tuatara OR TITLE:skink OR TITLE:skinks OR TITLE:viper OR TITLE:vipers OR TITLE:python OR TITLE:pythons OR TITLE:rattlesnake OR TITLE:rattlesnakes OR TITLE:chameleon OR TITLE:iguana OR TITLE:dragon OR TITLE:Lacerta OR TITLE:Podarcis OR TITLE:Thamnophis OR TITLE:Pogona OR TITLE:Varanus OR TITLE:cobra OR TITLE:Sceloporus OR TITLE:Zootoca OR TITLE:Aspidoscelis OR TITLE:Darevskia OR TITLE:Crotalus OR TITLE:terrapin)'),
    ('REPT', '(TITLE_ABS:reptile OR TITLE_ABS:reptiles OR TITLE_ABS:reptilian OR TITLE_ABS:lizard OR TITLE_ABS:lizards OR TITLE_ABS:snake OR TITLE_ABS:snakes OR TITLE_ABS:turtle OR TITLE_ABS:turtles OR TITLE_ABS:tortoise OR TITLE_ABS:tortoises OR TITLE_ABS:crocodile OR TITLE_ABS:crocodiles OR TITLE_ABS:crocodilian OR TITLE_ABS:alligator OR TITLE_ABS:alligators OR TITLE_ABS:gecko OR TITLE_ABS:geckos OR TITLE_ABS:anole OR TITLE_ABS:anoles OR TITLE_ABS:Anolis OR TITLE_ABS:squamate OR TITLE_ABS:squamates OR TITLE_ABS:tuatara OR TITLE_ABS:skink OR TITLE_ABS:skinks OR TITLE_ABS:viper OR TITLE_ABS:python OR TITLE_ABS:rattlesnake OR TITLE_ABS:chameleon OR TITLE_ABS:iguana OR TITLE_ABS:"Komodo dragon" OR TITLE_ABS:"bearded dragon" OR TITLE_ABS:Lacerta OR TITLE_ABS:Podarcis OR TITLE_ABS:Thamnophis OR TITLE_ABS:Pogona)'),
    ('TITLE_AMPH_3', '(TITLE:frog OR TITLE:frogs OR TITLE:toad OR TITLE:toads OR TITLE:salamander OR TITLE:salamanders OR TITLE:newt OR TITLE:newts OR TITLE:axolotl OR TITLE:Xenopus OR TITLE:amphibian OR TITLE:amphibians OR TITLE:caecilian OR TITLE:caecilians OR TITLE:anuran OR TITLE:anurans OR TITLE:Ambystoma OR TITLE:Rana OR TITLE:Bufo OR TITLE:Pleurodeles OR TITLE:treefrog OR TITLE:treefrogs OR TITLE:Hyla OR TITLE:Bombina OR TITLE:Triturus OR TITLE:Lissotriton OR TITLE:Plethodon OR TITLE:Desmognathus OR TITLE:Pelophylax OR TITLE:Lithobates OR TITLE:Dendrobates OR TITLE:Oophaga OR TITLE:Nanorana OR TITLE:Bufonidae OR TITLE:Ranidae OR TITLE:Hylidae)'),
    ('TITLE_AMPH_2', '(TITLE:frog OR TITLE:frogs OR TITLE:toad OR TITLE:toads OR TITLE:salamander OR TITLE:salamanders OR TITLE:newt OR TITLE:newts OR TITLE:axolotl OR TITLE:Xenopus OR TITLE:amphibian OR TITLE:amphibians OR TITLE:caecilian OR TITLE:caecilians OR TITLE:anuran OR TITLE:anurans OR TITLE:Ambystoma OR TITLE:Rana OR TITLE:Bufo OR TITLE:Pleurodeles OR TITLE:treefrog OR TITLE:treefrogs OR TITLE:Hyla OR TITLE:Bombina OR TITLE:Triturus OR TITLE:Lissotriton OR TITLE:Plethodon OR TITLE:Desmognathus OR TITLE:Pelophylax OR TITLE:Lithobates OR TITLE:Dendrobates OR TITLE:Oophaga OR TITLE:Nanorana)'),
    ('TITLE_AMPH', '(TITLE:frog OR TITLE:frogs OR TITLE:toad OR TITLE:toads OR TITLE:salamander OR TITLE:salamanders OR TITLE:newt OR TITLE:newts OR TITLE:axolotl OR TITLE:Xenopus OR TITLE:amphibian OR TITLE:amphibians OR TITLE:caecilian OR TITLE:anuran OR TITLE:Ambystoma OR TITLE:Rana OR TITLE:Bufo OR TITLE:Pleurodeles OR TITLE:treefrog OR TITLE:Hyla OR TITLE:Bombina OR TITLE:Triturus OR TITLE:Lissotriton)'),
    ('AMPH', '(TITLE_ABS:amphibian OR TITLE_ABS:amphibians OR TITLE_ABS:amphibia OR TITLE_ABS:frog OR TITLE_ABS:frogs OR TITLE_ABS:toad OR TITLE_ABS:toads OR TITLE_ABS:salamander OR TITLE_ABS:salamanders OR TITLE_ABS:newt OR TITLE_ABS:newts OR TITLE_ABS:axolotl OR TITLE_ABS:Xenopus OR TITLE_ABS:caecilian OR TITLE_ABS:caecilians OR TITLE_ABS:anuran OR TITLE_ABS:anurans OR TITLE_ABS:Ambystoma OR TITLE_ABS:Rana OR TITLE_ABS:Bufo OR TITLE_ABS:tadpole OR TITLE_ABS:tadpoles OR TITLE_ABS:urodele)'),
    ('MUT_TITLE_2', '(TITLE:"mutation rate" OR TITLE:"mutation rates" OR TITLE:"de novo mutation" OR TITLE:"de novo mutations" OR TITLE:"germline mutation" OR TITLE:"germline mutations" OR TITLE:"spontaneous mutation" OR TITLE:"spontaneous mutations" OR TITLE:"mutation accumulation" OR TITLE:"mutational rate")'),
    ('MUT_TITLE', '(TITLE:"mutation rate" OR TITLE:"mutation rates" OR TITLE:"de novo mutation" OR TITLE:"de novo mutations" OR TITLE:"germline mutation" OR TITLE:"germline mutations" OR TITLE:"spontaneous mutation" OR TITLE:"spontaneous mutations" OR TITLE:"mutation accumulation")'),
    ('MUT', '(TITLE_ABS:"mutation rate" OR TITLE_ABS:"mutation rates" OR TITLE_ABS:"de novo mutation" OR TITLE_ABS:"de novo mutations" OR TITLE_ABS:"germline mutation" OR TITLE_ABS:"germline mutations" OR TITLE_ABS:"spontaneous mutation" OR TITLE_ABS:"spontaneous mutations")'),
    ('DIRECT_2', '(TITLE_ABS:pedigree OR TITLE_ABS:pedigrees OR TITLE_ABS:trio OR TITLE_ABS:trios OR TITLE_ABS:"parent-offspring" OR TITLE_ABS:"mutation accumulation" OR TITLE_ABS:"direct estimate" OR TITLE_ABS:"direct estimation" OR TITLE_ABS:"directly estimated" OR TITLE_ABS:"directly estimate" OR TITLE_ABS:"family sequencing" OR TITLE_ABS:"whole-genome sequencing of parents")'),
    ('DIRECT', '(TITLE_ABS:pedigree OR TITLE_ABS:pedigrees OR TITLE_ABS:trio OR TITLE_ABS:trios OR TITLE_ABS:"parent-offspring" OR TITLE_ABS:"mutation accumulation" OR TITLE_ABS:"direct estimate" OR TITLE_ABS:"direct estimation" OR TITLE_ABS:"directly estimated" OR TITLE_ABS:"directly estimate")'),
    ('NOT_MEDICAL_3', 'NOT (TITLE_ABS:patient OR TITLE_ABS:patients OR TITLE_ABS:cancer OR TITLE_ABS:cancers OR TITLE_ABS:tumor OR TITLE_ABS:tumors OR TITLE_ABS:tumour OR TITLE_ABS:syndrome OR TITLE_ABS:disorder OR TITLE_ABS:disorders OR TITLE_ABS:clinical OR TITLE_ABS:virus OR TITLE_ABS:viral OR TITLE_ABS:autism OR TITLE_ABS:epilepsy OR TITLE_ABS:congenital OR TITLE_ABS:diagnosis OR TITLE_ABS:diagnostic OR TITLE_ABS:proband OR TITLE_ABS:probands OR TITLE_ABS:carcinoma OR TITLE_ABS:leukemia OR TITLE_ABS:SARS-CoV-2 OR TITLE_ABS:bacteria OR TITLE_ABS:bacterial OR TITLE_ABS:"Escherichia coli" OR TITLE_ABS:antibiotic OR TITLE_ABS:forensic OR TITLE_ABS:Y-STR OR TITLE_ABS:STR OR TITLE_ABS:STRs)'),
    ('NOT_MEDICAL_2', 'NOT (TITLE_ABS:patient OR TITLE_ABS:patients OR TITLE_ABS:cancer OR TITLE_ABS:tumor OR TITLE_ABS:tumour OR TITLE_ABS:syndrome OR TITLE_ABS:disorder OR TITLE_ABS:disorders OR TITLE_ABS:clinical OR TITLE_ABS:virus OR TITLE_ABS:autism OR TITLE_ABS:epilepsy OR TITLE_ABS:congenital OR TITLE_ABS:diagnosis OR TITLE_ABS:diagnostic OR TITLE_ABS:proband OR TITLE_ABS:probands)'),
    ('NOT_MEDICAL_1B', 'NOT (TITLE_ABS:patient OR TITLE_ABS:patients OR TITLE_ABS:syndrome OR TITLE_ABS:cancer OR TITLE_ABS:disorder OR TITLE_ABS:disorders OR TITLE_ABS:clinical OR TITLE_ABS:disease)'),
    ('NOT_MEDICAL_1', 'NOT (TITLE_ABS:patient OR TITLE_ABS:patients OR TITLE_ABS:syndrome OR TITLE_ABS:cancer OR TITLE_ABS:disorder OR TITLE_ABS:disorders OR TITLE_ABS:clinical)'),
    ('PER_GEN_PHRASES', '("de novo mutation rate" OR "germline mutation rate" OR "per site per generation" OR "per base pair per generation" OR "per bp per generation" OR "per nucleotide per generation" OR "per base per generation" OR "mutations per generation")'),
    ('PM_MUT', '("mutation rate"[tiab] OR "mutation rates"[tiab] OR "de novo mutation"[tiab] OR "de novo mutations"[tiab] OR "germline mutation"[tiab] OR "germline mutations"[tiab] OR "spontaneous mutation"[tiab] OR "spontaneous mutations"[tiab])'),
    ('PM_DIRECT', '(pedigree[tiab] OR pedigrees[tiab] OR trio[tiab] OR trios[tiab] OR "parent-offspring"[tiab] OR "mutation accumulation"[tiab] OR "direct estimate"[tiab] OR "direct estimation"[tiab] OR "directly estimated"[tiab] OR "whole-genome sequencing"[tiab] OR "whole genome sequencing"[tiab])'),
]

# what was done with the hits of each query (written by hand after screening)
OUTCOME = {
    ('OpenAlex API (works citing)', 'cites_seed'): 'All 110 titles read; abstracts screened for words of the three groups. Relevant: guppy, sticklebacks, epaulette shark, three-spined stickleback, Devils Hole pupfish, loach, nine-spined stickleback populations. No amphibian and no new reptile estimate. Count unchanged when re-checked at the end.',
    ('OpenAlex API (works citing)', 'cites_bergeron'): 'All 402 retrieved; together with the previous list 453 distinct works. The 81 titles with mutation or pedigree words were read; abstracts matching amphibian words (11) or reptile words (42) were read. None is a direct estimate. Count unchanged when re-checked at the end.',
    ('Europe PMC REST search', 'amph_direct'): 'All 11 read. The seed paper and its preprint; the rest are human disease genetics or Xenopus gene studies (the gene is called Trio). No estimate.',
    ('Europe PMC REST search', 'amph_broad'): 'All 4 read. Seed paper twice, human disease twice.',
    ('Europe PMC REST search', 'amph_all'): 'All 88 titles read (2019 to 2026 by eye, older ones after a keyword screen). No per-site germline estimate. Found and excluded: tiger salamander microsatellite rates (2009), unisexual Ambystoma microsatellites (2019), Xenopus early-embryo reporter-plasmid mutagenesis (2022), Chernobyl tree frogs (mitochondrial inference).',
    ('Europe PMC REST search', 'rept_direct'): 'All 10 read. Bergeron et al. 2023, the seed paper, the 2026 PNAS re-analysis of the Bergeron data; two Darevskia microsatellite studies (2007, 2008); software papers.',
    ('Europe PMC REST search', 'fish_direct'): 'All 43 read. Recovers herring 2017, Midas cichlids 2013, the Betta preprint, Bergeron 2023, guppy (two studies), sticklebacks 2023, shark 2023, three-spined stickleback 2025, nine-spined stickleback preprint 2026; microsatellite studies in carp and sturgeon excluded.',
    ('Europe PMC REST search', 'fish_titlemut'): 'All 59 read. Adds the Devils Hole pupfish preprint (2026).',
    ('Europe PMC REST search', 'rept_titlemut'): 'All 13 read. Adds three items that are not direct estimates: Aspidoscelis tesselatus transcript comparison (2026), substitution-based male bias in amniotes (2022), population-genomic male bias in rattlesnakes (2021).',
    ('Europe PMC REST search', 'amph_titlemut'): 'All 11 read. Nothing relevant.',
    ('Europe PMC REST search', 'any_direct_2022_2026'): 'Taxon-free sweep. 271 hits, 154 left after dropping titles with obvious non-target words (human, mouse, yeast, plants and so on), all 154 read. Fish studies as above; no amphibian and no reptile study.',
    ('Europe PMC REST search', 'any_titlemut_2022_2026'): 'Taxon-free sweep on titles. 334 hits, 221 not seen before, 110 left after the same word filter, all read. Nothing new beyond the pupfish preprint.',
    ('Europe PMC REST search', 'amph_ft_trio'): 'Full-text search. No hit.',
    ('Europe PMC REST search', 'amph_ft_denovo'): 'Full-text search. No hit.',
    ('Europe PMC REST search', 'amph_ft_germline'): 'Full-text search. One phylogenomics paper on newts that borrows a rate.',
    ('Europe PMC REST search', 'amph_ft_denovo2'): 'Full-text search. All 36 titles read: disease models in Xenopus and population-genetic papers; no estimate.',
    ('Europe PMC REST search', 'amph_ft_pergen'): 'Full-text search for amphibian papers that state a per-generation rate. 15 hits; nine open-access ones from 2023 to 2026 were opened to see which rate they assume (see RESULT.md).',
    ('Europe PMC REST search', 'rept_ft_denovo'): 'Full-text search. 4 population-genomic papers, none estimates a rate.',
    ('Europe PMC REST search', 'fish_ft_phr'): 'Full-text search. 15 hits. Recovers the two rates that sit inside genome papers and not in their abstracts (Malinsky et al. 2018, Kwon et al. 2022), which shows the query reaches such cases; the cavefish paper (2023) was opened and has no rate estimate.',
    ('Europe PMC REST search', 'rept_ft_phr'): 'Full-text search. 7 population-genomic papers; five opened, all borrow a rate from elsewhere.',
    ('Europe PMC REST search', 'amph_ft_phr'): 'Full-text search. No hit.',
    ('Europe PMC REST search', 'amph_ft_phr2'): 'Full-text search. 14 papers that state a per-generation rate for an amphibian; all borrowed (see RESULT.md).',
    ('Europe PMC REST search', 'amph_ft_any_2023_2026'): 'Full-text search, last check. 18 hits, all titles read; two opened (a brown tree snake genome paper and a review). No amphibian estimate.',
    ('Europe PMC REST search', 'rept_ft_any_2023_2026'): 'Full-text search, last check. 2 hits, both already seen.',
    ('Europe PMC REST search', 'fish_ft_any_2021_2026'): 'Full-text search, last check. 6 hits, all already known.',
    ('PubMed E-utilities esearch', 'amph_direct'): 'All 9 read. Human disease genetics and Xenopus gene studies.',
    ('PubMed E-utilities esearch', 'amph_any'): 'All 26 read. Nothing beyond the Europe PMC results.',
    ('PubMed E-utilities esearch', 'rept_direct'): 'All 6 read. Same items as Europe PMC.',
    ('PubMed E-utilities esearch', 'rept_any'): 'All 15 read. Nothing new.',
    ('PubMed E-utilities esearch', 'fish_direct'): 'All 39 read. Same fish studies; the rest bacterial or medical.',
    ('OpenAlex API title_and_abstract.search', 'amph_direct'): 'All 9 read. Medical genetics only.',
    ('OpenAlex API title_and_abstract.search', 'rept_direct'): 'All 8 read. Bergeron 2023, the seed paper, the PNAS 2026 re-analysis.',
    ('OpenAlex API title_and_abstract.search', 'fish_direct'): 'All 28 read. Same fish studies.',
    ('Crossref REST API (query.bibliographic, relevance-ranked)', 'amph1'): 'Relevance-ranked, so only the top 60 were read. Mammal, bird, amphioxus and fish pedigree studies; no amphibian.',
    ('Crossref REST API (query.bibliographic, relevance-ranked)', 'amph2'): 'Top 100 screened for taxon words. Nothing relevant.',
    ('Crossref REST API (query.bibliographic, relevance-ranked)', 'amph3'): 'Top 100 screened for taxon words. Nothing relevant.',
    ('Crossref REST API (query.bibliographic, relevance-ranked)', 'amph4'): 'Top 100 screened for taxon words. Nothing relevant.',
    ('Crossref REST API (query.bibliographic, relevance-ranked)', 'rept2'): 'Top 100 screened for taxon words. Nothing relevant.',
    ('Crossref REST API (query.bibliographic, relevance-ranked)', 'rept3'): 'Top 100 screened for taxon words. Nothing relevant.',
    ('Crossref REST API (query.bibliographic, relevance-ranked)', 'preprints_amph_2024_2026'): 'Preprints only, posted from 2024, amphibian words. Top 150 screened for taxon words: twelve amphibian titles, none about mutation rates.',
    ('Crossref REST API (query.bibliographic, relevance-ranked)', 'preprints_rept_2024_2026'): 'Preprints only, posted from 2024, reptile words. Top 150 screened for taxon words: eleven reptile titles, none about mutation rates.',
    ('Crossref REST API (query.bibliographic, relevance-ranked)', 'preprints_2025_2026'): 'Preprints only, posted from 2025. Top 200 screened for mutation-rate titles (32 read). Pupfish, loach, barn owl, koala, titi monkey, amphioxus; no amphibian or reptile.',
}


def shorten(q):
    for name, text in BLOCKS:
        q = q.replace(text, f'[{name}]')
    return q


def main():
    rows = [json.loads(l) for l in open(os.path.join(ROOT, 'data', 'search_log.jsonl'), encoding='utf-8')]
    out = []
    out.append('# Search log, case 438125192509\n')
    out.append('All searches were run on 2026-11-27 (UTC times below). "Hits" is the count the engine reported; for web searches it is '
               'the number of links returned, and for Crossref the engine total with only the top-ranked records read. '
               'The literal query strings are in `data/search_log.jsonl`; the scripts are in `code/search/`.\n')
    out.append('## Inclusion rule\n')
    out.append('A row enters `estimates.csv` when all of these hold.\n')
    out.append('1. The species is an amphibian, a non-avian reptile or a fish (ray-finned, cartilaginous, lobe-finned other than tetrapods, or jawless).\n'
               '2. The study estimates the germline single-nucleotide mutation rate per site per generation by sequencing relatives across known generations: '
               'parent-offspring trios or larger pedigrees, or mutation-accumulation lines.\n'
               '3. The article or preprint was public by 2026-11-27, and the number could be read in a source opened in this session '
               '(a study whose number could not be opened is listed with an empty rate and marked not verified).\n')
    out.append('Not counted: substitution or divergence rates from phylogenies; rates inferred from diversity or the site frequency spectrum; '
               'somatic or embryonic mutation; reporter-gene and phenotypic-marker assays; microsatellite and other per-locus rates; mitochondrial rates; '
               'induced mutagenesis; re-analyses that reuse earlier estimates.\n')
    out.append('Listed but marked borderline, and never added to the counts: designs that count new mutations between relatives without a sequenced pedigree '
               '(mutations in autozygous or identical-by-descent segments).\n')
    out.append('One row is one study and one species. A study that reports only a pooled value for several species gives one row.\n')
    out.append('## Named term blocks\n')
    for name, text in BLOCKS:
        out.append(f'- `[{name}]` = `{text}`')
    out.append('')
    out.append('## Queries\n')
    out.append('| # | Time (UTC) | Engine | Label | Query | Hits | Read | What came of it |')
    out.append('|---|---|---|---|---|---|---|---|')
    for i, x in enumerate(rows, 1):
        note = OUTCOME.get((x['engine'], x['label'])) or x.get('note') or ''
        q = shorten(x['query']).replace('|', '\\|')
        read = x.get('retrieved')
        out.append(f"| {i} | {x['when'][11:16]} | {x['engine']} | {x['label']} | `{q}` | {x['hit_count']} | {'' if read is None else read} | {note} |")
    out.append('')
    out.append('## Sources checked outside the query engines\n')
    out.append('- The seed paper\'s repository, github.com/Yiguan/mutation_literature: commit history through the GitHub API (26 commits, 2023-02-09 to 2026-10-16), '
               'the data file at the publication commit and at the latest commit, the analysis script and the tree file.\n'
               '- Bergeron et al. 2023 Supplementary Tables 1 to 9 (Europe PMC supplementary files of PMC9995274).\n'
               '- Wang et al. 2026 (Heredity) Supplementary Tables S1 (their literature list of 116 pedigree estimates) and S7 (fish rates).\n'
               '- Lin et al. 2023 Supplemental Table S10 (their list of pedigree estimates in fishes and reptiles).\n'
               '- Lewin & Eyre-Walker 2025 (Mol Biol Evol), which extended the seed compilation to April 2024.\n'
               '- Nine open-access amphibian genomics papers from 2023 to 2026, read for the mutation rate they assume.\n')
    out.append('## Access problems\n')
    out.append('- OpenAlex answered HTTP 401 on cursor paging without an API key; page-based paging worked and all 402 works citing Bergeron et al. 2023 were retrieved.\n'
               '- bioRxiv full-text XML answered HTTP 429 (three requests); the two preprints were read from their abstracts only (bioRxiv API and Europe PMC).\n'
               '- The publisher PDF and the Authorea PDF of Burda & Konczal 2023 answered HTTP 403; not pursued.\n'
               '- Google Scholar was not queried (no open API).\n')
    open(os.path.join(ROOT, 'search_log.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('queries:', len(rows))


if __name__ == '__main__':
    main()
