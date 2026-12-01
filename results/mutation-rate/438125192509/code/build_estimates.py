#!/usr/bin/env python
"""Build estimates.csv: one row per direct germline mutation-rate estimate in fishes, non-avian reptiles and
amphibians (none found), each with a verbatim quotation from a source that was opened on 2026-11-27.

Usage:  python code/build_estimates.py

Inputs: data/bergeron2023_ST2_fish_reptile_trios.csv, data/bergeron2023_ST9_fish_reptile_species.csv,
        data/bergeron2023_ST8_fish_rows.csv (made by code/extract_bergeron.py), data/ncbi_taxonomy.json.
The other studies are entered by hand below; every number in a row is contained in its quotation fields.
Quotations are separated by " [...] " when a row carries more than one sentence.
"""
import csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from common import conventional_class

SEP = ' [...] '
TAX = json.load(open(os.path.join(ROOT, 'data', 'ncbi_taxonomy.json'), encoding='utf-8'))

COLS = ['est_id', 'taxon_group', 'class', 'order', 'order_note', 'species', 'common_name', 'n_species_covered', 'method',
        'design_class', 'mu_per_site_per_generation', 'mu_ci_low', 'mu_ci_high', 'interval_type', 'mu_basis',
        'n_trios_or_offspring', 'n_de_novo_mutations', 'generation_time_years', 'mu_per_site_per_year', 'per_year_note',
        'mu_modelled_per_generation', 'mu_modelled_low', 'mu_modelled_high',
        'source_doi', 'year', 'source_type', 'source_short', 'quote', 'quote_location', 'quote_design', 'quote_design_location',
        'source_opened_via', 'counts_as_direct_estimate', 'value_verified_in_primary', 'mu_reported_elsewhere_unverified',
        'in_seed_analysis_set', 'in_seed_file', 'in_authors_db_v20261026', 'used_in_class_summary', 'notes']


def order_of(species_list):
    """NCBI order (and a note where NCBI has none) for one or several species of the same order."""
    orders, notes = set(), []
    for sp in species_list:
        t = TAX[sp]
        if t.get('order'):
            orders.add(t['order'])
        else:
            orders.add('incertae sedis')
            notes.append(f"NCBI Taxonomy gives no order for {sp} (family {t.get('family')})")
    if len(orders) != 1:
        raise SystemExit(f'mixed orders for {species_list}: {orders}')
    return orders.pop(), '; '.join(notes)


def cls_of(species_list):
    cl = {conventional_class(TAX[sp].get('class'), TAX[sp].get('order')) for sp in species_list}
    if len(cl) != 1:
        raise SystemExit(f'mixed classes for {species_list}')
    return cl.pop()


def fmt(x, digits=3):
    """Text entries keep the significant digits of the source ('2.0e-9'). Computed numbers are rounded to `digits`
    significant digits, ties upward, after removing binary-float noise; small numbers are written in e-notation."""
    from decimal import Decimal, ROUND_HALF_UP
    if x in ('', None):
        return ''
    if isinstance(x, str):
        float(x)                      # must parse
        return x
    d = Decimal(f'{float(x):.9e}')
    q = Decimal(1).scaleb(d.adjusted() - (digits - 1))
    d = d.quantize(q, rounding=ROUND_HALF_UP)
    if abs(d) >= Decimal('0.001'):
        return f'{float(d):g}'
    mant, exp = f'{d:e}'.lower().split('e')
    return f'{mant}e{int(exp)}'


