"""Shared helpers for the mosquito mid-infrared transfer experiments (scikit-learn only).

IMPORTANT: import this module before numpy in every entry script. It pins the numerical libraries to one
thread per process (the experiments run 4 worker processes; an unpinned main process used ~7 cores in a
first, discarded run).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
import time
import warnings
import numpy as np
import pandas as pd

# numpy 2.0 with Apple's Accelerate BLAS raises spurious floating-point flags inside matmul on
# this machine ("divide by zero / overflow / invalid value encountered in matmul"). The products
# were checked against np.einsum (max abs difference 1e-13, all finite), so the flags are muted.
warnings.filterwarnings("ignore", message=".*encountered in matmul", category=RuntimeWarning)
warnings.filterwarnings("ignore", message=".*Maximum iterations.*")  # the MLP is stopped at 200 epochs on purpose
os.environ.setdefault("PYTHONWARNINGS", "ignore::RuntimeWarning,ignore::UserWarning")  # same filters in workers

from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import f1_score

K_GRID = (0, 1, 2, 5, 10, 20, 50, 100, 200)
SPLIT_SEED = 20261127


def load(data_dir, suffix=""):
    m = pd.read_csv(os.path.join(data_dir, "meta%s.csv" % suffix),
                    dtype={"date1": str, "date2": str, "coll": str, "meas": str, "emerge_inferred": str})
    z = np.load(os.path.join(data_dir, "features%s.npz" % suffix))
    return z["X"], z["wn"], m


class Reducer:
    """Standardise each wavenumber, then PCA with whitening. Fitted on source spectra only."""

    def __init__(self, n_pc=8):
        self.n_pc = n_pc

    def fit(self, X):
        self.scaler = StandardScaler().fit(X)
        self.pca = PCA(n_components=self.n_pc, svd_solver="full", whiten=True).fit(self.scaler.transform(X))
        return self

    def transform(self, X):
        return self.pca.transform(self.scaler.transform(X))


def make_model(name, seed=0):
    if name == "LR":      # logistic regression on whitened PCA scores
        return LogisticRegression(C=1.0, max_iter=5000)
    if name == "GB":      # gradient boosting, settings close to XGBoost defaults
        return HistGradientBoostingClassifier(max_iter=100, learning_rate=0.1, max_depth=6, min_samples_leaf=2,
                                              l2_regularization=1.0, early_stopping=False, random_state=seed)
    if name == "MLP":     # small multilayer perceptron (kept short to save compute)
        return MLPClassifier(hidden_layer_sizes=(64, 64), alpha=1e-3, max_iter=200, tol=1e-3, random_state=seed)
    raise ValueError(name)


def scores(y_true, y_pred):
    acc = float((y_true == y_pred).mean())
    f1 = float(f1_score(y_true, y_pred, average="macro", labels=[0, 1], zero_division=0))
    rec = [float((y_pred[y_true == c] == c).mean()) if (y_true == c).any() else np.nan for c in (0, 1)]
    return acc, f1, rec[0], rec[1]


def fit_predict(model_name, strategy, Zs, ys, Zt, yt, Ztest, seed=0):
    """strategy: 'pooled' (source + target, equal weights), 'weighted' (source + target, target samples
    up-weighted so that both domains carry the same total weight), 'target_only' (target samples alone),
    'source_only'. Returns predictions for Ztest, or None when the strategy cannot be fitted."""
    nt = 0 if Zt is None else len(Zt)
    if strategy == "source_only" or (nt == 0 and strategy in ("pooled", "weighted")):
        Xtr, ytr, w = Zs, ys, None
    elif strategy == "target_only":
        if nt == 0 or len(np.unique(yt)) < 2:
            return None
        Xtr, ytr, w = Zt, yt, None
    else:
        Xtr = np.vstack([Zs, Zt]); ytr = np.concatenate([ys, yt])
        w = None
        if strategy == "weighted":
            w = np.concatenate([np.ones(len(Zs)), np.full(nt, len(Zs) / nt)])
    mdl = make_model(model_name, seed)
    if w is None:
        mdl.fit(Xtr, ytr)
    else:
        mdl.fit(Xtr, ytr, sample_weight=w)
    return mdl.predict(Ztest)


def group_split(meta_t, group_col, seed=SPLIT_SEED, frac=(0.40, 0.55), min_pool_per_class=220):
    """Fixed, model-free split of the target spectra into a transfer pool and a held-out test set made of
    whole groups (no group on both sides). Groups are shuffled with `seed + attempt`; the first attempt whose
    test set holds 40-55% of the spectra, with each class making up 40-60% of it, and whose pool keeps at
    least `min_pool_per_class` spectra per class, is used. Only labels and group sizes enter."""
    g = meta_t[group_col].values
    y = meta_t["y_old"].values
    groups = np.array(sorted(set(g)))
    for attempt in range(1000):
        rng = np.random.RandomState(seed + attempt)
        order = rng.permutation(groups)
        test_groups, n = [], 0
        for gg in order:
            if n >= 0.45 * len(g):
                break
            test_groups.append(gg); n += int((g == gg).sum())
        is_test = np.isin(g, test_groups)
        share = is_test.mean()
        old_share = y[is_test].mean()
        pool_counts = [int(((~is_test) & (y == c)).sum()) for c in (0, 1)]
        if frac[0] <= share <= frac[1] and 0.40 <= old_share <= 0.60 and min(pool_counts) >= min_pool_per_class:
            return is_test, attempt
    raise RuntimeError("no admissible split")


def run_tasks(func, tasks, n_jobs=4):
    """Run func(*task) for every task in ONE joblib call with at most 4 single-threaded worker processes."""
    from joblib import Parallel, delayed
    n_jobs = max(1, min(4, int(n_jobs)))
    if n_jobs == 1:
        return [func(*t) for t in tasks]
    return Parallel(n_jobs=n_jobs, batch_size="auto")(delayed(func)(*t) for t in tasks)


def cpu_seconds():
    t = os.times()
    return t.user + t.system + t.children_user + t.children_system


def log_compute(label, wall, cpu, path):
    with open(path, "a") as f:
        f.write("%s\t%s\twall_s=%.1f\tcpu_s=%.1f\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), label, wall, cpu))


def summarise(v):
    v = np.asarray(v, dtype=float)
    v = v[~np.isnan(v)]
    if len(v) == 0:
        return dict(n=0, mean=np.nan, sd=np.nan, lo=np.nan, hi=np.nan)
    return dict(n=int(len(v)), mean=float(v.mean()), sd=float(v.std(ddof=1)) if len(v) > 1 else 0.0,
                lo=float(np.percentile(v, 2.5)), hi=float(np.percentile(v, 97.5)))
