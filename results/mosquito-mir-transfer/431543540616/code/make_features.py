"""Quality control, de-duplication, batch labels and a common wavenumber grid.

Usage: python -I make_features.py DATA_DIR
Reads DATA_DIR/meta_all.csv and DATA_DIR/spectra_raw.npz (from build_dataset.py);
writes DATA_DIR/meta.csv and DATA_DIR/features.npz.

Quality control follows the authors' published script ("Bad Blood 1.2" in
github.com/SimonAB/DL-MIRS_Siria_et_al, a later version of the "Loco mosquito" notebook the
paper cites), with the index arithmetic of that script on the header values of each file:
  LI  low intensity: mean absorbance from 600 cm-1 to the low-wavenumber end (or to 400) < 0.11
  AI  atmospheric interference: R^2 of a 5th-degree polynomial fit to 3900-3500 cm-1 < 0.96
  SA  abnormal background: absorbance at 1900 cm-1 outside [q1 - 2.5 IQR, q3 + 2.5 IQR], quartiles
      taken over the spectra that passed LI and AI in the paper's two datasets
      (all Glasgow An. arabiensis + the first sugar-fed Ifakara cohort).
"""
import sys, os, hashlib
import numpy as np, pandas as pd

GRIDS = {  # declared header -> (start, end, n) used for wavenumber assignment
    "4000_400_3601": (4000.0, 400.0, 3601),
    "3997_500_1701": (3997.0, 500.0, 1701),
    "4500_400_4101": (4500.0, 400.0, 4101),
    "10000_400_9601": (10000.0, 400.0, 9601),
    # Ifakara files declare 3997 -> 502 with 1702 points, but the last value is 0.0000 in every
    # file (padding). The 1701 real points are assigned to 3997 -> 500 (see RESULT.md).
    "3997_502_1702": (3997.0, 500.0, 1701),
}
DECLARED = {k: tuple([float(k.split("_")[0]), float(k.split("_")[1]), int(k.split("_")[2])]) for k in GRIDS}
COMMON = np.arange(3996.0, 501.0, -2.0)  # 3996, 3994, ..., 502  (1748 features)


def idx(a, b, c, w):
    return int(round(((c - 1) / (b - a)) * (w - a) + 1)) - 1


def r2_poly(y, deg=5):
    x = np.arange(len(y), dtype=float)
    co = np.polyfit(x, y, deg)
    yh = np.polyval(co, x)
    yb = y.mean()
    return ((yh - yb) ** 2).sum() / ((y - yb) ** 2).sum()