# --------------------------------------------------------------------------------------------------------------
# Hand-entered studies (all except Bergeron et al. 2023)
# --------------------------------------------------------------------------------------------------------------
MANUAL = [
    dict(key='recknagel2013', species=['Amphilophus astorquii', 'Amphilophus zaliosus'], label='Amphilophus astorquii x Amphilophus zaliosus (interspecific cross)',
         common_name='Midas cichlids (Crater Lake Apoyo)', taxon_group='fish',
         method='pedigree (parents, F1, F2 of an interspecific cross), double-digest RAD sequencing, not whole genome',
         design_class='pedigree_RAD', mu='6.6e-8', lo='', hi='', interval_type='none given in the source',
         mu_basis='as reported (average of an F1 rate of 7.4e-8 and an F2 rate of 5.8e-8)',
         n='2 F1 and 8 F2 individuals compared with the 2 parents', n_dnm='7 (2 in F1, 5 in F2)', gt='', mu_year='', per_year_note='',
         doi='10.1534/g3.112.003897', year=2013, source_type='journal article', short='Recknagel, Elmer & Meyer 2013, G3',
         quote='Based on the pedigree of parents to F2 offspring, we calculated a genome-wide mutation rate of 6.6 × 10−8 mutations per nucleotide per generation.',
         quote_location='abstract',
         quote_design='Loci from two F1 individuals and eight randomly chosen F2 individuals with high coverage were compared to the parental (P) loci and checked for SNPs only present in the progeny.' + SEP +
                      'Two new mutations in the F1 progeny and five new mutations in the F2 progeny were found.',
         quote_design_location='full text',
         via='Europe PMC full-text XML, PMC3538344', direct='yes', verified='yes', elsewhere='',
         seed_analysis='yes', seed_file='yes', authors_db='yes', summary='no',
         notes='Reduced-representation (ddRAD) data with a minimum coverage of 8x per locus; far above every whole-genome fish estimate in this table. Malinsky et al. 2018 comment that it came "from relatively low depth RADseq data that may have made accurate verification more difficult". The seed dataset lists it under the label "Amphilophus" with an interval (3.2e-8 to 1.36e-7) that is not in the source. Kept as a direct estimate because the seed dataset counts it, but left out of the class summary.'),
    dict(key='feng2017', species=['Clupea harengus'], label='Clupea harengus', common_name='Atlantic herring', taxon_group='fish',
         method='parent-offspring pedigree, whole-genome sequencing (two families)', design_class='trio_pedigree_WGS',
         mu='2.0e-9', lo='1.1e-9', hi='2.9e-9', interval_type='95% CI (Poisson)', mu_basis='as reported (corrected for a 5.9% false-negative rate)',
         n='4 parents and 12 offspring (2 families)', n_dnm='19', gt=6, mu_year='3.3e-10',
         per_year_note='reported by the source with 95% CI 1.9e-10 to 4.8e-10, using a historical generation time of about six years',
         doi='10.7554/eLife.23907', year=2017, source_type='journal article', short='Feng et al. 2017, eLife',
         quote='If we correct for the estimated false negative rate (5.9%) we obtain: 2.0 × 10−9 (95% CI = 1.1–2.9 × 10−9).',
         quote_location='full text',
         quote_design='Based on whole-genome sequencing of four parents and 12 offspring, the estimated mutation rate is 2.0 × 10-9 per base per generation.' + SEP +
                      'The mutation rate per site per generation can thus be estimated as 19/ (2 × 12×431 x 106)=1.8×10−9 (95% CI = 1.1–2.7 × 10−9, assuming that the mutations are Poisson distributed).' + SEP +
                      'we estimated the minimum generation time of Atlantic herring before the onset of large-scale commercial fishing to be approximately six years' + SEP +
                      'Using this historical generation time, the mutation rate per site per year in the Atlantic herring was estimated at 3.3 × 10−10 (95% CI = 1.9×10−10 – 4.8 × 10−10).',
         quote_design_location='abstract and full text',
         via='Europe PMC full-text XML, PMC5524536', direct='yes', verified='yes', elsewhere='',
         seed_analysis='yes', seed_file='yes', authors_db='yes', summary='yes', notes=''),
    dict(key='malinsky2018', species=['Astatotilapia calliptera', 'Aulonocara stuartgranti', 'Lethrinops lethrinus'],
         label='Astatotilapia calliptera; Aulonocara stuartgranti; Lethrinops lethrinus (pooled)', common_name='Lake Malawi cichlids (three species pooled)', taxon_group='fish',
         method='parent-offspring trios, whole-genome sequencing (one trio per species, pooled estimate)', design_class='trio_pedigree_WGS',
         mu='3.5e-9', lo='1.6e-9', hi='4.6e-9', interval_type='95% CI (exact Poisson)', mu_basis='as reported (pooled over three species)',
         n='3 trios (one per species)', n_dnm='9', gt=3, mu_year='',
         per_year_note='the source assumes three years per generation for dating but reports no per-year mutation rate',
         doi='10.1038/s41559-018-0717-x', year=2018, source_type='journal article', short='Malinsky et al. 2018, Nat Ecol Evol',
         quote='The overall mutation rate (μ) was estimated at 3.5×10-9 (95%CI: 1.6×10-9 to 4.6×10-9) per bp per generation',
         quote_location='full text',
         quote_design='we reared offspring of three species from three different Lake Malawi groups (A. calliptera, Aulonocara stuartgranti and Lethrinops lethrinus)' + SEP +
                      'We sequenced both parents and one offspring of each to high coverage (40x)' + SEP +
                      'After filtering, we found nine de novo mutations across the three offspring.' + SEP +
                      'assuming three years per generation',
         quote_design_location='full text',
         via='NCBI PMC efetch (author manuscript), PMC6443041', direct='yes', verified='yes', elsewhere='',
         seed_analysis='yes', seed_file='yes', authors_db='yes', summary='yes',
         notes='No species-specific rate is given. The seed dataset files this estimate under the species label "Amphilophus", which is the Neotropical Midas cichlid genus of Recknagel et al. 2013 and not a Lake Malawi genus.'),
    dict(key='kwon2022', species=['Betta splendens'], label='Betta splendens', common_name='Siamese fighting fish (ornamental)', taxon_group='fish',
         method='parent-offspring trio and quartet, whole-genome sequencing', design_class='trio_pedigree_WGS',
         mu='3.75e-9', lo='9.05e-10', hi='9.39e-9', interval_type='95% CI', mu_basis='as reported',
         n='1 trio and 1 quartet (3 offspring)', n_dnm='', gt='', mu_year='', per_year_note='',
         doi='10.1126/sciadv.abm4950', year=2022, source_type='journal article', short='Kwon et al. 2022, Sci Adv',
         quote='we sequenced an ornamental trio and a quartet to >30× coverage and found the mutation rate to be 3.75 × 10−9/base pair (bp) per generation [95% confidence interval (CI): 9.05 × 10−10 to 9.39 × 10−9].',
         quote_location='full text', quote_design='', quote_design_location='',
         via='Europe PMC full-text XML, PMC8906746', direct='yes', verified='yes', elsewhere='',
         seed_analysis='no', seed_file='no', authors_db='yes', summary='yes',
         notes='Published 9 March 2022, before the seed paper\'s search date (21 September 2022), but absent from the paper-time dataset; the rate is in the body of a genome paper, not in its abstract. The source says wild generation time is unknown ("betta in captivity are bred at around 7 months of age").'),
    dict(key='zhang2023', species=['Pungitius pungitius'], label='Pungitius pungitius', common_name='nine-spined stickleback (two Baltic marine populations)', taxon_group='fish',
         method='parent-offspring trios in 2- and 3-generation pedigrees, whole-genome sequencing', design_class='trio_pedigree_WGS',
         mu='4.56e-9', lo='4.01e-9', hi='5.12e-9', interval_type='95% CI', mu_basis='as reported (both populations combined)',
         n='106 trios (54 and 52 in the two populations)', n_dnm='308', gt=2, mu_year='2.28e-9',
         per_year_note='reported by the source (CI 2.01e-9 to 2.56e-9), assuming a generation time of 2 years',
         doi='10.1093/molbev/msad192', year=2023, source_type='journal article', short='Zhang et al. 2023, Mol Biol Evol',
         quote='Combining all the statistics above, the final estimate of single-nucleotide germline mutation rate was 4.56 × 10−9/bp/generation (95% confidence interval [CI]: 4.01–5.12 × 10−9).',
         quote_location='full text',
         quote_design='Hence, the number of trios (i.e., groups of two parents and their offspring) for POR and TVA were 54 and 52, respectively.' + SEP +
                      'There was no significant difference in DNM rate between the two populations (POR: 4.83 × 10−9, CI: 4.09–5.56 × 10−9 and TVA: 4.29 × 10−9, CI: 3.45–5.13 × 10−9;' + SEP +
                      'This translates to a yearly DNM rate of 2.28 × 10−9/bp/year (CI: 2.01–2.56 × 10−9/bp/year) assuming a generation time of 2 years.',
         quote_design_location='full text',
         via='Europe PMC full-text XML, PMC10503787', direct='yes', verified='yes', elsewhere='',
         seed_analysis='no', seed_file='yes', authors_db='yes', summary='yes',
         notes='The bioRxiv version (two rows, 4.64e-9 and 4.08e-9) was in the paper-time file but removed by the authors\' script before analysis; the journal values are 4.83e-9 and 4.29e-9 per population.'),
    dict(key='lin2023', species=['Poecilia reticulata'], label='Poecilia reticulata', common_name='guppy', taxon_group='fish',
         method='parent-offspring trios in three laboratory families, whole-genome sequencing', design_class='trio_pedigree_WGS',
         mu='1.35e-8', lo='', hi='', interval_type='none given in the main text', mu_basis='as reported (average over three families)',
         n='30 trios (3 families, 10 offspring each)', n_dnm='', gt=0.25, mu_year='',
         per_year_note='the source gives the generation time as 3 months and reports no per-year rate',
         doi='10.1101/gr.277936.123', year=2023, source_type='journal article', short='Lin et al. 2023, Genome Res',
         quote='Overall, our estimate of the germline DNM rate, 1.35 × 10−8,',
         quote_location='full text',
         quote_design='We resequenced 36 individuals from three guppy pedigrees, each including unrelated parents, five sons, and five daughters' + SEP +
                      'with an average DNM rate of 0.60 × 10−8, 2.90 × 10−8, and 0.56 × 10−8 per nucleotide per generation in Fam1, Fam2, and Fam3, respectively' + SEP +
                      'short generation time (3 mo)',
         quote_design_location='full text',
         via='Europe PMC full-text XML, PMC10547258', direct='yes', verified='yes', elsewhere='',
         seed_analysis='no', seed_file='yes', authors_db='yes', summary='yes',
         notes='The average is driven by one family (2.90e-8); the other two are 0.60e-8 and 0.56e-8. The bioRxiv version was in the paper-time file without a rate and with the comment "suspcious", and was removed before analysis; the authors\' 2026 file keeps the comment "? Valid?".'),
    dict(key='burda2023', species=['Poecilia reticulata'], label='Poecilia reticulata', common_name='guppy', taxon_group='fish',
         method='parent-offspring pedigree, whole-genome sequencing, molecular validation of candidate mutations', design_class='trio_pedigree_WGS',
         mu='', lo='', hi='', interval_type='', mu_basis='published value not opened (see notes)',
         n='4 parents and 20 offspring', n_dnm='', gt='', mu_year='', per_year_note='',
         doi='10.1111/1755-0998.13841', year=2023, source_type='journal article', short='Burda & Konczal 2023, Mol Ecol Resour',
         quote='We sequenced 4 parents and 20 offspring, followed by screening their genomes for de novo mutations.',
         quote_location='abstract',
         quote_design='The guppy mutation rate (µ = 3.44 × 10-9 per site per generation) is among the lowest directly estimated mutation rates in vertebrates.',
         quote_design_location='abstract of the first preprint version (Authorea, doi:10.22541/au.165941824.49093906/v1, 2022)',
         via='Europe PMC abstract records MED:37486035 and PPR:PPR527917; publisher PDF and Authorea PDF both returned HTTP 403',
         direct='yes', verified='no',
         elsewhere='2.90e-9 (1.92e-9 to 3.88e-9; 21 mutations) in Wang & Obbard\'s database v20261026; 2.9e-09 with 20 trios in Wang et al. 2026 Table S1; 3.44e-9 in the 2022 preprint abstract',
         seed_analysis='no', seed_file='no', authors_db='yes', summary='no',
         notes='NOT VERIFIED: the published abstract contains no rate and the full text could not be opened. The row records that a direct estimate exists for this species; the rate column is left empty on purpose.'),
    dict(key='sendellprice2023', species=['Hemiscyllium ocellatum'], label='Hemiscyllium ocellatum', common_name='epaulette shark', taxon_group='fish',
         method='parent-offspring pedigree (one family), whole-genome sequencing, Sanger validation', design_class='trio_pedigree_WGS',
         mu='7e-10', lo='1.4e-10', hi='1.41e-9', interval_type='95% CI (Poisson)', mu_basis='as reported (corrected for a 3.9% false-negative rate)',
         n='2 parents and 9 offspring', n_dnm='5', gt='', mu_year='', per_year_note='',
         doi='10.1038/s41467-023-42238-x', year=2023, source_type='journal article', short='Sendell-Price et al. 2023, Nat Commun',
         quote='By correcting for the estimated false negative rate, we obtain 7 × 10−10 mutations per base pair per generation (95% CI: 1.4–14.1 × 10−10, assuming that the mutations are Poisson distributed).',
         quote_location='full text',
         quote_design='we generated 10X Genomics linked-reads sequencing data for nine F1 progeny' + SEP + '(5/(2 × 3,691,810,944) = 6.8 × 10−10)',
         quote_design_location='full text',
         via='Europe PMC full-text XML, PMC10587355', direct='yes', verified='yes', elsewhere='',
         seed_analysis='no', seed_file='no', authors_db='yes', summary='yes',
         notes='The only cartilaginous fish. Five mutations in total, so the interval spans a factor of ten.'),
    dict(key='zhang2025', species=['Gasterosteus aculeatus'], label='Gasterosteus aculeatus', common_name='three-spined stickleback (Baltic marine)', taxon_group='fish',
         method='parent-offspring trios in four families, whole-genome sequencing', design_class='trio_pedigree_WGS',
         mu='5.11e-9', lo='4.08e-9', hi='6.14e-9', interval_type='95% CI', mu_basis='as reported',
         n='40 trios (4 families, 10 offspring each)', n_dnm='115', gt=3, mu_year='1.70e-9',
         per_year_note='reported by the source, assuming a generation time of 3 years',
         doi='10.1038/s41437-025-00767-9', year=2025, source_type='journal article', short='Zhang et al. 2025, Heredity',
         quote='The overall average per-generation point DNM rate was estimated to be µ = 5.11 × 10−9/bp/gen (95% confidence interval: 4.08–6.14 × 10−9/bp/gen, with zero-inflated method being 5.07 × 10−9/bp/gen)',
         quote_location='full text',
         quote_design='Forty-eight samples belonging to four pedigrees of unrelated parents, each with 10 full-sib offspring, were whole-genome resequenced.' + SEP +
                      '115 unique de novo mutations (DNMs) were detected' + SEP +
                      'Assuming a generation time of 3 years for the marine three-spined sticklebacks, the yearly mutation rate would be, on average, 1.70 × 10−9/bp/year.',
         quote_design_location='full text',
         via='Europe PMC full-text XML, PMC12218844', direct='yes', verified='yes', elsewhere='',
         seed_analysis='no', seed_file='no', authors_db='yes', summary='yes', notes=''),
    dict(key='wang2026', species=['Oreonectes platycephalus'], label='Oreonectes platycephalus', common_name='flat-headed loach', taxon_group='fish',
         method='parent-offspring trios (one family), long- and short-read whole-genome sequencing, Sanger validation', design_class='trio_pedigree_WGS',
         mu='5.23e-9', lo='4.52e-9', hi='5.92e-9', interval_type='95% CI (as listed in the source\'s Table S7)', mu_basis='as reported (mean of the three best hybrid-data approaches)',
         n='6 trios (2 parents and 6 offspring)', n_dnm='26', gt='', mu_year='', per_year_note='',
         doi='10.1038/s41437-026-00852-7', year=2026, source_type='journal article', short='Wang et al. 2026, Heredity',
         quote='We identified a total of 26 DNMs in the loach pedigree with the de novo germline mutation rate of 5.23 × 10−9 /bp/generation',
         quote_location='full text',
         quote_design='pedigree consisting of two parents and six offspring' + SEP +
                      'Table S7 row: Oreonectes platycephalus | Flat-headed loach | 5.23 | 4.52 | 5.92 | Sanger sequencing | This study',
         quote_design_location='full text and supplementary table (Table S7, units of 1e-9)',
         via='Europe PMC full-text XML and supplementary files, PMC13354566', direct='yes', verified='yes', elsewhere='',
         seed_analysis='no', seed_file='no', authors_db='yes', summary='yes',
         notes='The per-approach intervals in the source\'s Table S6 are wider (3.93 to 6.43 e-9) than the interval in its Table S7.'),
    dict(key='zhang2026', species=['Pungitius pungitius'], label='Pungitius pungitius', common_name='nine-spined stickleback (eight populations)', taxon_group='fish',
         method='parent-offspring trios, whole-genome sequencing', design_class='trio_pedigree_WGS',
         mu='', lo='1.60e-9', hi='6.99e-9', interval_type='range of population rates (not a confidence interval)', mu_basis='the abstract gives a range over eight populations and no single rate',
         n='364 trios (8 populations)', n_dnm='', gt='', mu_year='', per_year_note='',
         doi='10.64898/2026.07.31.741990', year=2026, source_type='preprint (bioRxiv)', short='Zhang et al. 2026, bioRxiv',
         quote='While the range of variation in mutation rates across populations spanned more than a 4-fold range (µ = 1.60 - 6.99 × 10-9)',
         quote_location='abstract',
         quote_design='Using a large data set (n=364 trios) from eight nine-spined stickleback',
         quote_design_location='abstract',
         via='Europe PMC abstract record PPR:PPR1291782 and the bioRxiv API; the bioRxiv full text answered HTTP 429 and was not read',
         direct='yes', verified='abstract only',
         elsewhere='4.63e-9 (472 mutations) and 2.74e-9 (463 mutations) in Wang & Obbard\'s database v20261026',
         seed_analysis='no', seed_file='no', authors_db='yes', summary='no',
         notes='Same species as Zhang et al. 2023, so it adds no species. Not peer reviewed. Population-level rates were not read from the full text.'),
    dict(key='tian2026', species=['Cyprinodon diabolis'], label='Cyprinodon diabolis', common_name='Devils Hole pupfish', taxon_group='fish',
         method='mutations in autozygous segments from recent inbreeding, whole-genome sequencing (no parent-offspring trios)', design_class='autozygosity',
         mu='8.09e-9', lo='', hi='', interval_type='none given in the abstract', mu_basis='as reported',
         n='not stated in the abstract (adults and embryos)', n_dnm='', gt='', mu_year='', per_year_note='',
         doi='10.64898/2026.01.11.698928', year=2026, source_type='preprint (bioRxiv)', short='Tian et al. 2026, bioRxiv',
         quote='Our estimate of 8.09 x 10-9 per base pair per generation was higher than the mean rate for actinopterygian fishes of 5.97 x 10-9 (95% CI: 4.39 x 10-9 - 7.55 x 10-9)',
         quote_location='abstract',
         quote_design='We estimated germline mutation rates in adults and embryos that died prematurely using autozygous segments due to recent inbreeding events.',
         quote_design_location='abstract',
         via='bioRxiv API (abstracts of versions 1 and 2, identical on this point) and Europe PMC record PPR:PPR1227198; the bioRxiv full text answered HTTP 429 and was not read',
         direct='borderline', verified='abstract only', elsewhere='',
         seed_analysis='no', seed_file='no', authors_db='no', summary='no',
         notes='BORDERLINE: not a trio, pedigree or mutation-accumulation design. The seed dataset does file human autozygosity and identity-by-descent studies under "PO" (Campbell et al. 2012, Narasimhan et al. 2017), so by the seed\'s own convention this would count. Not peer reviewed. Absent from the authors\' October 2026 file.'),
]


