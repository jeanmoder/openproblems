"""Write result.json from the summary tables (a different code path from verify.py, which goes back to the
per-run tables). Usage: python make_result_json.py OUT_DIR"""
import sys, os, json, hashlib
import pandas as pd

OUT = sys.argv[1]
D = os.path.join(OUT, "data")
b = pd.read_csv(os.path.join(D, "baseline_summary.csv"))
c = pd.read_csv(os.path.join(D, "curve_summary.csv"))
pl = pd.read_csv(os.path.join(D, "plateau.csv"))
dc = pd.read_csv(os.path.join(D, "diversity_contrasts.csv"))
dg = pd.read_csv(os.path.join(D, "diagnostics_summary.csv"))
bb = pd.read_csv(os.path.join(D, "testbatch_bootstrap.csv"))
pc = pd.read_csv(os.path.join(D, "testbatch_paired_contrasts.csv"))
T = "Glasgow_1635_with_duplicates"


def B(protocol, model, strategy=None, n_add=None, n_pc=8, tset=None, col="acc_mean"):
    d = b[(b.protocol == protocol) & (b.model == model) & (b.n_pc == n_pc)]
    if strategy is not None:
        d = d[d.strategy == strategy]
    if n_add is not None:
        d = d[d.n_add == n_add]
    if tset is not None:
        d = d[d.target_set == tset]
    assert len(d) == 1, (protocol, model, strategy, n_add, len(d))
    return round(float(d[col].iloc[0]), 4)


def C(config, model, strategy, k, col="acc_mean", scheme="random", source=None, seed=0):
    d = c[(c.config == config) & (c.model == model) & (c.strategy == strategy) & (c.k == k) & (c.split_seed == seed)]
    d = d[d.scheme == (scheme if k >= 0 else "whole_pool")]
    if source is not None:
        d = d[d.source == source]
    assert len(d) == 1, (config, model, strategy, k, len(d))
    return round(float(d[col].iloc[0]), 4)


def P(config, model, strategy, col):
    d = pl[(pl.config == config) & (pl.model == model) & (pl.strategy == strategy) & (pl.split_seed == 0)]
    assert len(d) == 1
    return int(d[col].iloc[0])


