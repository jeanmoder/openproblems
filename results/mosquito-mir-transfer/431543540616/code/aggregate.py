"""Summaries, intervals and figures from the per-run tables.

Usage: python aggregate.py WORK_DIR OUT_DIR
WORK_DIR holds e1_baseline.csv, diag.csv and runs/ (from exp_baseline.py, exp_diagnostics.py, exp_curves.py).
Writes summary tables and compressed per-run tables to OUT_DIR/data and figures to OUT_DIR/figures.
"""
import sys, os, glob, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MARGINS = (0.01, 0.02)


def q(x, p):
    return float(np.percentile(np.asarray(x, float), p))


def summ(df, by, cols=("acc", "f1")):
    rows = []
    for key, g in df.groupby(by, dropna=False):
        r = dict(zip(by, key if isinstance(key, tuple) else (key,)))
        r["n_runs"] = len(g)
        for c in cols:
            v = g[c].dropna().values
            r[c + "_mean"] = float(v.mean()); r[c + "_sd"] = float(v.std(ddof=1)) if len(v) > 1 else 0.0
            r[c + "_p2.5"] = q(v, 2.5); r[c + "_p97.5"] = q(v, 97.5)
        for c in ("recall_young", "recall_old"):
            if c in g:
                r[c + "_mean"] = float(g[c].mean())
        rows.append(r)
    return pd.DataFrame(rows)


def plateau_table(cs):
    rows = []
    keys = ["config", "source", "split_seed", "scheme", "model", "strategy"]
    for key, g in cs[cs.k >= 0].groupby(keys):
        g = g.sort_values("k")
        if g.k.max() < 100 or len(g) < 4:
            continue
        kmax = int(g.k.max())
        plat = float(g.acc_mean.values[-1])
        r = dict(zip(keys, key)); r.update(k_max=kmax, acc_at_k_max=plat, f1_at_k_max=float(g.f1_mean.values[-1]))
        wp = cs[(cs.k == -1) & (cs.config == r["config"]) & (cs.source == r["source"]) & (cs.split_seed == r["split_seed"])
                & (cs.model == r["model"]) & (cs.strategy == r["strategy"])]
        r["acc_whole_pool"] = float(wp.acc_mean.values[0]) if len(wp) else np.nan
        r["n_whole_pool"] = int(wp.n_target_mean.values[0]) if len(wp) else -1
        k0 = g[g.k == 0]
        r["acc_at_k0"] = float(k0.acc_mean.values[0]) if len(k0) else np.nan
        for d in MARGINS:
            inside = (g.acc_mean.values >= plat - d)
            kk = None
            for i in range(len(g)):          # smallest k from which the mean stays within the margin
                if inside[i:].all():
                    kk = int(g.k.values[i]); break
            r["k_within_%.2f" % d] = kk
        r["gain_k_max_vs_k0"] = plat - r["acc_at_k0"] if not np.isnan(r["acc_at_k0"]) else np.nan
        r["still_rising_by_whole_pool"] = bool(r["acc_whole_pool"] - plat > 0.02) if len(wp) else None
        rows.append(r)
    return pd.DataFrame(rows)


def diversity_table(runs, seed=0):
    rng = np.random.RandomState(seed)
    rows = []
    for (cfg, model, strategy, k), g in runs.groupby(["config", "model", "strategy", "k"]):
        base = g[g.scheme == "random"].acc.values
        for scheme, gs in g.groupby("scheme"):
            v = gs.acc.values
            r = dict(config=cfg, model=model, strategy=strategy, k=k, scheme=scheme, n_runs=len(v), acc_mean=float(v.mean()),
                     acc_p2_5=q(v, 2.5), acc_p97_5=q(v, 97.5), f1_mean=float(gs.f1.mean()),
                     mean_n_dates=float(gs.n_dates.mean()), mean_n_ages=float(gs.n_ages.mean()))
            if scheme != "random" and len(base):
                d = [rng.choice(v, len(v)).mean() - rng.choice(base, len(base)).mean() for _ in range(4000)]
                r.update(diff_vs_random=float(v.mean() - base.mean()), diff_lo=q(d, 2.5), diff_hi=q(d, 97.5))
            rows.append(r)
    return pd.DataFrame(rows)


