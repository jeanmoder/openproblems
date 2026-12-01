"""E7. Diagnostics that bound what any amount of Glasgow spectra can give with these standard models.

Usage: python exp_diagnostics.py DATA_DIR OUT_CSV [n_jobs]
 D1  within-insectary 5-fold cross-validation, random folds and folds made of whole batches
     (Glasgow: date-linked groups; Ifakara cohort: collection dates), for PCA(8), PCA(30) and the
     full standardised spectrum. All preprocessing is fitted inside the training folds.
 D2  paper-style transfer (33 or 82 random Glasgow spectra, test on the rest) with the full spectrum
     instead of PCA scores.
 D3  paper-style transfer after unsupervised alignment: each insectary standardised with its own
     wavenumber means and standard deviations (uses unlabelled target spectra, test spectra included).
 D4  the same checks with standard normal variate (SNV) scaling of every spectrum first (not in the paper;
     a common chemometric step, added to see whether the conclusions depend on its absence).
"""
import mirlib as L  # first: pins BLAS/OpenMP to one thread
import sys, time
import numpy as np, pandas as pd
from sklearn.model_selection import StratifiedKFold, GroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier

G = {}


def setup(data_dir):
    if G:
        return
    X, wn, m = L.load(data_dir)
    gi = np.where((m.site == "Glasgow") & m.dup_first)[0]
    ci = np.where((m.site == "Ifakara") & m.paper_set)[0]
    G["Glasgow"] = (X[gi], m.y_old.values[gi], m.batch_comp.values[gi])
    G["Ifakara_cohort"] = (X[ci], m.y_old.values[ci], m.coll.values[ci])


def row(**kw):
    return kw


def snv(X):
    """Standard normal variate: each spectrum minus its own mean, divided by its own standard deviation."""
    X = np.asarray(X, dtype=np.float64)
    return ((X - X.mean(1, keepdims=True)) / X.std(1, keepdims=True)).astype(np.float32)


def task_cv(data_dir, site, cvname, fold):
    setup(data_dir)
    X0, y, grp = G[site]
    cv = StratifiedKFold(5, shuffle=True, random_state=0) if cvname == "random5" else GroupKFold(5)
    tr, te = list(cv.split(X0, y, grp))[fold]
    out = []
    for prep in ("", "SNV+"):
        X = X0 if prep == "" else snv(X0)
        for n_pc in (8, 30):
            red = L.Reducer(n_pc).fit(X[tr]); Ztr, Zte = red.transform(X[tr]), red.transform(X[te])
            for name, mdl in (("LR", L.make_model("LR")), ("GB", L.make_model("GB")), ("1NN", KNeighborsClassifier(1))):
                a, f, r0, r1 = L.scores(y[te], mdl.fit(Ztr, y[tr]).predict(Zte))
                out.append(row(block="D1_within_site_cv", site=site, protocol=cvname, features="%sPCA%d" % (prep, n_pc),
                               model=name, strategy="-", n_add=len(tr), rep=fold, acc=a, f1=f))
        sc = StandardScaler().fit(X[tr]); Ztr, Zte = sc.transform(X[tr]), sc.transform(X[te])
        models = [("LR_ridge", LogisticRegression(C=0.01, max_iter=3000)), ("1NN", KNeighborsClassifier(1))]
        if prep == "" and (cvname == "random5" or site == "Glasgow"):
            models.append(("GB", L.make_model("GB")))
        for name, mdl in models:
            a, f, r0, r1 = L.scores(y[te], mdl.fit(Ztr, y[tr]).predict(Zte))
            out.append(row(block="D1_within_site_cv", site=site, protocol=cvname, features=prep + "full_spectrum", model=name,
                           strategy="-", n_add=len(tr), rep=fold, acc=a, f1=f))
    return out


def task_snv(data_dir, rep):
    """D4: the cross-insectary experiment repeated with SNV applied to every spectrum first."""
    setup(data_dir)
    Xg, yg, _ = G["Glasgow"]
    Xs, ys, _ = G["Ifakara_cohort"]
    out = []
    if "snv" not in G:
        Ss, Sg = snv(Xs), snv(Xg)
        d = {}
        for n_pc in (8, 30):
            red = L.Reducer(n_pc).fit(Ss)
            d[n_pc] = (red.transform(Ss), red.transform(Sg))
        sc = StandardScaler().fit(Ss)
        d["full"] = (sc.transform(Ss), sc.transform(Sg))
        G["snv"] = d
    d = G["snv"]
    if rep == 0:
        for n_pc in (8, 30):
            Zs, Zg = d[n_pc]
            for model in ("LR", "GB"):
                a, f, r0, r1 = L.scores(yg, L.fit_predict(model, "source_only", Zs, ys, None, None, Zg))
                out.append(row(block="D4_SNV", site="Glasgow", protocol="source_only", features="SNV+PCA%d" % n_pc,
                               model=model, strategy="source_only", n_add=0, rep=0, acc=a, f1=f))
        Fs, Fg = d["full"]
        a, f, r0, r1 = L.scores(yg, LogisticRegression(C=0.01, max_iter=3000).fit(Fs, ys).predict(Fg))
        out.append(row(block="D4_SNV", site="Glasgow", protocol="source_only", features="SNV+full_spectrum",
                       model="LR_ridge", strategy="source_only", n_add=0, rep=0, acc=a, f1=f))
    for n_add in (33, 82):
        rng = np.random.RandomState(1000 * n_add + rep)
        pick = rng.choice(len(yg), n_add, replace=False)
        rest = np.setdiff1d(np.arange(len(yg)), pick)
        for n_pc in (8, 30):
            Zs, Zg = d[n_pc]
            for model in ("LR", "GB"):
                for strategy in ("pooled", "target_only"):
                    pred = L.fit_predict(model, strategy, Zs, ys, Zg[pick], yg[pick], Zg[rest], seed=rep)
                    if pred is None:
                        continue
                    a, f, r0, r1 = L.scores(yg[rest], pred)
                    out.append(row(block="D4_SNV", site="Glasgow", protocol="paper_style_random_split",
                                   features="SNV+PCA%d" % n_pc, model=model, strategy=strategy, n_add=n_add, rep=rep, acc=a, f1=f))
    return out


