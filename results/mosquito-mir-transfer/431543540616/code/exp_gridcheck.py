"""Sensitivity to the wavenumber assignment of the Ifakara files.

Usage: python exp_gridcheck.py DATA_DIR OUT_CSV
Ifakara files declare 3997 -> 502 cm-1 with 1702 points, but the last value is a padding zero; the main
analysis assigns the 1701 real points to 3997 -> 500 cm-1. Here the declared header is used instead
(features_declaredT.npz, written by `make_features.py DATA_DIR declaredT`) and the baseline numbers are
recomputed: source-only accuracy on Glasgow and the paper-style transfer with 33 Glasgow spectra.
"""
import mirlib as L  # first: pins BLAS/OpenMP to one thread
import sys
import numpy as np, pandas as pd

rows = []
for label, suffix in (("corrected grid (main analysis)", ""), ("declared header", "_declaredT")):
    X, wn, m = L.load(sys.argv[1], suffix)
    src = np.where((m.site == "Ifakara") & m.paper_set)[0]
    tg = np.where(m.site == "Glasgow")[0]
    red = L.Reducer(8).fit(X[src])
    Zs, ys, Zg, yg = red.transform(X[src]), m.y_old.values[src], red.transform(X[tg]), m.y_old.values[tg]
    for model in ("LR", "GB"):
        a = L.scores(yg, L.fit_predict(model, "source_only", Zs, ys, None, None, Zg))[0]
        rows.append(dict(grid=label, protocol="source_only", model=model, strategy="source_only", n_add=0, n_runs=1, acc_mean=a))
        for strategy in ("pooled", "target_only"):
            accs = []
            for rep in range(10):
                rng = np.random.RandomState(1000 * 33 + rep)
                pick = rng.choice(len(yg), 33, replace=False); rest = np.setdiff1d(np.arange(len(yg)), pick)
                pred = L.fit_predict(model, strategy, Zs, ys, Zg[pick], yg[pick], Zg[rest], seed=rep)
                if pred is not None:
                    accs.append(L.scores(yg[rest], pred)[0])
            rows.append(dict(grid=label, protocol="paper_style_random_split", model=model, strategy=strategy, n_add=33,
                             n_runs=len(accs), acc_mean=float(np.mean(accs))))
df = pd.DataFrame(rows)
df.to_csv(sys.argv[2], index=False, float_format="%.4f")
print(df.to_string())
