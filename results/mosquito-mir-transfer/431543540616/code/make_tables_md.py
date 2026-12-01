"""Markdown tables for RESULT.md, generated from the summary tables so that no number is typed by hand.
Usage: python -I make_tables_md.py OUT_DIR > tables.md"""
import sys, os
import pandas as pd

D = os.path.join(sys.argv[1], "data")
b = pd.read_csv(os.path.join(D, "baseline_summary.csv"))
c = pd.read_csv(os.path.join(D, "curve_summary.csv"))
pl = pd.read_csv(os.path.join(D, "plateau.csv"))
dc = pd.read_csv(os.path.join(D, "diversity_contrasts.csv"))
dg = pd.read_csv(os.path.join(D, "diagnostics_summary.csv"))
bb = pd.read_csv(os.path.join(D, "testbatch_bootstrap.csv"))
pc = pd.read_csv(os.path.join(D, "testbatch_paired_contrasts.csv"))
qc = pd.read_csv(os.path.join(D, "qc_variant_counts.csv"))
T = "Glasgow_1635_with_duplicates"
STR = {"pooled": "source + k", "weighted": "source + k, up-weighted", "target_only": "k target only"}


def cell(r, f1=False):
    s = "%.3f [%.3f, %.3f]" % (r["acc_mean"], r["acc_p2.5"], r["acc_p97.5"])
    return s + (" / %.3f" % r["f1_mean"] if f1 else "")


def brow(protocol, model, strategy=None, n_add=None, n_pc=8, tset=T):
    d = b[(b.protocol == protocol) & (b.model == model) & (b.n_pc == n_pc)]
    if strategy:
        d = d[d.strategy == strategy]
    if n_add is not None:
        d = d[d.n_add == n_add]
    if tset and protocol != "within_Ifakara_random5" and not protocol.startswith("within"):
        d = d[d.target_set == tset]
    return d.iloc[0]


print("### T1. Baseline check (8 PCA scores unless stated; Glasgow = the 1635 files that pass cleaning)\n")
print("| quantity | paper (Table 1) | here: mean accuracy [range or central 95% of draws] |")
print("|---|---|---|")
runs_b = pd.read_csv(os.path.join(D, "runs_baseline.csv.gz"))
for model, label, paper in (("GB", "boosted trees on PCA", "0.90 (XGB-4)"), ("MLP", "MLP on PCA", "0.91 (MLP-1)")):
    v = runs_b[(runs_b.protocol == "within_Ifakara_random5") & (runs_b.n_pc == 8) & (runs_b.model == model)].acc
    print("| within Ifakara, 5-fold random CV, %s | %s | %.3f [folds %.3f to %.3f] |" % (label, paper, v.mean(), v.min(), v.max()))
v = runs_b[(runs_b.protocol == "within_Ifakara_by_collection_date5") & (runs_b.n_pc == 8) & (runs_b.model == "GB")].acc
print("| within Ifakara, 5 folds of whole collection dates, boosted trees on PCA | not reported | %.3f [folds %.3f to %.3f] |" % (v.mean(), v.min(), v.max()))
g = dg[(dg.block == "D1_within_site_cv") & (dg.site == "Ifakara_cohort") & (dg.protocol == "random5") & (dg.features == "full_spectrum") & (dg.model == "GB")]
print("| within Ifakara, 5-fold random CV, boosted trees on the full spectrum | 0.92 (XGB-1) | %.3f |" % g.acc_mean.mean())
print("| Ifakara -> Glasgow, no Glasgow spectra | 0.48 (XGB-4), 0.58 (MLP-1), 0.46 (CNN-1) | GB %.3f, MLP %.3f, LR %.3f |" % (
    brow("source_only", "GB").acc_mean, brow("source_only", "MLP").acc_mean, brow("source_only", "LR").acc_mean))
for n_add, paper in ((33, "0.98 (XGB-6), 0.97 (MLP-3), 1.00 (CNN-2)"), (82, "0.97 (XGB-7), 0.96 (MLP-4), 0.96 (CNN-3)")):
    parts = []
    for model in ("GB", "MLP", "LR"):
        for strategy in ("pooled", "target_only"):
            r = brow("paper_style_random_split", model, strategy, n_add)
            parts.append("%s, %s: %.3f [%.3f, %.3f]" % (model, STR[strategy].replace("k", str(n_add)), r.acc_mean, r["acc_p2.5"], r["acc_p97.5"]))
    print("| + %d random Glasgow spectra (%d%%), test on the other %d | %s | %s |" % (n_add, 2 if n_add == 33 else 5, 1635 - n_add, paper, "; ".join(parts)))