N = {
    "within_ifakara_random_cv_acc_GB_pca8": B("within_Ifakara_random5", "GB"),
    "within_ifakara_random_cv_acc_MLP_pca8": B("within_Ifakara_random5", "MLP"),
    "within_ifakara_random_cv_acc_LR_pca8": B("within_Ifakara_random5", "LR"),
    "within_ifakara_bydate_cv_acc_GB_pca8": B("within_Ifakara_by_collection_date5", "GB"),
    "source_only_acc_glasgow_GB": B("source_only", "GB", tset=T),
    "source_only_acc_glasgow_LR": B("source_only", "LR", tset=T),
    "source_only_acc_glasgow_MLP": B("source_only", "MLP", tset=T),
    "paper_style_33_acc_GB_pooled": B("paper_style_random_split", "GB", "pooled", 33, tset=T),
    "paper_style_33_acc_GB_target_only": B("paper_style_random_split", "GB", "target_only", 33, tset=T),
    "paper_style_33_acc_LR_target_only": B("paper_style_random_split", "LR", "target_only", 33, tset=T),
    "paper_style_33_acc_MLP_pooled": B("paper_style_random_split", "MLP", "pooled", 33, tset=T),
    "paper_style_33_acc_MLP_target_only": B("paper_style_random_split", "MLP", "target_only", 33, tset=T),
    "paper_style_82_acc_GB_pooled": B("paper_style_random_split", "GB", "pooled", 82, tset=T),
    "paper_style_82_acc_LR_target_only": B("paper_style_random_split", "LR", "target_only", 82, tset=T),
    "paper_style_82_acc_LR_target_only_pca30": B("paper_style_random_split", "LR", "target_only", 82, n_pc=30, tset=T),
    "paper_style_best_acc_any_model_33": round(float(b[(b.protocol == "paper_style_random_split") & (b.n_add == 33)].acc_mean.max()), 4),
    "paper_style_best_acc_any_model_82": round(float(b[(b.protocol == "paper_style_random_split") & (b.n_add == 82)].acc_mean.max()), 4),
    "heldout_k0_acc_LR": C("I2G_main", "LR", "pooled", 0),
    "heldout_k0_acc_GB": C("I2G_main", "GB", "pooled", 0),
    "heldout_k200_acc_LR_target_only": C("I2G_main", "LR", "target_only", 200),
    "heldout_k200_f1_LR_target_only": C("I2G_main", "LR", "target_only", 200, "f1_mean"),
    "heldout_k200_acc_GB_target_only": C("I2G_main", "GB", "target_only", 200),
    "heldout_k200_f1_GB_target_only": C("I2G_main", "GB", "target_only", 200, "f1_mean"),
    "heldout_k200_acc_LR_pooled": C("I2G_main", "LR", "pooled", 200),
    "heldout_k200_acc_GB_pooled": C("I2G_main", "GB", "pooled", 200),
    "heldout_k200_acc_GB_weighted": C("I2G_main", "GB", "weighted", 200),
    "heldout_wholepool_acc_LR_target_only": C("I2G_main", "LR", "target_only", -1),
    "heldout_wholepool_acc_GB_target_only": C("I2G_main", "GB", "target_only", -1),
    "heldout_k20_acc_LR_target_only": C("I2G_main", "LR", "target_only", 20),
    "heldout_k50_acc_LR_target_only": C("I2G_main", "LR", "target_only", 50),
    "heldout_k100_acc_LR_target_only": C("I2G_main", "LR", "target_only", 100),
    "heldout_k100_acc_GB_target_only": C("I2G_main", "GB", "target_only", 100),
    "heldout_k_within_0.02_LR_target_only": P("I2G_main", "LR", "target_only", "k_within_0.02"),
    "heldout_k_within_0.02_GB_target_only": P("I2G_main", "GB", "target_only", "k_within_0.02"),
    "heldout_k_within_0.01_LR_target_only": P("I2G_main", "LR", "target_only", "k_within_0.01"),
    "heldout_k_within_0.01_GB_target_only": P("I2G_main", "GB", "target_only", "k_within_0.01"),
    "randomsplit_k200_acc_LR_target_only": C("I2G_randomsplit", "LR", "target_only", 200),
    "randomsplit_k200_acc_GB_target_only": C("I2G_randomsplit", "GB", "target_only", 200),
    "randomsplit_k200_acc_GB_pooled": C("I2G_randomsplit", "GB", "pooled", 200),
    "reverse_k0_acc_LR": C("G2I_main", "LR", "pooled", 0),
    "reverse_k200_acc_LR_target_only": C("G2I_main", "LR", "target_only", 200),
    "reverse_k200_acc_GB_pooled": C("G2I_main", "GB", "pooled", 200),
    "reverse_max_mean_acc_any_setting": round(float(c[c.config == "G2I_main"].acc_mean.max()), 4),
}
N["paper_style_best_acc_pca8_33"] = round(float(b[(b.protocol == "paper_style_random_split") & (b.n_add == 33) & (b.n_pc == 8)].acc_mean.max()), 4)
N["paper_style_worst_acc_any_model_33"] = round(float(b[(b.protocol == "paper_style_random_split") & (b.n_add == 33)].acc_mean.min()), 4)
N["within_ifakara_random_cv_acc_GB_full_spectrum"] = round(float(dg[(dg.block == "D1_within_site_cv") & (dg.site == "Ifakara_cohort") & (dg.protocol == "random5")
                                                                    & (dg.features == "full_spectrum") & (dg.model == "GB")].acc_mean.mean()), 4)
