"""The exact Entrez queries used for the harvest. Imported by harvest.py and verify.py."""

DB = "nuccore"

# Q1: Anaplasma platys sensu stricto -- every nucleotide record assigned to the
# species taxon (NCBI taxid 949, whose synonyms include "Ehrlichia platys").
Q1 = '"Anaplasma platys"[Organism]'

# Q2: records *described* as A. platys-like. Entrez splits the hyphenated phrase,
# so both spellings are unioned to be safe; this picks up records filed under
# "Anaplasma sp.", "Candidatus Anaplasma ...", etc. whose definition, strain or
# isolate text calls them A. platys-like.
Q2 = '("Anaplasma platys-like"[All Fields]) OR ("platys-like"[All Fields])'

# The harvest set.
QUNION = "(%s) OR (%s)" % (Q1, Q2)

# Sensitivity set, reported but not merged into the main table: the closest named
# relative discussed by the review's phylogeny.
Q3_CINENSIS = '"Anaplasma cinensis"[All Fields]'

ALL = [("Q1_platys_organism", Q1),
       ("Q2_platys_like", Q2),
       ("QUNION_harvest", QUNION),
       ("Q3_cinensis_sensitivity", Q3_CINENSIS)]
