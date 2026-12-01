"""E2-E6. Learning curves for the number of target spectra added, and the diversity experiments.

Usage: python exp_curves.py DATA_DIR OUT_DIR CONFIG [n_jobs]
Every configuration fixes: the source set, the target set, how the target is split into a transfer pool
and a held-out test set (whole date-linked groups unless stated), the PCA dimension, models, strategies,
the k grid (target spectra per age class) and the number of resamples.
The held-out test set is never used for fitting (scaler, PCA, classifier) or for choosing anything.
Writes OUT_DIR/runs_<CONFIG>.csv (one row per fitted model) and, for the main configurations,
OUT_DIR/correct_<CONFIG>.npz (per test spectrum, the share of resamples in which it was classified
correctly; used for the bootstrap over held-out batches).
"""
import mirlib as L  # first: pins BLAS/OpenMP to one thread
import sys, os, time
import numpy as np, pandas as pd

K = L.K_GRID
CONFIGS = {
    # Main curve: Ifakara (paper-like source) -> Glasgow, held-out test made of whole date-linked groups.
    "I2G_main": dict(src="cohort", tgt="Glasgow", split="group", split_seed=0, n_pc=8, models=("LR", "GB"),
                     strategies=("pooled", "weighted", "target_only"), ks=K, R=50, schemes=("random",), keep_correct=True),
    # Same, but the target is split at random (transfer and test spectra share batches, as in the paper).
    "I2G_randomsplit": dict(src="cohort", tgt="Glasgow", split="random", split_seed=0, n_pc=8, models=("LR", "GB"),
                            strategies=("pooled", "target_only"), ks=K, R=30, schemes=("random",)),
    # Reverse direction: Glasgow -> all Ifakara laboratory An. arabiensis spectra.
    "G2I_main": dict(src="Glasgow", tgt="Ifakara_all", split="group", split_seed=0, n_pc=8, models=("LR", "GB"),
                     strategies=("pooled", "weighted", "target_only"), ks=K, R=30, schemes=("random",), keep_correct=True),
    # Diversity of the added target spectra at fixed k.
    "I2G_diversity": dict(src="cohort", tgt="Glasgow", split="group", split_seed=0, n_pc=8, models=("LR", "GB"),
                          strategies=("pooled", "target_only"), ks=(5, 10, 20), R=40,
                          schemes=("random", "one_date", "many_dates", "one_age", "all_ages", "one_status", "all_status")),
    # Four other pool/test partitions (robustness of the main curve to the choice of held-out batches).
    "I2G_altsplits": dict(src="cohort", tgt="Glasgow", split="group", split_seed=(1, 2, 3, 4), n_pc=8, models=("LR", "GB"),
                          strategies=("pooled", "target_only"), ks=(0, 5, 20, 100, 200), R=15, schemes=("random",)),
    # Diversity of the source set at fixed size.
    "I2G_sourcediv": dict(src=("cohort", "multi_same_size", "Ifakara_all"), tgt="Glasgow", split="group", split_seed=0,
                          n_pc=8, models=("LR", "GB"), strategies=("pooled",), ks=(0, 5, 20, 100), R=30, schemes=("random",)),
    # 30 principal components instead of 8.
    "I2G_pc30": dict(src="cohort", tgt="Glasgow", split="group", split_seed=0, n_pc=30, models=("LR", "GB"),
                     strategies=("pooled", "target_only"), ks=K, R=20, schemes=("random",)),
    "smoke": dict(src=("cohort", "multi_same_size"), tgt="Glasgow", split="group", split_seed=0, n_pc=8,
                  models=("LR", "GB"), strategies=("pooled", "weighted", "target_only"), ks=(0, 5), R=2,
                  schemes=("random", "one_date", "many_dates", "one_age", "all_ages", "one_status", "all_status"),
                  keep_correct=True),
}
G = {}


def data(data_dir):
    if "X" not in G:
        G["X"], G["wn"], G["m"] = L.load(data_dir)
    return G["X"], G["m"]


def source_rows(m, src, rep):
    if src == "cohort":            # the paper-like source: first sugar-fed Ifakara cohort
        return np.where((m.site == "Ifakara") & m.paper_set)[0]
    if src == "Ifakara_all":       # every Ifakara An. arabiensis laboratory spectrum that passed quality control
        return np.where(m.site == "Ifakara")[0]
    if src == "Glasgow":           # unique Glasgow spectra
        return np.where((m.site == "Glasgow") & m.dup_first)[0]
    if src == "multi_same_size":   # same size and age make-up as the cohort, drawn from all cohorts and statuses
        rng = np.random.RandomState(7000 + rep)
        coh = m[(m.site == "Ifakara") & m.paper_set]
        allI = m[m.site == "Ifakara"]
        rows = []
        for age, n in coh.groupby("age").size().items():
            cand = allI.index[allI.age == age].values
            rows.append(rng.choice(cand, n, replace=False))
        return np.sort(np.concatenate(rows))
    raise ValueError(src)