def bergeron_rows():
    d = os.path.join(ROOT, 'data')
    st2 = list(csv.DictReader(open(os.path.join(d, 'bergeron2023_ST2_fish_reptile_trios.csv'), encoding='utf-8')))
    st9 = list(csv.DictReader(open(os.path.join(d, 'bergeron2023_ST9_fish_reptile_species.csv'), encoding='utf-8')))
    st8 = {r['Species name']: r for r in csv.DictReader(open(os.path.join(d, 'bergeron2023_ST8_fish_rows.csv'), encoding='utf-8'))}
    rows = []
    for s in st9:
        sp = s['Species name'].replace('_', ' ')
        trios = [t for t in st2 if t['Species name'] == s['Species name']]
        rates = [float(t['Mutation rate per site per generation (m_generation)']) for t in trios]
        mean = sum(rates) / len(rates)
        n_dnm = sum(int(float(t['Number of de novo candidates'])) for t in trios)
        q2 = '; '.join(f"{t['Sample ID']} {t['Mutation rate per site per generation (m_generation)']}" for t in trios)
        quote = (f"Supplementary Table 2, column 'Mutation rate per site per generation (m_generation)', rows for {s['Species name']}: {q2}")
        qd = (f"Supplementary Table 2, column 'Number of de novo candidates': " + '; '.join(f"{t['Sample ID']} {t['Number of de novo candidates']}" for t in trios) + SEP +
              f"Supplementary Table 9, row {s['Species name']}: 'Taxonomic order' {s['Taxonomic order']}; 'Generation time (years)' {s['Generation time (years)']}; "
              f"'Average yearly mutation rate (m_yearly)' {s['Average yearly mutation rate (m_yearly)']}")
        lo = hi = ''
        itype = 'none tabulated for the observed species mean'
        if sp in st8:
            lo, hi = st8[sp]['Lower CI'], st8[sp]['Higher CI']
            itype = '95% CI (binomial), from Supplementary Table 8'
            qd += SEP + (f"Supplementary Table 8, row {sp}: 'Estimated mutation rate per generation m_generation' "
                         f"{st8[sp]['Estimated mutation rate per generation m_generation']}; 'Lower CI' {lo}; 'Higher CI' {hi}")
        mod = s['Modeled rate per generation (m_generation_modeled)']
        note = ''
        if s['Taxonomic order'] != (TAX[sp].get('order') or ''):
            note = f"The source's table gives the order as {s['Taxonomic order']}. "
        gts = {t['Generation time when no parental ages'] for t in trios if t['Generation time when no parental ages']}
        if gts and {float(g) for g in gts} != {float(s['Generation time (years)'])}:
            note += (f"Supplementary Table 2 divides by a generation time of {', '.join(sorted(gts))} y for the per-trio yearly rate, "
                     f"while Supplementary Table 9 lists {s['Generation time (years)']} y. ")
        rows.append(dict(
            key='bergeron2023', species=[sp], label=sp, common_name=s['Common name'],
            taxon_group='fish' if s['Taxonomic group'] == 'Fish' else 'reptile',
            method='parent-offspring trios, whole-genome sequencing (one pipeline across 68 vertebrate species)', design_class='trio_pedigree_WGS',
            mu=(fmt(mean, 4) if len(rates) > 1 else fmt(rates[0], 3)), lo=(float(lo) if lo else ''), hi=(float(hi) if hi else ''), interval_type=itype,
            mu_basis=(f'mean of the {len(rates)} per-trio rates in Supplementary Table 2, computed here' if len(rates) > 1 else 'the single per-trio rate in Supplementary Table 2'),
            n=f'{len(trios)} trio' + ('' if len(trios) == 1 else 's'), n_dnm=str(n_dnm), gt=float(s['Generation time (years)']),
            mu_year=float(s['Average yearly mutation rate (m_yearly)']),
            per_year_note='Supplementary Table 9 average of per-trio yearly rates (per-generation rate divided by weighted parental age, or by generation time where ages are unknown)',
            mod=(float(mod) if mod else ''), mod_lo=(float(s['Modeled rate per generation lower']) if mod else ''), mod_hi=(float(s['Modeled rate per generation upper']) if mod else ''),
            doi='10.1038/s41586-023-05752-y', year=2023, source_type='journal article', short='Bergeron et al. 2023, Nature',
            quote=quote, quote_location='supplementary table', quote_design=qd, quote_design_location='supplementary table',
            via='Europe PMC supplementary files of PMC9995274 (41586_2023_5752_MOESM5_ESM.xlsx)', direct='yes', verified='yes', elsewhere='',
            seed_analysis='yes', seed_file='yes', authors_db='yes', summary='yes', notes=note.strip()))
    return rows