def task_tl(data_dir, rep):
    setup(data_dir)
    Xg, yg, _ = G["Glasgow"]
    Xs, ys, _ = G["Ifakara_cohort"]
    out = []
    if "full" not in G:
        sc = StandardScaler().fit(Xs)
        G["full"] = (sc.transform(Xs), sc.transform(Xg))
        # D3: each insectary standardised on its own, then PCA(8) fitted on the standardised source
        Zs_own = StandardScaler().fit_transform(Xs); Zg_own = StandardScaler().fit_transform(Xg)
        from sklearn.decomposition import PCA
        pca = PCA(8, svd_solver="full", whiten=True).fit(Zs_own)
        G["own"] = (pca.transform(Zs_own), pca.transform(Zg_own))
    Fs, Fg = G["full"]
    Os, Og = G["own"]
    if rep == 0:
        for model in ("LR", "GB"):
            a, f, r0, r1 = L.scores(yg, L.fit_predict(model, "source_only", Os, ys, None, None, Og))
            out.append(row(block="D3_per_site_standardisation", site="Glasgow", protocol="source_only", features="PCA8",
                           model=model, strategy="source_only", n_add=0, rep=0, acc=a, f1=f))
    for n_add in (33, 82):
        rng = np.random.RandomState(1000 * n_add + rep)
        pick = rng.choice(len(yg), n_add, replace=False)
        rest = np.setdiff1d(np.arange(len(yg)), pick)
        # D2 full spectrum, target spectra only
        for name, mdl in (("LR_ridge", LogisticRegression(C=0.01, max_iter=3000)), ("GB", L.make_model("GB", rep)),
                          ("1NN", KNeighborsClassifier(1))):
            if len(np.unique(yg[pick])) < 2:
                continue
            a, f, r0, r1 = L.scores(yg[rest], mdl.fit(Fg[pick], yg[pick]).predict(Fg[rest]))
            out.append(row(block="D2_full_spectrum", site="Glasgow", protocol="paper_style_random_split",
                           features="full_spectrum", model=name, strategy="target_only", n_add=n_add, rep=rep, acc=a, f1=f))
        # D2 full spectrum, source + target pooled (ridge logistic regression, and 1-NN)
        Xp = np.vstack([Fs, Fg[pick]]); yp = np.concatenate([ys, yg[pick]])
        for name, mdl in (("LR_ridge", LogisticRegression(C=0.01, max_iter=3000)), ("1NN", KNeighborsClassifier(1))):
            if name == "LR_ridge" and rep >= 5:
                continue
            a, f, r0, r1 = L.scores(yg[rest], mdl.fit(Xp, yp).predict(Fg[rest]))
            out.append(row(block="D2_full_spectrum", site="Glasgow", protocol="paper_style_random_split",
                           features="full_spectrum", model=name, strategy="pooled", n_add=n_add, rep=rep, acc=a, f1=f))
        if rep < 3:   # boosted trees on the full spectrum, pooled: slow, three repeats only
            a, f, r0, r1 = L.scores(yg[rest], L.make_model("GB", rep).fit(Xp, yp).predict(Fg[rest]))
            out.append(row(block="D2_full_spectrum", site="Glasgow", protocol="paper_style_random_split",
                           features="full_spectrum", model="GB", strategy="pooled", n_add=n_add, rep=rep, acc=a, f1=f))
        # D3 per-site standardisation, PCA(8)
        for model in ("LR", "GB"):
            for strategy in ("pooled", "target_only"):
                pred = L.fit_predict(model, strategy, Os, ys, Og[pick], yg[pick], Og[rest], seed=rep)
                if pred is None:
                    continue
                a, f, r0, r1 = L.scores(yg[rest], pred)
                out.append(row(block="D3_per_site_standardisation", site="Glasgow", protocol="paper_style_random_split",
                               features="PCA8", model=model, strategy=strategy, n_add=n_add, rep=rep, acc=a, f1=f))
    return out


def main(data_dir, out_csv, n_jobs=4):
    t0 = time.time()
    tasks = [(data_dir, site, cv, fold) for site in ("Glasgow", "Ifakara_cohort") for cv in ("random5", "grouped5")
             for fold in range(5)]
    res = L.run_tasks(task_cv, tasks, n_jobs)
    res += L.run_tasks(task_tl, [(data_dir, rep) for rep in range(20)], n_jobs)
    res += L.run_tasks(task_snv, [(data_dir, rep) for rep in range(20)], n_jobs)
    df = pd.DataFrame([r for out in res for r in out])
    df.to_csv(out_csv, index=False)
    print("rows", len(df), "wall_s", round(time.time() - t0, 1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4)