sp = pd.read_csv(os.path.join(D, "split_I2G_main.csv"))
N["heldout_test_majority_class_share"] = round(float(sp[sp.part == "test"].young.iloc[0] / sp[sp.part == "test"].n.iloc[0]), 4)
a = c[(c.config == "I2G_altsplits") & (c.strategy == "target_only") & (c.k == 200)]
for mdl in ("LR", "GB"):
    v = a[a.model == mdl].acc_mean
    N["altsplits_k200_acc_%s_target_only_min" % mdl] = round(float(v.min()), 4)
    N["altsplits_k200_acc_%s_target_only_max" % mdl] = round(float(v.max()), 4)
    for k in (5, 10, 20):
        for name, contrast in (("many_dates_minus_one_date", "many_dates minus one_date"), ("all_ages_minus_one_age", "all_ages minus one_age")):
            d = dc[(dc.model == mdl) & (dc.strategy == "target_only") & (dc.k == k) & (dc.contrast == contrast)]
            N["diversity_%s_k%d_%s_target_only" % (name, k, mdl)] = round(float(d["diff"].iloc[0]), 4)
g = dg[(dg.block == "D1_within_site_cv") & (dg.site == "Glasgow")].groupby(["protocol", "features", "model"]).acc_mean.mean()
N["within_glasgow_cv_best_acc_random_folds"] = round(float(g["random5"].max()), 4)
N["within_glasgow_cv_best_acc_batch_folds"] = round(float(g["grouped5"].max()), 4)
N["within_glasgow_cv_acc_random_folds_GB_pca8"] = round(float(g["random5"]["PCA8"]["GB"]), 4)
N["within_glasgow_cv_acc_batch_folds_GB_pca8"] = round(float(g["grouped5"]["PCA8"]["GB"]), 4)

# further numbers quoted in RESULT.md (not re-derived by verify.py; they are read from the tables named here)
extra = {
    "resampling_interval_heldout_k200_LR_target_only": [C("I2G_main", "LR", "target_only", 200, "acc_p2.5"), C("I2G_main", "LR", "target_only", 200, "acc_p97.5")],
    "resampling_interval_heldout_k200_GB_target_only": [C("I2G_main", "GB", "target_only", 200, "acc_p2.5"), C("I2G_main", "GB", "target_only", 200, "acc_p97.5")],
    "batch_bootstrap_heldout_k200_LR_target_only": [round(float(x), 4) for x in bb[(bb.model == "LR") & (bb.strategy == "target_only") & (bb.k == 200)][["boot_lo", "boot_hi"]].values[0]],
    "batch_bootstrap_heldout_k200_GB_target_only": [round(float(x), 4) for x in bb[(bb.model == "GB") & (bb.strategy == "target_only") & (bb.k == 200)][["boot_lo", "boot_hi"]].values[0]],
    "paired_batch_bootstrap": {"%s: %s" % (r.model, r.contrast): [round(r["diff"], 4), round(r.boot_lo, 4), round(r.boot_hi, 4)] for _, r in pc.iterrows()},
    "paper_reported": {"within_Ifakara_XGB_PCA": 0.90, "within_Ifakara_MLP_PCA": 0.91, "within_Ifakara_XGB_noDR": 0.92,
                       "Glasgow_no_transfer": "0.46 (CNN), 0.48 (XGB), 0.58 (MLP+PCA)",
                       "Glasgow_after_2pct_33_spectra": "0.97 (MLP+PCA), 0.98 (XGB), 1.00 (CNN)",
                       "Glasgow_after_5pct_82_spectra": "0.96 (MLP+PCA, CNN), 0.97-0.98 (XGB)"},
    "data": {"deposit_archive_bytes": 211104715, "bytes_fetched_for_spectra": 44858988, "bytes_central_directory": 7618737,
             "range_requests": 59, "files_fetched": 11174, "glasgow_files": 2076, "ifakara_files": 9098,
             "ifakara_paper_cohort_files": 1723, "ifakara_paper_cohort_after_qc": 1720, "glasgow_after_qc": 1635,
             "glasgow_unique_after_qc": 1588, "glasgow_exact_duplicate_files_removed": 47, "ifakara_all_after_qc": 8454,
             "features_per_spectrum": 1748, "heldout_test_spectra": 738, "transfer_pool_spectra": 850,
             "heldout_test_groups": 16, "pool_groups": 13},
}
files = sorted(f for f in os.listdir(D))
checks = {}
for f in files:
    h = hashlib.sha256(open(os.path.join(D, f), "rb").read()).hexdigest()
    checks[f] = h