def paired_contrasts(runs, pairs, seed=0):
    """Difference in mean accuracy between two schemes (independent draws), bootstrap over resamples."""
    rng = np.random.RandomState(seed)
    rows = []
    for (cfg, model, strategy, k), g in runs.groupby(["config", "model", "strategy", "k"]):
        for a, b in pairs:
            va, vb = g[g.scheme == a].acc.values, g[g.scheme == b].acc.values
            if len(va) == 0 or len(vb) == 0:
                continue
            d = [rng.choice(va, len(va)).mean() - rng.choice(vb, len(vb)).mean() for _ in range(4000)]
            rows.append(dict(config=cfg, model=model, strategy=strategy, k=k, contrast="%s minus %s" % (a, b),
                             diff=float(va.mean() - vb.mean()), diff_lo=q(d, 2.5), diff_hi=q(d, 97.5)))
    return pd.DataFrame(rows)


def batch_bootstrap(work, cfg, seed=0, B=4000):
    f = os.path.join(work, "runs", "correct_%s.npz" % cfg)
    t = os.path.join(work, "runs", "testset_%s.csv" % cfg)
    if not (os.path.exists(f) and os.path.exists(t)):
        return pd.DataFrame()
    z = np.load(f); ts = pd.read_csv(t)
    grp = ts["batch_comp"].values
    groups = np.unique(grp)
    idx = [np.where(grp == g)[0] for g in groups]
    rng = np.random.RandomState(seed)
    draws = rng.randint(0, len(groups), size=(B, len(groups)))
    rows = []
    for key in z.files:
        if key.startswith("n|"):
            continue
        model, strategy, k = key.split("|")
        c = z[key]
        sums = np.array([c[i].sum() for i in idx]); ns = np.array([len(i) for i in idx])
        boot = sums[draws].sum(1) / ns[draws].sum(1)
        per_group = sums / ns
        rows.append(dict(config=cfg, model=model, strategy=strategy, k=int(k), n_test=len(c), n_test_groups=len(groups),
                         acc_mean=float(c.mean()), boot_lo=q(boot, 2.5), boot_hi=q(boot, 97.5),
                         group_acc_min=float(per_group.min()), group_acc_median=float(np.median(per_group)),
                         group_acc_max=float(per_group.max())))
    return pd.DataFrame(rows).sort_values(["model", "strategy", "k"])


def paired_batch_bootstrap(work, cfg, seed=0, B=4000):
    """Differences in accuracy between two settings on the same held-out spectra, bootstrap over batches."""
    f = os.path.join(work, "runs", "correct_%s.npz" % cfg)
    t = os.path.join(work, "runs", "testset_%s.csv" % cfg)
    z = np.load(f); ts = pd.read_csv(t)
    grp = ts["batch_comp"].values
    groups = np.unique(grp)
    idx = [np.where(grp == g)[0] for g in groups]
    ns = np.array([len(i) for i in idx])
    rng = np.random.RandomState(seed)
    draws = rng.randint(0, len(groups), size=(B, len(groups)))
    rows = []
    for model in ("LR", "GB"):
        for (sa, ka), (sb, kb) in ((("target_only", 200), ("pooled", 0)), (("target_only", 20), ("pooled", 0)),
                                   (("pooled", 200), ("pooled", 0)), (("weighted", 200), ("pooled", 0)),
                                   (("target_only", 200), ("pooled", 200)), (("target_only", 200), ("target_only", 20))):
            a = z["%s|%s|%d" % (model, sa, ka)]; b = z["%s|%s|%d" % (model, sb, kb)]
            dsum = np.array([(a[i] - b[i]).sum() for i in idx])
            boot = dsum[draws].sum(1) / ns[draws].sum(1)
            rows.append(dict(config=cfg, model=model, contrast="%s k=%d minus %s k=%d" % (sa, ka, sb, kb),
                             diff=float((a - b).mean()), boot_lo=q(boot, 2.5), boot_hi=q(boot, 97.5),
                             n_test=len(a), n_test_groups=len(groups)))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- figures (static PNG, light surface)
