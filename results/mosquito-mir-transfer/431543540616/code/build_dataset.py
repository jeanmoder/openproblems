"""Turn the fetched byte ranges into arrays.
Usage: python -I build_dataset.py CENTRAL_DIRECTORY_JSON RAW_DIR OUT_DIR
Each ZIP member is inflated in memory, its CRC-32 is checked against the central directory,
and the inner one-column text file of the .mzz is parsed (first three numbers: start wavenumber,
end wavenumber, number of points; the rest: absorbances).
"""
import sys, os, json, struct, zlib, bisect, io, zipfile, re, collections, hashlib
import numpy as np

PAT = re.compile(r"^([A-Z]{2})-([A-Z])-(\d{2})D-([A-Z0-9]{2})-([A-Z]{2})-(\d{6})-(\d{6})-(\d+)\.mzz$")


def main(cd_path, raw_dir, out_dir):
    cd = json.load(open(cd_path))
    by_name = {e["name"]: e for e in cd["entries"]}
    R = json.load(open(os.path.join(raw_dir, "runs.json")))
    runs = R["runs"]
    starts = [r[0] for r in runs]
    blob = open(os.path.join(raw_dir, "blob.bin"), "rb").read()

    def read(a, b):
        i = bisect.bisect_right(starts, a) - 1
        ra, rb, pos = runs[i]
        assert ra <= a and b <= rb
        return blob[pos + (a - ra):pos + (b - ra)]

    rows = []
    spectra = collections.defaultdict(list)
    problems = []
    for a, b, name in R["members"]:
        e = by_name[name]
        raw = read(a, b)
        sig, vneed, flag, method, mt, md, crc, cs, us, nlen, elen = struct.unpack("<IHHHHHIIIHH", raw[:30])
        assert sig == 0x04034B50
        data = raw[30 + nlen + elen:30 + nlen + elen + e["csize"]]
        inner = zlib.decompress(data, -15) if e["method"] == 8 else data
        assert zlib.crc32(inner) == e["crc"], name
        base = os.path.basename(name)
        m = PAT.match(base)
        if not m:
            problems.append(("name", name))
            continue
        try:
            z = zipfile.ZipFile(io.BytesIO(inner))
            names = z.namelist()
            txt = z.read(names[0])
            vals = np.array(txt.split(), dtype=np.float64)
        except Exception as ex:  # noqa
            problems.append(("parse", name, repr(ex)))
            continue
        w0, w1, n = vals[0], vals[1], int(vals[2])
        y = vals[3:]
        if len(y) != n:
            problems.append(("length", name, n, len(y)))
        grid = (float(w0), float(w1), int(len(y)))
        sp, country, age, status, exp, d1, d2, num = m.groups()
        rows.append(dict(file=base, folder=os.path.dirname(name), species=sp, country=country, age=int(age),
                         status=status, exp=exp, date1=d1, date2=d2, num=int(num), inner=names[0],
                         n_inner=len(names), w_start=w0, w_end=w1, n_declared=n, n_points=len(y),
                         sha1=hashlib.sha1(y.astype(np.float32).tobytes()).hexdigest()[:16],
                         grid="%g_%g_%d" % grid, row_in_grid=len(spectra[grid])))
        spectra[grid].append(y.astype(np.float32))
    os.makedirs(out_dir, exist_ok=True)
    import csv
    with open(os.path.join(out_dir, "meta_all.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    arrs = {}
    for grid, lst in spectra.items():
        key = "g_%g_%g_%d" % grid
        arrs[key] = np.vstack(lst)
        print(key, arrs[key].shape, "min", float(arrs[key].min()), "max", float(arrs[key].max()))
    np.savez_compressed(os.path.join(out_dir, "spectra_raw.npz"), **arrs)
    print("rows", len(rows), "problems", len(problems))
    for p in problems[:30]:
        print(p)


if __name__ == "__main__":
    main(*sys.argv[1:4])
