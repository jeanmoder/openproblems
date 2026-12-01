"""Small cached table for verify.py: the 8 whitened PCA scores (standardisation and PCA fitted on the
paper-like Ifakara source set only) of the source spectra and of all Glasgow spectra that pass quality
control, plus the labels and batch fields needed to rebuild the splits.

Usage: python make_scores_cache.py DATA_DIR OUT_DATA_DIR
"""
import mirlib as L  # first: pins BLAS/OpenMP to one thread
import sys, os, hashlib
import numpy as np, pandas as pd


def main(data_dir, out_dir):
    X, wn, m = L.load(data_dir)
    src = np.where((m.site == "Ifakara") & m.paper_set)[0]
    red = L.Reducer(8).fit(X[src])
    keep = np.where(((m.site == "Ifakara") & m.paper_set) | (m.site == "Glasgow"))[0]
    Z = red.transform(X[keep]).astype(np.float32)
    cols = ["file", "site", "age", "y_old", "status", "status_dedup", "coll", "meas", "batch_comp", "grid", "sha1",
            "dup_first", "paper_set"]
    meta = m.iloc[keep][cols].reset_index(drop=True)
    os.makedirs(out_dir, exist_ok=True)
    np.savez_compressed(os.path.join(out_dir, "pca8_scores.npz"), Z=Z,
                        explained_variance_ratio=red.pca.explained_variance_ratio_)
    meta.to_csv(os.path.join(out_dir, "pca8_scores_meta.csv.gz"), index=False)
    print("scores", Z.shape, "sha1", hashlib.sha1(Z.tobytes()).hexdigest()[:16],
          "cumulative variance of 8 PCs", round(float(red.pca.explained_variance_ratio_.sum()), 4))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