C = {"pooled": "#257de0", "weighted": "#f47230", "target_only": "#00b894"}   # validated 3-slot categorical set
LAB = {"pooled": "source + k target", "weighted": "source + k target, target up-weighted", "target_only": "k target only"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8, length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def fig_curves(cs, path):
    panels = [("I2G_main", "Ifakara → Glasgow\ntest: held-out batches"),
              ("I2G_randomsplit", "Ifakara → Glasgow\ntest: random split (batches shared)"),
              ("G2I_main", "Glasgow → Ifakara\ntest: held-out batches")]
    fig, axes = plt.subplots(2, 3, figsize=(10.5, 6.0), sharey=True)
    for r, model in enumerate(("LR", "GB")):
        for c, (cfg, title) in enumerate(panels):
            ax = axes[r, c]; style(ax)
            d = cs[(cs.config == cfg) & (cs.model == model) & (cs.scheme == "random") & (cs.k >= 0) & (cs.source != "multi_same_size")]
            ks = sorted(d.k.unique()); pos = {k: i for i, k in enumerate(ks)}
            ax.axhline(0.5, color=INK2, linewidth=0.8)
            for strat in ("pooled", "weighted", "target_only"):
                g = d[d.strategy == strat].sort_values("k")
                if not len(g):
                    continue
                x = [pos[k] for k in g.k]
                ax.fill_between(x, g["acc_p2.5"], g["acc_p97.5"], color=C[strat], alpha=0.10, linewidth=0)
                ax.plot(x, g.acc_mean, color=C[strat], linewidth=2, marker="o", markersize=5.5, markeredgecolor="white",
                        markeredgewidth=1.2, label=LAB[strat], solid_capstyle="round")
            ax.set_xticks(range(len(ks))); ax.set_xticklabels([str(k) for k in ks])
            ax.set_ylim(0.38, 1.0)
            if r == 0:
                ax.set_title(title, fontsize=9, color=INK, loc="left")
            if r == 1:
                ax.set_xlabel("target spectra added per age class (k)", fontsize=8.5, color=INK2)
            if c == 0:
                ax.set_ylabel(("logistic regression" if model == "LR" else "gradient boosting") + "\naccuracy on held-out target",
                              fontsize=8.5, color=INK2)
            if c < 2:   # the paper's reported accuracy on Glasgow after adding 33 Glasgow spectra (2%)
                ax.axhline(0.98, color=INK2, linewidth=0.8)
                if r == 0 and c == 1:
                    ax.text(-0.3, 0.965, "paper, after adding 33 Glasgow\nspectra: 0.96 to 1.00", fontsize=7.5,
                            color=INK2, ha="left", va="top")
            if r == 0 and c == 0:
                ends = d[d.k == max(ks)].set_index("strategy").acc_mean
                short = {"pooled": "source + k", "weighted": "up-weighted", "target_only": "target only"}
                for strat, v in ends.items():
                    ax.text(len(ks) - 0.75, v, short[strat], fontsize=7.5, color=INK, ha="left", va="center")
            ax.set_xlim(-0.4, len(ks) + 1.3)
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=8.5, labelcolor=INK)
    fig.suptitle("Accuracy against the number of target-insectary spectra added (8 PCA scores; mean and central 95% of resamples)",
                 fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)


def fig_diversity(dv, path):
    schemes = ["one_date", "one_age", "one_status", "random", "all_status", "all_ages", "many_dates"]
    names = ["one\ndate", "one\nage", "one\nstatus", "random\ndraw", "all\nstatuses", "all\nages", "many\ndates"]
    d0 = dv[(dv.config == "I2G_diversity") & (dv.strategy == "target_only")]
    ks = sorted(d0.k.unique())
    fig, axes = plt.subplots(2, len(ks), figsize=(10.5, 5.4), sharey=True)
    for r, model in enumerate(("LR", "GB")):
        for c, k in enumerate(ks):
            ax = axes[r, c]; style(ax)
            g = d0[(d0.model == model) & (d0.k == k)].set_index("scheme").reindex(schemes)
            x = np.arange(len(schemes))
            ax.axhline(0.5, color=INK2, linewidth=0.8)
            ax.vlines(x, g.acc_p2_5, g.acc_p97_5, color=C["target_only"], linewidth=2, alpha=0.35)
            ax.plot(x, g.acc_mean, linestyle="none", marker="o", markersize=7, color=C["target_only"], markeredgecolor="white",
                    markeredgewidth=1.5)
            for xi, sc_ in zip(x, schemes):
                v = g.acc_mean[sc_]
                if sc_ in ("one_date", "random", "many_dates") and not np.isnan(v):
                    ax.text(xi + 0.16, v, "%.2f" % v, fontsize=7.5, color=INK, ha="left", va="center")
            ax.set_xticks(x); ax.set_xticklabels(names, fontsize=7)
            ax.set_xlim(-0.6, len(schemes) - 0.2)
            ax.set_ylim(0.40, 0.75)
            if r == 0:
                ax.set_title("k = %d per age class" % k, fontsize=9, color=INK, loc="left")
            if c == 0:
                ax.set_ylabel(("logistic regression" if model == "LR" else "gradient boosting") + "\naccuracy, held-out batches",
                              fontsize=8.5, color=INK2)
    fig.suptitle("Where the k Glasgow spectra come from (models trained on the k target spectra only; mean and central 95% of resamples)",
                 fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=110, facecolor="white")
    plt.close(fig)


