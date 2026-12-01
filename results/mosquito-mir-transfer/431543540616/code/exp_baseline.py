"""E1. Check of the pipeline against the paper's qualitative baseline (paper-style protocol).

Usage: python exp_baseline.py DATA_DIR OUT_CSV [n_jobs] [R]
Source: the paper-like Ifakara set (first sugar-fed cohort, 1720 spectra after quality control).
Target: the Glasgow An. arabiensis laboratory spectra, (a) the 1635 files that pass quality control,
duplicates included as in the paper, and (b) the 1588 unique spectra.
Protocol as in the paper: random selection of 33 (2%) or 82 (5%) Glasgow spectra, test on all remaining
Glasgow spectra (a random split, so transfer and test spectra share batches).
Standardisation and PCA are fitted on the source spectra only.
"""
import mirlib as L  # first: pins BLAS/OpenMP to one thread
import sys, time
import numpy as np, pandas as pd
from sklearn.model_selection import StratifiedKFold, GroupKFold

G = {}


def setup(data_dir):
    X, wn, m = L.load(data_dir)
    src = np.where((m.site == "Ifakara") & m.paper_set)[0]
    G["Xs"] = X[src]; G["ys"] = m.y_old.values[src]; G["coll_s"] = m.coll.values[src]
    for tname, tmask in (("Glasgow_1635_with_duplicates", (m.site == "Glasgow")),
                         ("Glasgow_1588_unique", (m.site == "Glasgow") & m.dup_first)):
        tg = np.where(tmask)[0]
        G[tname] = (X[tg], m.y_old.values[tg])


def task_cv(data_dir, n_pc, cvname, fold):
    if not G:
        setup(data_dir)
    Xs, ys = G["Xs"], G["ys"]
    if cvname == "random5":
        splits = list(StratifiedKFold(5, shuffle=True, random_state=0).split(Xs, ys))
    else:
        splits = list(GroupKFold(5).split(Xs, ys, G["coll_s"]))
    tr, te = splits[fold]
    red = L.Reducer(n_pc).fit(Xs[tr])
    Ztr, Zte = red.transform(Xs[tr]), red.transform(Xs[te])
    out = []
    for model in ("LR", "GB", "MLP"):
        pred = L.make_model(model, 0).fit(Ztr, ys[tr]).predict(Zte)
        a, f, r0, r1 = L.scores(ys[te], pred)
        out.append(dict(n_pc=n_pc, target_set="-", protocol="within_Ifakara_" + cvname, model=model, strategy="-",
                        n_add=0, rep=fold, acc=a, f1=f, recall_young=r0, recall_old=r1))
    return out


def task_tl(data_dir, n_pc, tname, rep):
    if not G:
        setup(data_dir)
    key = ("red", n_pc)
    if key not in G:
        red = L.Reducer(n_pc).fit(G["Xs"])
        G[key] = (red, red.transform(G["Xs"]))
    red, Zs = G[key]
    ys = G["ys"]
    kz = ("Z", n_pc, tname)
    if kz not in G:
        G[kz] = red.transform(G[tname][0])
    Zg, yg = G[kz], G[tname][1]
    out = []
    if rep == 0:
        for model in ("LR", "GB", "MLP"):
            pred = L.fit_predict(model, "source_only", Zs, ys, None, None, Zg, seed=0)
            a, f, r0, r1 = L.scores(yg, pred)
            out.append(dict(n_pc=n_pc, target_set=tname, protocol="source_only", model=model, strategy="source_only",
                            n_add=0, rep=0, acc=a, f1=f, recall_young=r0, recall_old=r1))
    for n_add in (33, 82):
        rng = np.random.RandomState(1000 * n_add + rep)
        pick = rng.choice(len(Zg), n_add, replace=False)
        rest = np.setdiff1d(np.arange(len(Zg)), pick)
        for model in ("LR", "GB", "MLP"):
            for strategy in ("pooled", "weighted", "target_only"):
                if model == "MLP" and (strategy == "weighted" or n_pc != 8 or rep >= 20):
                    continue  # sklearn's MLP takes no sample weights; MLP kept small to save compute
                pred = L.fit_predict(model, strategy, Zs, ys, Zg[pick], yg[pick], Zg[rest], seed=rep)
                if pred is None:
                    continue
                a, f, r0, r1 = L.scores(yg[rest], pred)
                out.append(dict(n_pc=n_pc, target_set=tname, protocol="paper_style_random_split", model=model,
                                strategy=strategy, n_add=n_add, rep=rep, acc=a, f1=f, recall_young=r0, recall_old=r1))
    return out


def main(data_dir, out_csv, n_jobs=4, R=50):
    t0, c0 = time.time(), L.cpu_seconds()
    tasks_cv = [(data_dir, n_pc, cv, fold) for n_pc in (8, 30) for cv in ("random5", "by_collection_date5") for fold in range(5)]
    tasks_tl = [(data_dir, n_pc, t, rep) for n_pc in (8, 30) for t in ("Glasgow_1635_with_duplicates", "Glasgow_1588_unique")
                for rep in range(R)]
    res = L.run_tasks(task_cv, tasks_cv, n_jobs) + L.run_tasks(task_tl, tasks_tl, n_jobs)
    df = pd.DataFrame([r for out in res for r in out])
    df.to_csv(out_csv, index=False)
    wall, cpu = time.time() - t0, L.cpu_seconds() - c0
    print("rows", len(df), "wall_s", round(wall, 1), "cpu_s", round(cpu, 1))
    L.log_compute("exp_baseline R=%d" % R, wall, cpu, out_csv.replace(".csv", "") + "_compute.log")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4, int(sys.argv[4]) if len(sys.argv) > 4 else 50)