def target_split(m, tgt, split, split_seed):
    if tgt == "Glasgow":
        rows = np.where((m.site == "Glasgow") & m.dup_first)[0]; gcol = "batch_comp"
    else:
        rows = np.where(m.site == "Ifakara")[0]; gcol = "batch_comp"
    mt = m.iloc[rows].reset_index(drop=True)
    if split == "group":
        is_test, attempt = L.group_split(mt, gcol, seed=L.SPLIT_SEED + 1000 * split_seed)
    else:  # spectrum-level random split of the same size as the group split (transfer and test share batches)
        ref, _ = L.group_split(mt, gcol, seed=L.SPLIT_SEED)
        rng = np.random.RandomState(L.SPLIT_SEED + 1000 * split_seed)
        is_test = np.zeros(len(mt), bool)
        is_test[rng.choice(len(mt), int(ref.sum()), replace=False)] = True
        attempt = -1
    return rows, mt, is_test, gcol, attempt


def draw(rng, pool, c, k, scheme):
    """Indices (into the pool arrays) of k spectra of class c under a sampling scheme; None if impossible."""
    idx = np.where(pool["y"] == c)[0]
    if scheme == "random":
        return rng.choice(idx, k, replace=False)
    col = {"one_date": "coll", "many_dates": "coll", "one_age": "age", "all_ages": "age",
           "one_status": "status", "all_status": "status"}[scheme]
    v = pool[col][idx]
    if col == "status":            # spectra whose status is ambiguous in the deposit are left out
        ok = np.isin(v, ["SF", "BF", "GR"]); idx, v = idx[ok], v[ok]
    levels, counts = np.unique(v, return_counts=True)
    if scheme.startswith("one_"):
        ok = levels[counts >= k]
        if len(ok) == 0:
            return None
        lev = ok[rng.randint(len(ok))]
        return rng.choice(idx[v == lev], k, replace=False)
    # spread: as evenly as possible over as many levels as possible
    order = rng.permutation(len(levels))
    take = {lev: 0 for lev in levels}
    left = k
    while left > 0:
        progressed = False
        for j in order:
            if left == 0:
                break
            if take[levels[j]] < counts[j]:
                take[levels[j]] += 1; left -= 1; progressed = True
        if not progressed:
            return None
    out = [rng.choice(idx[v == lev], n, replace=False) for lev, n in take.items() if n > 0]
    return np.concatenate(out)


def prepare(data_dir, cfg, src, split_seed, rep):
    """Source scores, pool and test arrays; cached per worker for deterministic sources."""
    key = (cfg["tgt"], cfg["split"], split_seed, cfg["n_pc"], src, rep if src == "multi_same_size" else -1)
    if key in G:
        return G[key]
    X, m = data(data_dir)
    srows = source_rows(m, src, rep)
    rows, mt, is_test, gcol, attempt = target_split(m, cfg["tgt"], cfg["split"], split_seed)
    red = L.Reducer(cfg["n_pc"]).fit(X[srows])
    Zt = red.transform(X[rows])
    pool = dict(Z=Zt[~is_test], y=mt.y_old.values[~is_test], coll=mt.coll.values[~is_test], age=mt.age.values[~is_test],
                status=mt.status_dedup.values[~is_test])
    out = dict(Zs=red.transform(X[srows]), ys=m.y_old.values[srows], pool=pool, Ztest=Zt[is_test],
               ytest=mt.y_old.values[is_test], n_src=len(srows))
    if src != "multi_same_size":
        G[key] = out
    return out