def main(work, out):
    data = os.path.join(out, "data"); figs = os.path.join(out, "figures")
    os.makedirs(data, exist_ok=True); os.makedirs(figs, exist_ok=True)
    # E1 baseline
    e1 = pd.read_csv(os.path.join(work, "e1_baseline.csv"))
    e1.to_csv(os.path.join(data, "runs_baseline.csv.gz"), index=False)
    b = summ(e1, ["protocol", "n_pc", "target_set", "model", "strategy", "n_add"])
    b.to_csv(os.path.join(data, "baseline_summary.csv"), index=False, float_format="%.4f")
    # curves
    frames = []
    for f in sorted(glob.glob(os.path.join(work, "runs", "runs_*.csv"))):
        d = pd.read_csv(f)
        if d.config.iloc[0] == "smoke":
            continue
        d.to_csv(os.path.join(data, os.path.basename(f) + ".gz"), index=False, float_format="%.5f")
        frames.append(d)
    runs = pd.concat(frames, ignore_index=True)
    cs = summ(runs, ["config", "source", "split_seed", "scheme", "model", "strategy", "k"])
    nt = runs.groupby(["config", "source", "split_seed", "scheme", "model", "strategy", "k"]).n_target.mean().rename("n_target_mean").reset_index()
    cs = cs.merge(nt, on=["config", "source", "split_seed", "scheme", "model", "strategy", "k"])
    cs.to_csv(os.path.join(data, "curve_summary.csv"), index=False, float_format="%.4f")
    pt = plateau_table(cs)
    pt.to_csv(os.path.join(data, "plateau.csv"), index=False, float_format="%.4f")
    div_runs = runs[runs.config.str.contains("diversity") & (runs.k > 0)]
    dv = diversity_table(div_runs)
    dv.to_csv(os.path.join(data, "diversity_summary.csv"), index=False, float_format="%.4f")
    pc = paired_contrasts(div_runs,
                          [("many_dates", "one_date"), ("all_ages", "one_age"), ("all_status", "one_status")])
    pc.to_csv(os.path.join(data, "diversity_contrasts.csv"), index=False, float_format="%.4f")
    # bootstrap over held-out batches: only where the test set has enough groups (Ifakara -> Glasgow: 16;
    # the reverse direction has 2 held-out groups, too few for a bootstrap)
    bb = batch_bootstrap(work, "I2G_main")
    bb.to_csv(os.path.join(data, "testbatch_bootstrap.csv"), index=False, float_format="%.4f")
    paired_batch_bootstrap(work, "I2G_main").to_csv(os.path.join(data, "testbatch_paired_contrasts.csv"), index=False,
                                                    float_format="%.4f")
    for f in glob.glob(os.path.join(work, "runs", "split_*.csv")) + glob.glob(os.path.join(work, "runs", "testset_*.csv")):
        if "smoke" in f:
            continue
        d = pd.read_csv(f)
        d.to_csv(os.path.join(data, os.path.basename(f) + (".gz" if "testset" in f else "")), index=False)
    dg = os.path.join(work, "diag.csv")
    if os.path.exists(dg):
        d = pd.read_csv(dg)
        d.to_csv(os.path.join(data, "runs_diagnostics.csv.gz"), index=False, float_format="%.5f")
        d.loc[d.block == "D1_within_site_cv", "n_add"] = 0   # there n_add held the training-fold size
        summ(d, ["block", "site", "protocol", "features", "model", "strategy", "n_add"]).to_csv(
            os.path.join(data, "diagnostics_summary.csv"), index=False, float_format="%.4f")
    fig_curves(cs, os.path.join(figs, "fig1_learning_curves.png"))
    if len(dv):
        fig_diversity(dv, os.path.join(figs, "fig2_target_diversity.png"))
    print("baseline rows", len(b), "curve rows", len(cs), "plateau rows", len(pt), "diversity rows", len(dv))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