res = {
    "pid": 431543540616,
    "status": "evidence added",
    "headline": ("On the public spectra, scikit-learn models reproduce the paper's within-insectary accuracy (gradient boosting on "
                 "8 PCA scores %.2f, MLP %.2f; paper 0.90, 0.91) and its failure across insectaries (%.2f to %.2f; paper 0.46 to 0.58), "
                 "but not the recovery after adding 2%% of Glasgow spectra: at best %.2f with 33 spectra (%.2f with the paper's 8 "
                 "components) against the paper's 0.96 to 1.00. On held-out Glasgow batches accuracy only rises from %.2f to %.2f at 200 "
                 "Glasgow spectra per age class (majority-class rate %.2f), is within 0.02 of that level from %d to %d per class, the "
                 "Ifakara source data do not help, and drawing the added spectra from several dates or ages gains about 0.01 to 0.04 "
                 "over one date or age.") % (
        N["within_ifakara_random_cv_acc_GB_pca8"], N["within_ifakara_random_cv_acc_MLP_pca8"],
        min(N["source_only_acc_glasgow_MLP"], N["source_only_acc_glasgow_GB"], N["source_only_acc_glasgow_LR"]),
        max(N["source_only_acc_glasgow_MLP"], N["source_only_acc_glasgow_GB"], N["source_only_acc_glasgow_LR"]),
        N["paper_style_best_acc_any_model_33"], N["paper_style_best_acc_pca8_33"],
        N["heldout_k0_acc_LR"], N["heldout_k200_acc_LR_target_only"], N["heldout_test_majority_class_share"],
        N["heldout_k_within_0.02_LR_target_only"], N["heldout_k_within_0.02_GB_target_only"]),
    "numbers": N,
    "numbers_not_rechecked_by_verify": extra,
    "checksums_sha256": checks,
    "sources": [
        "https://doi.org/10.1186/s12859-022-05128-5 (Mwanga et al. 2023, BMC Bioinformatics; full text read through Europe PMC, PMC9830685)",
        "https://doi.org/10.5525/gla.researchdata.1235 (University of Glasgow Enlighten deposit, CC BY 4.0; only the An. arabiensis laboratory spectra of the Scotland and Tanzania folders were fetched)",
        "https://doi.org/10.1038/s41467-022-28980-8 (Siria et al. 2022, Nature Communications; full text read through Europe PMC, PMC8938457)",
        "https://github.com/SimonAB/DL-MIRS_Siria_et_al (code/Spectra conversion script/Bad Blood 1.2.ipynb: quality-control thresholds)",
        "https://github.com/SimonAB/Gonzalez-Jimenez_MIRS (tag v1.0, 'Loco mosquito.ipynb': the cleaning script the paper cites)",
        "https://api.openalex.org/works?filter=cites:W4315435406 (26 citing works listed on 2026-11-27)",
    ],
    "limits": [
        "The paper's transfer result (0.96-1.00 after adding 33 or 82 Glasgow spectra) is NOT reproduced; the triage plan's reproduction gate therefore failed for that number and the curves describe standard models on the public data, not the paper's method.",
        "Standard scikit-learn models only (logistic regression, histogram gradient boosting, a small MLP in the baseline check); no CNN, no fine-tuning of a neural network.",
        "Two insectaries, one species, laboratory-reared mosquitoes, two age classes.",
        "The deposit does not say which spectra the paper used; my sets match the paper's sizes (1720 and 1635) but my Glasgow class counts (874 / 761) are incompatible with the paper's Table 2 (895 / 707 after removing 33).",
        "One fixed held-out test set of 16 date-linked groups for the main curve; intervals over resamples do not include test-set sampling error (a bootstrap over held-out batches is reported separately and is wide).",
        "8 PCA components fitted on the source only (the paper's choice of 8); 30 components and the full spectrum were checked only in side analyses.",
    ],
}
json.dump(res, open(os.path.join(OUT, "result.json"), "w"), indent=1)
print("numbers", len(N), "checksums", len(checks))
print(res["headline"])