def task(data_dir, name, src, split_seed, rep):
    cfg = CONFIGS[name]
    d = prepare(data_dir, cfg, src, split_seed, rep)
    Zs, ys, pool, Ztest, ytest = d["Zs"], d["ys"], d["pool"], d["Ztest"], d["ytest"]
    rows, correct = [], {}
    for scheme in cfg["schemes"]:
        for k in cfg["ks"]:
            if k == 0 and rep > 0 and src != "multi_same_size":
                continue   # no target spectra: nothing to resample (GB and LR are deterministic)
            rng = np.random.RandomState(100000 * (1 + cfg["schemes"].index(scheme)) + 1000 * k + rep + 17 * split_seed)
            if k == 0:
                sel = np.array([], dtype=int)
            else:
                parts = [draw(rng, pool, c, k, scheme) for c in (0, 1)]
                if any(p is None for p in parts):
                    continue
                sel = np.concatenate(parts)
            Zk, yk = pool["Z"][sel], pool["y"][sel]
            for model in cfg["models"]:
                for strategy in cfg["strategies"]:
                    if k == 0 and strategy != "pooled":
                        continue
                    pred = L.fit_predict(model, strategy, Zs, ys, Zk if k else None, yk if k else None, Ztest, seed=rep)
                    if pred is None:
                        continue
                    a, f, r0, r1 = L.scores(ytest, pred)
                    rows.append(dict(config=name, source=src, split_seed=split_seed, scheme=scheme, model=model,
                                     strategy=strategy, k=k, rep=rep, n_target=len(sel), n_source=d["n_src"],
                                     n_dates=len(set(pool["coll"][sel])), n_ages=len(set(pool["age"][sel])),
                                     acc=a, f1=f, recall_young=r0, recall_old=r1))
                    if cfg.get("keep_correct"):
                        correct[(model, strategy, k)] = (pred == ytest).astype(np.uint8)
    if rep == 0 and "random" in cfg["schemes"] and src != "multi_same_size":
        # reference: the whole transfer pool (not class-balanced)
        for model in cfg["models"]:
            for strategy in cfg["strategies"]:
                pred = L.fit_predict(model, strategy, Zs, ys, pool["Z"], pool["y"], Ztest, seed=0)
                a, f, r0, r1 = L.scores(ytest, pred)
                rows.append(dict(config=name, source=src, split_seed=split_seed, scheme="whole_pool", model=model,
                                 strategy=strategy, k=-1, rep=0, n_target=len(pool["y"]), n_source=d["n_src"],
                                 n_dates=len(set(pool["coll"])), n_ages=len(set(pool["age"])),
                                 acc=a, f1=f, recall_young=r0, recall_old=r1))
    return rows, correct


def describe_split(data_dir, name):
    cfg = CONFIGS[name]
    X, m = data(data_dir)
    seeds = cfg["split_seed"] if isinstance(cfg["split_seed"], tuple) else (cfg["split_seed"],)
    out = []
    for s in seeds:
        rows, mt, is_test, gcol, attempt = target_split(m, cfg["tgt"], cfg["split"], s)
        for part, msk in (("pool", ~is_test), ("test", is_test)):
            sub = mt[msk]
            out.append(dict(config=name, split_seed=s, attempt=attempt, part=part, n=len(sub), young=int((sub.y_old == 0).sum()),
                            old=int((sub.y_old == 1).sum()), groups=sub[gcol].nunique(), coll_dates=sub.coll.nunique(),
                            meas_dates=sub.meas.nunique(), ages=" ".join(map(str, sorted(sub.age.unique()))),
                            shared_coll_dates=len(set(mt.coll[is_test]) & set(mt.coll[~is_test])),
                            shared_meas_dates=len(set(mt.meas[is_test]) & set(mt.meas[~is_test])),
                            shared_sha1=len(set(mt.sha1[is_test]) & set(mt.sha1[~is_test]))))
        if cfg.get("keep_correct"):
            mt[is_test][["file", "sha1", "age", "status_dedup", "coll", "meas", gcol, "y_old"]].to_csv(
                os.path.join(G["out_dir"], "testset_%s.csv" % name), index=False)
    return out


def main(data_dir, out_dir, name, n_jobs=4):
    t0 = time.time()
    cfg = CONFIGS[name]
    os.makedirs(out_dir, exist_ok=True)
    G["out_dir"] = out_dir
    pd.DataFrame(describe_split(data_dir, name)).to_csv(os.path.join(out_dir, "split_%s.csv" % name), index=False)
    srcs = cfg["src"] if isinstance(cfg["src"], tuple) else (cfg["src"],)
    seeds = cfg["split_seed"] if isinstance(cfg["split_seed"], tuple) else (cfg["split_seed"],)
    tasks = [(data_dir, name, s, sd, rep) for s in srcs for sd in seeds for rep in range(cfg["R"])]
    res = L.run_tasks(task, tasks, n_jobs)
    df = pd.DataFrame([r for rows, _ in res for r in rows])
    df.to_csv(os.path.join(out_dir, "runs_%s.csv" % name), index=False)
    if cfg.get("keep_correct"):
        acc = {}
        for _, correct in res:
            for key, v in correct.items():
                s, n = acc.get(key, (0, 0))
                acc[key] = (s + v.astype(float), n + 1)
        np.savez_compressed(os.path.join(out_dir, "correct_%s.npz" % name),
                            **{"%s|%s|%d" % key: s / n for key, (s, n) in acc.items()},
                            **{"n|%s|%s|%d" % key: np.array(n) for key, (s, n) in acc.items()})
    wall = time.time() - t0
    print(name, "rows", len(df), "wall_s", round(wall, 1), flush=True)
    L.log_compute("exp_curves %s" % name, wall, float("nan"), os.path.join(out_dir, "compute.log"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 4)