for cfg, title in (("I2G_main", "T2. Main learning curve: Ifakara -> Glasgow, held-out Glasgow batches (738 test spectra, 16 date-linked groups)"),
                   ("I2G_randomsplit", "T3. Same, but the Glasgow test set is a random half (transfer and test spectra share batches)"),
                   ("G2I_main", "T4. Reverse direction: Glasgow -> all Ifakara laboratory spectra, held-out batches (4442 test spectra, 2 date-linked groups)")):
    d = c[(c.config == cfg) & (c.split_seed == 0)]
    combos = [("LR", "target_only"), ("GB", "target_only"), ("GB", "pooled"), ("LR", "pooled")]
    if cfg != "I2G_randomsplit":
        combos.insert(3, ("GB", "weighted"))
    print("\n### %s\n" % title)
    print("Cells: mean accuracy [central 95%% of resamples] / mean macro-F1. %d resamples per k.\n" % int(d[(d.k > 0)].n_runs.max()))
    print("| k per class | " + " | ".join("%s, %s" % (m, STR[s]) for m, s in combos) + " |")
    print("|---|" + "---|" * len(combos))
    for k in sorted(d.k.unique(), key=lambda v: (v < 0, v)):
        cells = []
        for m, s in combos:
            r = d[(d.model == m) & (d.strategy == s) & (d.k == k)]
            if len(r) == 0 and k == 0:
                r = d[(d.model == m) & (d.strategy == "pooled") & (d.k == 0)]
                cells.append("(no target data)" if s != "pooled" else "-")
                continue
            if len(r) == 0:
                cells.append("-"); continue
            r = r.iloc[0]
            cells.append(("%.3f / %.3f" % (r.acc_mean, r.f1_mean)) if r.n_runs == 1 else cell(r, True))
        label = ("whole pool (%d spectra)" % int(d[d.k == -1].n_target_mean.iloc[0])) if k == -1 else str(k)
        print("| %s | %s |" % (label, " | ".join(cells)))

print("\n### T5. Smallest k from which mean accuracy stays within a margin of its value at k = 200\n")
print("| setting | model, strategy | accuracy at k=0 | at k=200 | whole pool | k within 0.02 | k within 0.01 |")
print("|---|---|---|---|---|---|---|")
for cfg, name in (("I2G_main", "Ifakara -> Glasgow, held-out batches"), ("I2G_randomsplit", "Ifakara -> Glasgow, random split"),
                  ("I2G_pc30", "Ifakara -> Glasgow, held-out batches, 30 PCA scores")):
    for m, s in (("LR", "target_only"), ("GB", "target_only"), ("GB", "pooled")):
        r = pl[(pl.config == cfg) & (pl.model == m) & (pl.strategy == s) & (pl.split_seed == 0)].iloc[0]
        k0 = c[(c.config == cfg) & (c.model == m) & (c.strategy == "pooled") & (c.k == 0)].acc_mean.iloc[0]
        print("| %s | %s, %s | %.3f | %.3f | %.3f | %d | %d |" % (name, m, STR[s], k0, r.acc_at_k_max, r.acc_whole_pool, r["k_within_0.02"], r["k_within_0.01"]))

print("\n### T6. Four other pool/test partitions of the Glasgow batches (15 resamples each)\n")
a = c[(c.config == "I2G_altsplits")]
print("| partition | LR, source only (k=0) | LR, k target only: k=20 | k=200 | GB, k target only: k=20 | k=200 | GB, source + k: k=200 |")
print("|---|---|---|---|---|---|---|")
for sd in sorted(a.split_seed.unique()):
    f = lambda m, s, k: a[(a.split_seed == sd) & (a.model == m) & (a.strategy == s) & (a.k == k)].acc_mean.iloc[0]
    print("| %d | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f |" % (sd, f("LR", "pooled", 0), f("LR", "target_only", 20), f("LR", "target_only", 200),
                                                         f("GB", "target_only", 20), f("GB", "target_only", 200), f("GB", "pooled", 200)))

print("\n### T7. Diversity of the added Glasgow spectra (held-out batches; models trained on the k target spectra only; 40 resamples)\n")
print("Cells: difference in mean accuracy [95% bootstrap interval over resamples].\n")
print("| contrast | model | k=5 | k=10 | k=20 |")
print("|---|---|---|---|---|")
for contrast, name in (("many_dates minus one_date", "several collection dates minus one date"), ("all_ages minus one_age", "all ages of the class minus one age"),
                       ("all_status minus one_status", "all three feeding statuses minus one")):
    for m in ("LR", "GB"):
        cells = []
        for k in (5, 10, 20):
            r = dc[(dc.contrast == contrast) & (dc.model == m) & (dc.strategy == "target_only") & (dc.k == k)].iloc[0]
            cells.append("%+.3f [%+.3f, %+.3f]" % (r["diff"], r.diff_lo, r.diff_hi))
        print("| %s | %s | %s |" % (name, m, " | ".join(cells)))
r = dc[(dc.strategy == "pooled")]
print("\nFor models trained on source + k target spectra the same contrasts lie between %+.3f and %+.3f." % (r["diff"].min(), r["diff"].max()))

print("\n### T8. Diversity of the Ifakara source set (held-out Glasgow batches; source + k target; 30 resamples)\n")
s_ = c[c.config == "I2G_sourcediv"]
print("| source set | n | GB k=0 | GB k=20 | GB k=100 | LR k=0 | LR k=20 | LR k=100 |")
print("|---|---|---|---|---|---|---|---|")
for src, name, n in (("cohort", "one sugar-fed cohort (the paper-like set)", 1720), ("multi_same_size", "same size and ages, drawn from all cohorts and statuses", 1720),
                     ("Ifakara_all", "all Ifakara laboratory An. arabiensis", 8454)):
    f = lambda m, k: s_[(s_.source == src) & (s_.model == m) & (s_.k == k)].acc_mean.iloc[0]
    print("| %s | %d | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f |" % (name, n, f("GB", 0), f("GB", 20), f("GB", 100), f("LR", 0), f("LR", 20), f("LR", 100)))

