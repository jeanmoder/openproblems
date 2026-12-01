"""Pairwise identity helpers built only on Biopython's PairwiseAligner.
No external aligner is used anywhere in this analysis.
"""
from Bio import Align

_aln = Align.PairwiseAligner()
_aln.mode = "local"
_aln.match_score = 1.0
_aln.mismatch_score = -1.0
_aln.open_gap_score = -3.0
_aln.extend_gap_score = -1.0

_glob = Align.PairwiseAligner()
_glob.mode = "global"
_glob.match_score = 1.0
_glob.mismatch_score = -1.0
_glob.open_gap_score = -3.0
_glob.extend_gap_score = -1.0
_glob.target_end_gap_score = 0.0
_glob.query_end_gap_score = 0.0


def clean(s):
    return "".join(c for c in s.upper() if c in "ACGTN")


def local_identity(a, b):
    """(identity, aligned_columns, matches) of the best local alignment."""
    if not a or not b:
        return 0.0, 0, 0
    al = _aln.align(a, b)[0]
    c = al.counts()
    cols = c.identities + c.mismatches + c.gaps
    if cols == 0:
        return 0.0, 0, 0
    return c.identities / cols, cols, c.identities


def overlap_span(a, b):
    """Semi-global alignment: returns (identity, aligned_columns, target_slice,
    query_slice) using end-gap-free global alignment, i.e. the overlap of the
    two amplicons."""
    if not a or not b:
        return 0.0, 0, None, None
    al = _glob.align(a, b)[0]
    c = al.counts()
    # trim leading/trailing columns where either sequence has an end gap
    ta, qa = al.aligned[0], al.aligned[1]
    if len(ta) == 0:
        return 0.0, 0, None, None
    tslice = (int(ta[0][0]), int(ta[-1][1]))
    qslice = (int(qa[0][0]), int(qa[-1][1]))
    cols = c.identities + c.mismatches + c.gaps
    return (c.identities / cols if cols else 0.0), cols, tslice, qslice
