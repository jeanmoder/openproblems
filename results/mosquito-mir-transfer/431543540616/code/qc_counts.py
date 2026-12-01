"""How many spectra survive the cleaning script under its published variants, and what the deposit holds.

Usage: python -I qc_counts.py DATA_DIR CENTRAL_DIRECTORY_JSON OUT_DATA_DIR
Reads DATA_DIR/meta_all.csv and spectra_raw.npz (from build_dataset.py). Writes
OUT_DATA_DIR/qc_variant_counts.csv and OUT_DATA_DIR/deposit_listing_summary.csv.
Variants: thresholds of "Loco mosquito" 5.0 (R^2 < 0.99, 1.5 IQR) and of "Bad Blood" 1.2 (R^2 < 0.96, 2.5 IQR);
order of the two last filters (AI then SA, or SA then AI); spectra over which the 1900 cm-1 quartiles are taken.
"""
import sys, os, json, collections
import numpy as np, pandas as pd

D, CD, OUTD = sys.argv[1], sys.argv[2], sys.argv[3]
m = pd.read_csv(os.path.join(D, "meta_all.csv"), dtype={"date1": str, "date2": str})
Z = np.load(os.path.join(D, "spectra_raw.npz"))


def idx(a, b, c, w):
    return int(round(((c - 1) / (b - a)) * (w - a) + 1)) - 1


def r2_poly(y, deg=5):
    x = np.arange(len(y), dtype=float)
    yh = np.polyval(np.polyfit(x, y, deg), x)
    return ((yh - y.mean()) ** 2).sum() / ((y - y.mean()) ** 2).sum()


li = np.zeros(len(m)); r2 = np.zeros(len(m)); a19 = np.zeros(len(m))
for g, sub in m.groupby("grid"):
    a, b, c = float(g.split("_")[0]), float(g.split("_")[1]), int(g.split("_")[2])
    A = Z["g_" + g]
    for ridx, row in zip(sub.index, sub.row_in_grid):
        y = A[row].astype(float)
        li[ridx] = y[idx(a, b, c, 600):(c if 400 < b < 600 else idx(a, b, c, 400))].mean()
        r2[ridx] = r2_poly(y[idx(a, b, c, 3900):idx(a, b, c, 3500)])
        a19[ridx] = y[idx(a, b, c, 1900)]
m["li"], m["r2"], m["a19"] = li, r2, a19
d1 = pd.to_datetime(m.date1, format="%y%m%d"); d2 = pd.to_datetime(m.date2, format="%y%m%d")
coll = pd.concat([d1, d2], axis=1).min(axis=1)
m["emerge"] = (coll - pd.to_timedelta(m.age, unit="D")).dt.strftime("%y%m%d")
S = m[m.country == "S"]; T = m[m.country == "T"]; T1 = T[(T.status == "SF") & (T.emerge == "171128")]


def qc(pool, r2thr, l, order):
    lo_int = pool.li < 0.11
    if order == "LI-AI-SA":
        ai = (~lo_int) & (pool.r2 < r2thr)
        q3, q1 = np.percentile(pool[~lo_int & ~ai].a19, [75, 25]); ir = q3 - q1
        sa = (~lo_int) & (~ai) & ((pool.a19 > q3 + l * ir) | (pool.a19 < q1 - l * ir))
    else:
        q3, q1 = np.percentile(pool[~lo_int].a19, [75, 25]); ir = q3 - q1
        sa = (~lo_int) & ((pool.a19 > q3 + l * ir) | (pool.a19 < q1 - l * ir))
        ai = (~lo_int) & (~sa) & (pool.r2 < r2thr)
    return ~(lo_int | ai | sa)


rows = []
for name, (thr, l) in (("Loco mosquito 5.0 (0.99, 1.5 IQR)", (0.99, 1.5)), ("Bad Blood 1.2 (0.96, 2.5 IQR)", (0.96, 2.5))):
    for order in ("LI-AI-SA", "LI-SA-AI"):
        for pname, pool in (("each insectary on its own", None), ("Glasgow + first sugar-fed Ifakara cohort", pd.concat([S, T1])),
                            ("Glasgow + all Ifakara An. arabiensis", pd.concat([S, T]))):
            if pool is None:
                kS = qc(S, thr, l, order); kT = qc(T1, thr, l, order)
                nS, nT = int(kS.sum()), int(kT.sum())
                young = int((S[kS].age <= 9).sum()); old = int((S[kS].age >= 10).sum())
            else:
                k = qc(pool, thr, l, order)
                nS = int(k[k.index.isin(S.index)].sum()); nT = int(k[k.index.isin(T1.index)].sum())
                ks = pool[k & pool.index.isin(S.index)]
                young = int((ks.age <= 9).sum()); old = int((ks.age >= 10).sum())
            rows.append(dict(thresholds=name, filter_order=order, quartiles_over=pname, glasgow_kept=nS, glasgow_young=young,
                             glasgow_old=old, ifakara_cohort_kept=nT, paper_glasgow=1635, paper_ifakara=1720))
pd.DataFrame(rows).to_csv(os.path.join(OUTD, "qc_variant_counts.csv"), index=False)
print(pd.DataFrame(rows).to_string())

cd = json.load(open(CD))
fold = collections.defaultdict(lambda: [0, 0])
for e in cd["entries"]:
    if e["name"].endswith(".mzz") and not e["name"].startswith("__MACOSX"):
        key = (os.path.dirname(e["name"]), os.path.basename(e["name"])[:2])
        fold[key][0] += 1; fold[key][1] += e["csize"]
ls = pd.DataFrame([dict(folder=k[0], species_code=k[1], files=v[0], compressed_bytes=v[1]) for k, v in sorted(fold.items())])
ls.to_csv(os.path.join(OUTD, "deposit_listing_summary.csv"), index=False)
print(ls.to_string())
print("archive bytes", cd["archive_bytes"], "entries", len(cd["entries"]), "mzz files", int(ls.files.sum()))
