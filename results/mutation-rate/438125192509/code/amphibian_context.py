#!/usr/bin/env python
"""Which mutation rate do recent amphibian genomics papers assume? Nine open-access papers (2023 to 2026) found by the
full-text searches 'amph_ft_pergen' and 'amph_ft_phr2' were opened; this script writes their statements to
data/amphibian_papers_assumed_rates.csv and prints the spread of the assumed per-generation values.

Usage:  python code/amphibian_context.py

None of these papers measures a mutation rate. The table is evidence about the gap, not a set of estimates.
The quotations are re-checked against Europe PMC by code/check_quotes.py.
"""
import csv, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ROWS = [
    dict(doi='10.1038/s42003-024-06347-7', epmc_id='PMC11127999', journal='Communications Biology', published='2024-05-25', taxon='music frogs (Nidirana)',
         per_generation='7.76e-10', per_year='', basis='taken from the Tibetan frog genome paper (Sun et al. 2015)',
         quote='In the Stairway Plot 2 analysis, the mutation rate per site per generation was set as 7.76e-10'),
    dict(doi='10.1111/mec.70621', epmc_id='PMC13737449', journal='Molecular Ecology', published='2026-11-01', taxon='a tropical frog (Leptodactylidae)',
         per_generation='1.03e-09', per_year='', basis='earlier estimates within the family (Moran et al. 2024)',
         quote='We assumed a 3‐year generation time and a mutation rate of 1.03 × 10−9 substitutions per site per generation, following previous estimates of these parameters within the family Leptodactylidae (Moran et al. 2024).'),
    dict(doi='10.1186/s12864-025-12036-4', epmc_id='PMC12505570', journal='BMC Genomics', published='2025-10-07', taxon='Xenopus laevis',
         per_generation='2.05e-09', per_year='', basis='cites the Xenopus laevis genome paper (Session et al. 2016)',
         quote='The demographic analysis was scaled using a mutation rate of 2.05 × 10–9 per site per generation'),
    dict(doi='10.24272/j.issn.2095-8137.2025.210', epmc_id='PMC13425392', journal='Zoological Research', published='2026-03-01', taxon='Asian warty newts',
         per_generation='2.2e-09', per_year='', basis='cites Reilly (2009)',
         quote='assuming a generation time of three years (Funk et al., 1999) and a per-site, per-generation mutation rate of 2.2×10−9 (Reilly, 2009).'),
    dict(doi='10.1002/ece3.72805', epmc_id='PMC12812449', journal='Ecology and Evolution', published='2026-01-18', taxon='eastern woodland salamanders (Plethodon)',
         per_generation='5.97e-09', per_year='', basis='the mean of the eight fishes of Bergeron et al. 2023, used because no amphibian value exists',
         quote='Because mutation rate (per site, per generation) is unknown in amphibians, we used the mean rate for fishes of 5.97e‐09 (Bergeron et al. 2023).'),
    dict(doi='10.7150/jgen.125510', epmc_id='PMC12766079', journal='Journal of Genomics', published='2026-01-01', taxon='Myanmar puddle frog (Phrynoglossus myanhessei)',
         per_generation='6.0e-09', per_year='', basis='Xenopus laevis synonymous substitution rate times a 2-year generation time; a range of 0.5 to 1.0e-8 is also used',
         quote='this translates to a per-generation mutation rate of approximately 6.0 × 10⁻⁹ (0.6 × 10⁻⁸) substitutions per site per generation. However, because direct estimates for our study species are unavailable, and to account for variation in mutation rates among amphibians and vertebrates more broadly, we also considered a plausible range of 0.5-1.0 × 10⁻⁸ mutations per site per generation'),
    dict(doi='10.1016/j.isci.2023.108665', epmc_id='PMC10788218', journal='iScience', published='2023-12-12', taxon='Montseny brook newt (Calotriton arnoldi)',
         per_generation='3.08e-08', per_year='', basis='cites a phylogenetic study of Asian salamanders (Wu et al. 2013)',
         quote='We assumed 4-year generation times and a mutational rate of 3.08x10-8 substitutions per site per generation.'),
    dict(doi='10.1186/s12864-026-12957-8', epmc_id='PMC13281361', journal='BMC Genomics', published='2026-06-09', taxon='poison frog (Oophaga)',
         per_generation='', per_year='1e-09', basis='three cited sources; generation time of one year',
         quote='assuming a mutation rate of 1e − 9 mutations per site per year'),
    dict(doi='10.21203/rs.3.rs-8583504/v1', epmc_id='PPR1143693', journal='Research Square (preprint)', published='2026-01-16', taxon='common frog (Rana temporaria)',
         per_generation='', per_year='7.76e-10', basis='synonymous-site rate from the Tibetan frog Nanorana parkeri',
         quote='Mutation rate per synonymous site per year (0.776 × 10−9) was based on the Tibetan frog Nanorana parkeri'),
]


def spread():
    vals = sorted(float(r['per_generation']) for r in ROWS if r['per_generation'])
    return len(ROWS), len(vals), vals[0], vals[-1], vals[-1] / vals[0]


def main():
    cols = ['doi', 'epmc_id', 'journal', 'published', 'taxon', 'per_generation', 'per_year', 'basis', 'quote']
    with open(os.path.join(ROOT, 'data', 'amphibian_papers_assumed_rates.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(ROWS)
    n, k, lo, hi, ratio = spread()
    print(f'papers: {n}; with a per-generation value: {k}; lowest {lo:.3g}; highest {hi:.3g}; ratio {ratio:.1f}')


if __name__ == '__main__':
    main()