print("\n### T9. Within-insectary 5-fold cross-validation (all preprocessing fitted in the training folds)\n")
d1 = dg[dg.block == "D1_within_site_cv"].groupby(["site", "features", "model", "protocol"]).acc_mean.mean().unstack("protocol")
print("| insectary | features | model | random folds | folds of whole batches |")
print("|---|---|---|---|---|")
for site in ("Glasgow", "Ifakara_cohort"):
    for feat in ("PCA8", "PCA30", "full_spectrum", "SNV+PCA30", "SNV+full_spectrum"):
        for m in ("LR", "LR_ridge", "GB"):
            if (site, feat, m) in d1.index:
                r = d1.loc[(site, feat, m)]
                print("| %s | %s | %s | %.3f | %s |" % (site.replace("_", " "), feat.replace("_", " "), m.replace("_", " "), r["random5"],
                                                  "%.3f" % r["grouped5"] if pd.notna(r["grouped5"]) else "not run"))

print("\n### T10. Paper-style transfer with other inputs (33 or 82 random Glasgow spectra; mean accuracy over 20 draws unless stated)\n")
d2 = dg[dg.block != "D1_within_site_cv"]
print("| variant | model, strategy | no Glasgow spectra | + 33 | + 82 |")
print("|---|---|---|---|---|")
for block, feat, name in (("D2_full_spectrum", "full_spectrum", "full standardised spectrum (no PCA)"), ("D3_per_site_standardisation", "PCA8", "each insectary standardised on its own, 8 PCA scores"),
                          ("D4_SNV", "SNV+PCA8", "SNV per spectrum, 8 PCA scores"), ("D4_SNV", "SNV+PCA30", "SNV per spectrum, 30 PCA scores")):
    x = d2[(d2.block == block) & (d2.features == feat)]
    for (m, s), g in x[x.n_add > 0].groupby(["model", "strategy"]):
        so = x[(x.model == m) & (x.n_add == 0)]
        f = lambda n: g[g.n_add == n]
        note = "" if int(f(33).n_runs.iloc[0]) == 20 else " (%d draws)" % int(f(33).n_runs.iloc[0])
        print("| %s | %s, %s%s | %s | %.3f | %.3f |" % (name, m.replace("_", " "), STR[s].replace("k", "n"), note, "%.3f" % so.acc_mean.iloc[0] if len(so) and s == "pooled" else "-",
                                                    f(33).acc_mean.iloc[0], f(82).acc_mean.iloc[0]))

print("\n### T11. Uncertainty from the finite set of held-out batches (Ifakara -> Glasgow, 16 groups; bootstrap over groups)\n")
print("| quantity | LR | GB |")
print("|---|---|---|")
for s, k in (("pooled", 0), ("target_only", 20), ("target_only", 200), ("pooled", 200)):
    cells = []
    for m in ("LR", "GB"):
        r = bb[(bb.model == m) & (bb.strategy == s) & (bb.k == k)].iloc[0]
        cells.append("%.3f [%.3f, %.3f]" % (r.acc_mean, r.boot_lo, r.boot_hi))
    print("| accuracy, %s, k=%d | %s |" % (STR[s] if k else "source only", k, " | ".join(cells)))
for contrast in ("target_only k=200 minus pooled k=0", "target_only k=200 minus pooled k=200", "pooled k=200 minus pooled k=0", "target_only k=200 minus target_only k=20"):
    cells = []
    for m in ("LR", "GB"):
        r = pc[(pc.model == m) & (pc.contrast == contrast)].iloc[0]
        cells.append("%+.3f [%+.3f, %+.3f]" % (r["diff"], r.boot_lo, r.boot_hi))
    print("| difference, %s | %s |" % (contrast.replace("target_only", "target only").replace("pooled", "source + k"), " | ".join(cells)))
r = bb[(bb.model == "LR") & (bb.strategy == "target_only") & (bb.k == 200)].iloc[0]
print("\nPer-group accuracy at k=200 (LR, target only) ranges from %.3f to %.3f (median %.3f) over the 16 held-out groups." % (r.group_acc_min, r.group_acc_max, r.group_acc_median))

print("\n### T12. Spectra kept by the cleaning script under its published variants (paper: 1635 Glasgow, 1720 Ifakara)\n")
print("| thresholds | filter order | quartiles taken over | Glasgow kept (young / old) | Ifakara cohort kept |")
print("|---|---|---|---|---|")
for _, r in qc.iterrows():
    print("| %s | %s | %s | %d (%d / %d) | %d |" % (r.thresholds, r.filter_order, r.quartiles_over, r.glasgow_kept, r.glasgow_young, r.glasgow_old, r.ifakara_cohort_kept))