def main():
    recs = MANUAL + bergeron_rows()
    group_rank = {'amphibian': 0, 'reptile': 1, 'fish': 2}
    out = []
    for r in recs:
        order, onote = order_of(r['species'])
        out.append({
            'taxon_group': r['taxon_group'], 'class': cls_of(r['species']), 'order': order, 'order_note': onote,
            'species': r['label'], 'common_name': r['common_name'], 'n_species_covered': len(r['species']), 'method': r['method'],
            'design_class': r['design_class'], 'mu_per_site_per_generation': fmt(r['mu']), 'mu_ci_low': fmt(r['lo']), 'mu_ci_high': fmt(r['hi']),
            'interval_type': r['interval_type'], 'mu_basis': r['mu_basis'], 'n_trios_or_offspring': r['n'], 'n_de_novo_mutations': r['n_dnm'],
            'generation_time_years': fmt(r['gt']), 'mu_per_site_per_year': fmt(r['mu_year']), 'per_year_note': r['per_year_note'],
            'mu_modelled_per_generation': fmt(r.get('mod', '')), 'mu_modelled_low': fmt(r.get('mod_lo', '')), 'mu_modelled_high': fmt(r.get('mod_hi', '')),
            'source_doi': r['doi'], 'year': r['year'], 'source_type': r['source_type'], 'source_short': r['short'],
            'quote': r['quote'], 'quote_location': r['quote_location'], 'quote_design': r['quote_design'],
            'quote_design_location': r['quote_design_location'], 'source_opened_via': r['via'],
            'counts_as_direct_estimate': r['direct'], 'value_verified_in_primary': r['verified'],
            'mu_reported_elsewhere_unverified': r['elsewhere'], 'in_seed_analysis_set': r['seed_analysis'], 'in_seed_file': r['seed_file'],
            'in_authors_db_v20261026': r['authors_db'], 'used_in_class_summary': r['summary'], 'notes': r['notes'],
        })
    out.sort(key=lambda x: (group_rank[x['taxon_group']], x['class'], x['year'], x['source_doi'], x['species']))
    counters = {}
    for x in out:
        p = {'reptile': 'R', 'fish': 'F', 'amphibian': 'A'}[x['taxon_group']]
        counters[p] = counters.get(p, 0) + 1
        x['est_id'] = f'{p}{counters[p]:02d}'
    with open(os.path.join(ROOT, 'estimates.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for x in out:
            w.writerow(x)
    print('rows written:', len(out), {k: v for k, v in counters.items()})


if __name__ == '__main__':
    main()
