#!/usr/bin/env python
"""verify.py - independent re-derivation of the headline numbers for problem 431543540616.

What it does (10 to 20 seconds, one process, no network):
  1. checks the checksums of the cached tables against result.json;
  2. recomputes every headline number in result.json from the per-run tables (data/runs_*.csv.gz);
  3. rebuilds the held-out Glasgow test set from the documented rule and checks that no collection date,
     measurement date or spectrum is shared between the transfer pool and the test set;
  4. refits the models from the cached model inputs (data/pca8_scores.npz: 8 whitened PCA scores per
     spectrum, PCA fitted on the Ifakara source spectra only) with its own code and fresh random draws:
       - source-only accuracy on Glasgow,
       - the paper-style check (33 random Glasgow spectra added, test on the rest),
       - a reduced learning curve on held-out batches (k = 5, 20, 100, 200 per age class, 12 resamples);
  5. checks the qualitative claims made in RESULT.md.
It exits with status 1 if any check fails.

Optional: `python verify.py --data-dir DATA_DIR` also recomputes the PCA scores from the feature matrix
built from the public deposit (DATA_DIR/features.npz and meta.csv, see RESULT.md "How to reproduce")
and compares them with the cached scores.

This file does not import the experiment code in code/; the split rule, the sampling and the models are
written again here.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, json, hashlib, time, warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", message=".*encountered in matmul", category=RuntimeWarning)
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import f1_score

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
FAILS = []
T0 = time.time()


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (("   [" + detail + "]") if detail else ""), flush=True)
    if not ok:
        FAILS.append(name)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def model(name, seed=0):
    if name == "LR":
        return LogisticRegression(C=1.0, max_iter=5000)
    return HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, max_depth=6, min_samples_leaf=2,
                                          l2_regularization=1.0, early_stopping=False, random_state=seed)


def acc(y, p):
    return float((y == p).mean())


# ------------------------------------------------------------------ 1. integrity
R = json.load(open(os.path.join(HERE, "result.json")))
N = R["numbers"]
for fname, digest in R["checksums_sha256"].items():
    check("checksum " + fname, sha256(os.path.join(DATA, fname)) == digest)

# ------------------------------------------------------------------ 2. headline numbers from per-run tables
base = pd.read_csv(os.path.join(DATA, "runs_baseline.csv.gz"))
main = pd.read_csv(os.path.join(DATA, "runs_I2G_main.csv.gz"))
rand = pd.read_csv(os.path.join(DATA, "runs_I2G_randomsplit.csv.gz"))
rev = pd.read_csv(os.path.join(DATA, "runs_G2I_main.csv.gz"))
div = pd.read_csv(os.path.join(DATA, "runs_I2G_diversity.csv.gz"))
alt = pd.read_csv(os.path.join(DATA, "runs_I2G_altsplits.csv.gz"))
diag = pd.read_csv(os.path.join(DATA, "runs_diagnostics.csv.gz"))
T1635 = "Glasgow_1635_with_duplicates"


def bmean(protocol, mdl, strategy=None, n_add=None, n_pc=8, tset=None, col="acc"):
    d = base[(base.protocol == protocol) & (base.model == mdl) & (base.n_pc == n_pc)]
    if strategy is not None:
        d = d[d.strategy == strategy]
    if n_add is not None:
        d = d[d.n_add == n_add]
    if tset is not None:
        d = d[d.target_set == tset]
    return float(d[col].mean())


def cmean(df, mdl, strategy, k, col="acc", scheme="random"):
    d = df[(df.model == mdl) & (df.strategy == strategy) & (df.k == k)]
    if k >= 0:
        d = d[d.scheme == scheme]
    return float(d[col].mean())


def k_within(df, mdl, strategy, margin):
    d = df[(df.model == mdl) & (df.strategy == strategy) & (df.k >= 0) & (df.scheme == "random")]
    m = d.groupby("k").acc.mean().sort_index()
    plat = m.iloc[-1]
    ks = list(m.index)
    for i in range(len(ks)):
        if (m.values[i:] >= plat - margin).all():
            return int(ks[i])


recomputed = {
    "within_ifakara_random_cv_acc_GB_pca8": bmean("within_Ifakara_random5", "GB"),
    "within_ifakara_random_cv_acc_MLP_pca8": bmean("within_Ifakara_random5", "MLP"),
    "within_ifakara_random_cv_acc_LR_pca8": bmean("within_Ifakara_random5", "LR"),
    "within_ifakara_bydate_cv_acc_GB_pca8": bmean("within_Ifakara_by_collection_date5", "GB"),
    "source_only_acc_glasgow_GB": bmean("source_only", "GB", tset=T1635),
    "source_only_acc_glasgow_LR": bmean("source_only", "LR", tset=T1635),
    "source_only_acc_glasgow_MLP": bmean("source_only", "MLP", tset=T1635),
    "paper_style_33_acc_GB_pooled": bmean("paper_style_random_split", "GB", "pooled", 33, tset=T1635),
    "paper_style_33_acc_GB_target_only": bmean("paper_style_random_split", "GB", "target_only", 33, tset=T1635),
    "paper_style_33_acc_LR_target_only": bmean("paper_style_random_split", "LR", "target_only", 33, tset=T1635),
    "paper_style_33_acc_MLP_pooled": bmean("paper_style_random_split", "MLP", "pooled", 33, tset=T1635),
    "paper_style_33_acc_MLP_target_only": bmean("paper_style_random_split", "MLP", "target_only", 33, tset=T1635),
    "paper_style_82_acc_GB_pooled": bmean("paper_style_random_split", "GB", "pooled", 82, tset=T1635),
    "paper_style_82_acc_LR_target_only": bmean("paper_style_random_split", "LR", "target_only", 82, tset=T1635),
    "paper_style_82_acc_LR_target_only_pca30": bmean("paper_style_random_split", "LR", "target_only", 82, n_pc=30, tset=T1635),
    "paper_style_best_acc_any_model_33": float(base[(base.protocol == "paper_style_random_split") & (base.n_add == 33)]
                                               .groupby(["n_pc", "target_set", "model", "strategy"]).acc.mean().max()),
    "paper_style_best_acc_any_model_82": float(base[(base.protocol == "paper_style_random_split") & (base.n_add == 82)]
                                               .groupby(["n_pc", "target_set", "model", "strategy"]).acc.mean().max()),
    "heldout_k0_acc_LR": cmean(main, "LR", "pooled", 0),
    "heldout_k0_acc_GB": cmean(main, "GB", "pooled", 0),
    "heldout_k200_acc_LR_target_only": cmean(main, "LR", "target_only", 200),
    "heldout_k200_f1_LR_target_only": cmean(main, "LR", "target_only", 200, "f1"),
    "heldout_k200_acc_GB_target_only": cmean(main, "GB", "target_only", 200),
    "heldout_k200_f1_GB_target_only": cmean(main, "GB", "target_only", 200, "f1"),
    "heldout_k200_acc_LR_pooled": cmean(main, "LR", "pooled", 200),
    "heldout_k200_acc_GB_pooled": cmean(main, "GB", "pooled", 200),
    "heldout_k200_acc_GB_weighted": cmean(main, "GB", "weighted", 200),
    "heldout_wholepool_acc_LR_target_only": cmean(main, "LR", "target_only", -1),
    "heldout_wholepool_acc_GB_target_only": cmean(main, "GB", "target_only", -1),
    "heldout_k20_acc_LR_target_only": cmean(main, "LR", "target_only", 20),
    "heldout_k50_acc_LR_target_only": cmean(main, "LR", "target_only", 50),
    "heldout_k100_acc_LR_target_only": cmean(main, "LR", "target_only", 100),
    "heldout_k100_acc_GB_target_only": cmean(main, "GB", "target_only", 100),
    "heldout_k_within_0.02_LR_target_only": k_within(main, "LR", "target_only", 0.02),
    "heldout_k_within_0.02_GB_target_only": k_within(main, "GB", "target_only", 0.02),
    "heldout_k_within_0.01_LR_target_only": k_within(main, "LR", "target_only", 0.01),
    "heldout_k_within_0.01_GB_target_only": k_within(main, "GB", "target_only", 0.01),
    "randomsplit_k200_acc_LR_target_only": cmean(rand, "LR", "target_only", 200),
    "randomsplit_k200_acc_GB_target_only": cmean(rand, "GB", "target_only", 200),
    "randomsplit_k200_acc_GB_pooled": cmean(rand, "GB", "pooled", 200),
    "reverse_k0_acc_LR": cmean(rev, "LR", "pooled", 0),
    "reverse_k200_acc_LR_target_only": cmean(rev, "LR", "target_only", 200),
    "reverse_k200_acc_GB_pooled": cmean(rev, "GB", "pooled", 200),
    "reverse_max_mean_acc_any_setting": float(rev.groupby(["model", "strategy", "k"]).acc.mean().max()),
    "altsplits_k200_acc_LR_target_only_min": float(alt[(alt.model == "LR") & (alt.strategy == "target_only") & (alt.k == 200)]
                                                   .groupby("split_seed").acc.mean().min()),
    "altsplits_k200_acc_LR_target_only_max": float(alt[(alt.model == "LR") & (alt.strategy == "target_only") & (alt.k == 200)]
                                                   .groupby("split_seed").acc.mean().max()),
    "altsplits_k200_acc_GB_target_only_min": float(alt[(alt.model == "GB") & (alt.strategy == "target_only") & (alt.k == 200)]
                                                   .groupby("split_seed").acc.mean().min()),
    "altsplits_k200_acc_GB_target_only_max": float(alt[(alt.model == "GB") & (alt.strategy == "target_only") & (alt.k == 200)]
                                                   .groupby("split_seed").acc.mean().max()),
}
for mdl in ("LR", "GB"):
    for k in (5, 10, 20):
        d = div[(div.model == mdl) & (div.strategy == "target_only") & (div.k == k)]
        recomputed["diversity_many_dates_minus_one_date_k%d_%s_target_only" % (k, mdl)] = float(
            d[d.scheme == "many_dates"].acc.mean() - d[d.scheme == "one_date"].acc.mean())
        recomputed["diversity_all_ages_minus_one_age_k%d_%s_target_only" % (k, mdl)] = float(
            d[d.scheme == "all_ages"].acc.mean() - d[d.scheme == "one_age"].acc.mean())
d1 = diag[(diag.block == "D1_within_site_cv") & (diag.site == "Glasgow")].groupby(["protocol", "features", "model"]).acc.mean()
recomputed["within_glasgow_cv_best_acc_random_folds"] = float(d1["random5"].max())
recomputed["within_glasgow_cv_best_acc_batch_folds"] = float(d1["grouped5"].max())
recomputed["within_glasgow_cv_acc_random_folds_GB_pca8"] = float(d1["random5"]["PCA8"]["GB"])
recomputed["within_glasgow_cv_acc_batch_folds_GB_pca8"] = float(d1["grouped5"]["PCA8"]["GB"])

recomputed["paper_style_best_acc_pca8_33"] = float(base[(base.protocol == "paper_style_random_split") & (base.n_add == 33) & (base.n_pc == 8)]
                                                    .groupby(["target_set", "model", "strategy"]).acc.mean().max())
recomputed["paper_style_worst_acc_any_model_33"] = float(base[(base.protocol == "paper_style_random_split") & (base.n_add == 33)]
                                                          .groupby(["n_pc", "target_set", "model", "strategy"]).acc.mean().min())
recomputed["within_ifakara_random_cv_acc_GB_full_spectrum"] = float(
    diag[(diag.block == "D1_within_site_cv") & (diag.site == "Ifakara_cohort") & (diag.protocol == "random5")
         & (diag.features == "full_spectrum") & (diag.model == "GB")].acc.mean())
_ts = pd.read_csv(os.path.join(DATA, "testset_I2G_main.csv.gz"))
recomputed["heldout_test_majority_class_share"] = float(max((_ts.y_old == 0).mean(), (_ts.y_old == 1).mean()))

bad = []
for key, val in recomputed.items():
    if key not in N:
        bad.append(key + " missing in result.json")
    elif abs(float(N[key]) - val) > 5e-4:
        bad.append("%s: result.json %.4f, recomputed %.4f" % (key, float(N[key]), val))
check("headline numbers in result.json equal the per-run tables (%d numbers)" % len(recomputed), not bad, "; ".join(bad[:4]))

# ------------------------------------------------------------------ 3. split and leakage guards
Z = np.load(os.path.join(DATA, "pca8_scores.npz"))["Z"].astype(np.float64)
M = pd.read_csv(os.path.join(DATA, "pca8_scores_meta.csv.gz"), dtype={"coll": str, "meas": str})
check("cached table has 1720 source spectra and 1635 Glasgow spectra",
      int((M.site == "Ifakara").sum()) == 1720 and int((M.site == "Glasgow").sum()) == 1635 and len(M) == len(Z))
src = np.where(M.site == "Ifakara")[0]
gla_all = np.where(M.site == "Glasgow")[0]
gla = np.where((M.site == "Glasgow") & M.dup_first)[0]
check("1588 unique Glasgow spectra, no spectrum twice", len(gla) == 1588 and M.sha1[gla].nunique() == 1588)
check("duplicate copies never carry conflicting age classes",
      bool((M[M.site == "Glasgow"].groupby("sha1").y_old.nunique() == 1).all()))


def group_split(meta, seed=20261127):
    """First admissible shuffle: test = whole groups until >= 45% of spectra; accept if the test holds
    40-55% of spectra, each class is 40-60% of it, and the pool keeps >= 220 spectra per class."""
    g = meta["batch_comp"].values; y = meta["y_old"].values
    groups = np.array(sorted(set(g)))
    for attempt in range(1000):
        order = np.random.RandomState(seed + attempt).permutation(groups)
        chosen, n = [], 0
        for gg in order:
            if n >= 0.45 * len(g):
                break
            chosen.append(gg); n += int((g == gg).sum())
        t = np.isin(g, chosen)
        pool_counts = [int(((~t) & (y == c)).sum()) for c in (0, 1)]
        if 0.40 <= t.mean() <= 0.55 and 0.40 <= y[t].mean() <= 0.60 and min(pool_counts) >= 220:
            return t
    raise RuntimeError("no admissible split")


mt = M.iloc[gla].reset_index(drop=True)
is_test = group_split(mt)
stored_test = set(pd.read_csv(os.path.join(DATA, "testset_I2G_main.csv.gz")).file)
check("held-out test set rebuilt from the rule equals the stored one (738 spectra)",
      set(mt.file[is_test]) == stored_test and int(is_test.sum()) == 738)
pool_m, test_m = mt[~is_test], mt[is_test]
check("no collection date shared between pool and test", not (set(pool_m.coll) & set(test_m.coll)))
check("no measurement date shared between pool and test", not (set(pool_m.meas) & set(test_m.meas)))
check("no identical spectrum shared between pool and test", not (set(pool_m.sha1) & set(test_m.sha1)))
check("no file of the test set is in the source set", not (set(test_m.file) & set(M.file[src])))

# ------------------------------------------------------------------ 4. refits from the cached model inputs
Zs, ys = Z[src], M.y_old.values[src]
for mdl in ("LR", "GB"):
    a = acc(M.y_old.values[gla_all], model(mdl).fit(Zs, ys).predict(Z[gla_all]))
    check("source-only accuracy on Glasgow, %s: %.3f (stored %.3f)" % (mdl, a, N["source_only_acc_glasgow_" + mdl]),
          abs(a - N["source_only_acc_glasgow_" + mdl]) <= (0.005 if mdl == "LR" else 0.02))
    check("source-only accuracy on Glasgow, %s, is near chance (0.45-0.56)" % mdl, 0.45 <= a <= 0.56)

# paper-style: 33 random Glasgow spectra (of the 1635), test on the remaining 1602; fresh draws
Zg, yg = Z[gla_all], M.y_old.values[gla_all]
res = {"LR_target_only": [], "GB_target_only": [], "GB_pooled": []}
for rep in range(12):
    rng = np.random.RandomState(900000 + rep)
    pick = rng.choice(len(yg), 33, replace=False)
    rest = np.setdiff1d(np.arange(len(yg)), pick)
    if len(set(yg[pick])) == 2:
        res["LR_target_only"].append(acc(yg[rest], model("LR").fit(Zg[pick], yg[pick]).predict(Zg[rest])))
        res["GB_target_only"].append(acc(yg[rest], model("GB", rep).fit(Zg[pick], yg[pick]).predict(Zg[rest])))
    res["GB_pooled"].append(acc(yg[rest], model("GB", rep).fit(np.vstack([Zs, Zg[pick]]), np.concatenate([ys, yg[pick]])).predict(Zg[rest])))
for key, v in res.items():
    m_ = float(np.mean(v)); stored = N["paper_style_33_acc_" + key]
    check("paper-style, 33 Glasgow spectra, %s: %.3f over 12 fresh draws (stored %.3f)" % (key, m_, stored), abs(m_ - stored) <= 0.035)
    check("paper-style, 33 Glasgow spectra, %s: far below the paper's 0.96-1.00 (< 0.75)" % key, m_ < 0.75)

# reduced learning curve on held-out batches, fresh draws
Zp, yp = Z[gla][~is_test], mt.y_old.values[~is_test]
Zt, yt = Z[gla][is_test], mt.y_old.values[is_test]
curve = {}
for k in (5, 20, 100, 200):
    for rep in range(12):
        rng = np.random.RandomState(700000 + 1000 * k + rep)
        sel = np.concatenate([rng.choice(np.where(yp == c)[0], k, replace=False) for c in (0, 1)])
        for mdl in ("LR", "GB"):
            p_t = model(mdl, rep).fit(Zp[sel], yp[sel]).predict(Zt)
            p_p = model(mdl, rep).fit(np.vstack([Zs, Zp[sel]]), np.concatenate([ys, yp[sel]])).predict(Zt)
            curve.setdefault((mdl, "target_only", k), []).append(acc(yt, p_t))
            curve.setdefault((mdl, "pooled", k), []).append(acc(yt, p_p))
            if k == 200 and mdl == "LR":
                curve.setdefault(("LR", "target_only_f1", k), []).append(
                    float(f1_score(yt, p_t, average="macro")))
bad = []
print("      reduced curve (held-out batches), mean accuracy over 12 fresh resamples [stored mean over 50]:")
for mdl in ("LR", "GB"):
    for strat in ("pooled", "target_only"):
        line = []
        for k in (5, 20, 100, 200):
            m_ = float(np.mean(curve[(mdl, strat, k)])); stored = cmean(main, mdl, strat, k)
            sd = float(main[(main.model == mdl) & (main.strategy == strat) & (main.k == k) & (main.scheme == "random")].acc.std())
            tol = max(0.03, 4 * sd / np.sqrt(12))
            line.append("k=%d: %.3f [%.3f]" % (k, m_, stored))
            if abs(m_ - stored) > tol:
                bad.append("%s %s k=%d: %.3f vs %.3f (tol %.3f)" % (mdl, strat, k, m_, stored, tol))
        print("      %s %-11s  " % (mdl, strat) + "   ".join(line))
check("reduced learning curve agrees with the stored curve at every point", not bad, "; ".join(bad[:3]))

# ------------------------------------------------------------------ 5. qualitative claims
for mdl in ("LR", "GB"):
    t200 = float(np.mean(curve[(mdl, "target_only", 200)])); p200 = float(np.mean(curve[(mdl, "pooled", 200)]))
    check("held-out batches, k=200, %s: target-only (%.3f) is not worse than source + target (%.3f)" % (mdl, t200, p200), t200 >= p200)
    check("held-out batches, k=200, %s: accuracy stays below 0.70" % mdl, t200 < 0.70)
    gap = N["randomsplit_k200_acc_%s_target_only" % mdl] - N["heldout_k200_acc_%s_target_only" % mdl]
    check("random split overstates held-out-batch accuracy at k=200, %s: +%.3f (>= 0.04)" % (mdl, gap), gap >= 0.04)
check("macro-F1 at k=200 (LR, target-only, held-out batches) within 0.04 of the stored value",
      abs(float(np.mean(curve[("LR", "target_only_f1", 200)])) - N["heldout_k200_f1_LR_target_only"]) <= 0.04)
check("no standard model reaches 0.75 with 33 or 82 Glasgow spectra under the paper-style protocol",
      N["paper_style_best_acc_any_model_33"] < 0.75 and N["paper_style_best_acc_any_model_82"] < 0.75)
check("within-Glasgow cross-validation never reaches 0.90 (best with random folds %.3f, with batch folds %.3f)"
      % (N["within_glasgow_cv_best_acc_random_folds"], N["within_glasgow_cv_best_acc_batch_folds"]),
      N["within_glasgow_cv_best_acc_random_folds"] < 0.90 and N["within_glasgow_cv_best_acc_batch_folds"] < 0.75)
check("within-Ifakara accuracy matches the paper's standard-model numbers (GB 0.90, MLP 0.91) within 0.02",
      abs(N["within_ifakara_random_cv_acc_GB_pca8"] - 0.90) <= 0.02 and abs(N["within_ifakara_random_cv_acc_MLP_pca8"] - 0.91) <= 0.02)
check("several dates beat one date for target-only models at k=5, 10, 20 (mean difference > 0 in 6 of 6 cases)",
      all(N["diversity_many_dates_minus_one_date_k%d_%s_target_only" % (k, mdl)] > 0 for k in (5, 10, 20) for mdl in ("LR", "GB")))

# ------------------------------------------------------------------ optional: back to the feature matrix
if "--data-dir" in sys.argv:
    from sklearn.preprocessing import StandardScaler
    from sklearn.decomposition import PCA
    dd = sys.argv[sys.argv.index("--data-dir") + 1]
    X = np.load(os.path.join(dd, "features.npz"))["X"]
    m = pd.read_csv(os.path.join(dd, "meta.csv"), dtype={"coll": str, "meas": str, "emerge_inferred": str})
    s_rows = np.where((m.site == "Ifakara") & m.paper_set)[0]
    keep = np.where(((m.site == "Ifakara") & m.paper_set) | (m.site == "Glasgow"))[0]
    sc = StandardScaler().fit(X[s_rows])
    pca = PCA(n_components=8, svd_solver="full", whiten=True).fit(sc.transform(X[s_rows]))
    Z2 = pca.transform(sc.transform(X[keep]))
    check("files in the rebuilt table are the cached ones", list(m.file[keep]) == list(M.file))
    check("PCA scores rebuilt from the feature matrix equal the cached scores (max abs diff %.2e)" % float(np.abs(Z2 - Z).max()),
          float(np.abs(Z2 - Z).max()) < 1e-3)

print("\n%d check(s) failed; %.0f s" % (len(FAILS), time.time() - T0))
sys.exit(1 if FAILS else 0)