def main(D, declared_grid_for_T=False):
    m = pd.read_csv(os.path.join(D, "meta_all.csv"), dtype={"date1": str, "date2": str})
    Z = np.load(os.path.join(D, "spectra_raw.npz"))
    n = len(m)
    li = np.zeros(n); r2 = np.zeros(n); a1900 = np.zeros(n)
    X = np.zeros((n, len(COMMON)), dtype=np.float32)
    for g in GRIDS:
        A = Z["g_" + g]
        sub = m[m.grid == g]
        a, b, c = DECLARED[g]
        ga, gb, gc = GRIDS[g] if not (declared_grid_for_T and g == "3997_502_1702") else DECLARED[g]
        w = np.linspace(ga, gb, gc)
        for ridx, row in zip(sub.index, sub.row_in_grid):
            y = A[row].astype(float)
            sta = idx(a, b, c, 600)
            end = c if (400 < b < 600) else idx(a, b, c, 400)
            li[ridx] = y[sta:end].mean()
            r2[ridx] = r2_poly(y[idx(a, b, c, 3900):idx(a, b, c, 3500)])
            a1900[ridx] = y[idx(a, b, c, 1900)]
            X[ridx] = np.interp(COMMON[::-1], w[::-1], y[:gc][::-1])[::-1]
    m["li_mean"] = li; m["r2_3900_3500"] = r2; m["a1900"] = a1900
    d1 = pd.to_datetime(m.date1, format="%y%m%d"); d2 = pd.to_datetime(m.date2, format="%y%m%d")
    coll = pd.concat([d1, d2], axis=1).min(axis=1); meas = pd.concat([d1, d2], axis=1).max(axis=1)
    m["coll"] = coll.dt.strftime("%y%m%d"); m["meas"] = meas.dt.strftime("%y%m%d")
    m["store_days"] = (meas - coll).dt.days
    # inferred, not recorded: collection date minus age in days
    m["emerge_inferred"] = (coll - pd.to_timedelta(m.age, unit="D")).dt.strftime("%y%m%d")
    m["site"] = m.country.map({"S": "Glasgow", "T": "Ifakara"})
    m["y_old"] = (m.age >= 10).astype(int)  # 0: 1-9 days, 1: 10-17 days
    m["paper_set"] = (m.country == "S") | ((m.country == "T") & (m.status == "SF") & (m.emerge_inferred == "171128"))
    pool = m[m.paper_set]
    ok1 = (pool.li_mean >= 0.11) & (pool.r2_3900_3500 >= 0.96)
    q3, q1 = np.percentile(pool[ok1].a1900, [75, 25]); ir = q3 - q1
    lo, hi = q1 - 2.5 * ir, q3 + 2.5 * ir
    m["qc_LI"] = m.li_mean < 0.11
    m["qc_AI"] = (~m.qc_LI) & (m.r2_3900_3500 < 0.96)
    m["qc_SA"] = (~m.qc_LI) & (~m.qc_AI) & ((m.a1900 > hi) | (m.a1900 < lo))
    m["qc_ok"] = ~(m.qc_LI | m.qc_AI | m.qc_SA)
    # exact duplicates: same absorbance vector under several file names
    m = m.sort_values(["site", "file"]).reset_index()
    X = X[m["index"].values]
    m = m.drop(columns=["index"])
    m["dup_group_size"] = m.groupby("sha1").sha1.transform("size")
    m["dup_first"] = ~m.sha1.duplicated()
    stat = m.groupby("sha1").status.agg(lambda s: "/".join(sorted(set(s))))
    m["status_dedup"] = m.sha1.map(stat)
    # batch labels built only from recorded fields
    m["batch_coll"] = m.site.str[0] + "c" + m.coll
    m["batch_cm"] = m.site.str[0] + m.coll + "_" + m.meas
    # connected components of the collection-date / measurement-date graph (per site):
    comp = {}
    for site, sub in m.groupby("site"):
        parent = {}

        def find(x):
            while parent.setdefault(x, x) != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for c_, me in zip(sub.coll, sub.meas):
            ra, rb = find("c" + c_), find("m" + me)
            if ra != rb:
                parent[ra] = rb
        for i, c_ in zip(sub.index, sub.coll):
            comp[i] = site[0] + "k" + find("c" + c_)[1:]
    m["batch_comp"] = pd.Series(comp)
    keep = m.qc_ok.values
    m_out = m[keep].reset_index(drop=True)
    Xk = X[keep]
    suffix = "_declaredT" if declared_grid_for_T else ""
    m_out.to_csv(os.path.join(D, "meta%s.csv" % suffix), index=False)
    np.savez_compressed(os.path.join(D, "features%s.npz" % suffix), X=Xk, wn=COMMON)
    print("SA fences", lo, hi)
    print("all files", len(m), "passed QC", int(keep.sum()))
    for site in ("Glasgow", "Ifakara"):
        s = m[m.site == site]
        print(site, "files", len(s), "LI", int(s.qc_LI.sum()), "AI", int(s.qc_AI.sum()), "SA", int(s.qc_SA.sum()),
              "kept", int(s.qc_ok.sum()), "kept unique", int((s.qc_ok & s.dup_first).sum()))
    p = m[m.paper_set & (m.site == "Ifakara")]
    print("Ifakara paper cohort files", len(p), "kept", int(p.qc_ok.sum()))
    print("features", Xk.shape, "sha1 of X", hashlib.sha1(Xk.tobytes()).hexdigest()[:16])


if __name__ == "__main__":
    main(sys.argv[1], declared_grid_for_T=(len(sys.argv) > 2 and sys.argv[2] == "declaredT"))
