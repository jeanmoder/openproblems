#!/bin/sh
# Full pipeline, in order. WORK is scratch (holds ~63 MB of GenBank XML and the
# sequences); OUT holds the published tables. PY must be a Python 3 with
# biopython, numpy and scipy. No external aligner and no NCBI API key are used;
# E-utilities are called at most 2.5 requests/second with a generic tool name
# and no email address.
set -e
PY=${PY:-python3}
WORK=${WORK:?set WORK to a scratch directory}
OUT=${OUT:?set OUT to the output directory}
mkdir -p "$WORK" "$OUT"
cd "$(dirname "$0")"

# 0. the open-access review, for its Table 1 / Table 2 positives
mkdir -p "$WORK/lit/review"
curl -s -A "research-script/1.0" \
  "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13020140/fullTextXML" \
  -o "$WORK/lit/review/PMC13020140.xml"
$PY -I xml2txt.py "$WORK/lit/review/PMC13020140.xml" "$WORK/lit/review_text.txt"

# 1. harvest: Q1 (organism = A. platys) U Q2 (described as A. platys-like)
$PY -I harvest.py "$WORK"
$PY -I parse.py   "$WORK"          # -> records.csv, used to build the panels
$PY -I survey.py  "$WORK" > "$WORK/survey.txt"   # metadata vocabulary
$PY -I audit.py   "$WORK" > "$WORK/audit.txt"    # parse audit

# 2. the identity screen: Q4 (accessions the review cites) + Q5 (marker pools)
$PY -I harvest2.py  "$WORK"
$PY -I screen.py    "$WORK"
$PY -I calibrate.py "$WORK"        # thresholds from the named-outgroup ceiling

# 3. the final table: core + identity-extended
$PY -I build.py "$WORK"

# 4. wildlife and human hosts the review reports positive (Q6), same screen
$PY -I harvest3.py   "$WORK"
$PY -I screen_wild.py "$WORK" "$OUT"

# 5. the map and the gap table
$PY -I maps.py "$WORK" "$OUT"

# 6. haplotypes and the host-association tests
$PY -I haplo.py      "$WORK" "$OUT"              # whole A. platys complex
$PY -I haplo.py      "$WORK" "$OUT" platys_ss    # organism = A. platys only
$PY -I resolution.py "$WORK" "$OUT"
$PY -I resolution.py "$WORK" "$OUT" platys_ss
$PY -I label_spread.py "$WORK" "$OUT"

# 7. how much can a short 16S amplicon discriminate?
$PY -I probe_16s_power.py "$WORK"

# 8. publishable artefacts + claims.json
$PY -I emit_out.py "$WORK" "$OUT"

# 9. check
cd "$OUT" && $PY -I verify.py
