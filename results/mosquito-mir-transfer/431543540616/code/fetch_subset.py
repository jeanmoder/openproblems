"""Fetch only the An. arabiensis laboratory spectra (Scotland and Tanzania folders) from the
deposit ZIP with HTTP multi-range requests. The 211 MB archive is never downloaded whole.

Usage: python -I fetch_subset.py CENTRAL_DIRECTORY_JSON RAW_DIR
Writes RAW_DIR/blob.bin (concatenated byte runs) and RAW_DIR/runs.json (their archive offsets).
"""
import sys, os, json, re, time, urllib.request

URL = "https://researchdata.gla.ac.uk/1235/1/Rapid_age-grading_and_species_identification_of_natural_mosquitoes.zip"
UA = {"User-Agent": "research-script/1.0"}
PREFIXES = ("1. Laboratory Variation/1.2. Scotland/AA-S-", "1. Laboratory Variation/1.3. Tanzania/AA-T-")
BATCH = 100


def select(cd):
    ents = sorted(cd["entries"], key=lambda e: e["lho"])
    ends = [e["lho"] for e in ents[1:]] + [cd["cd_offset"]]
    sel = []
    for e, end in zip(ents, ends):
        if e["name"].startswith(PREFIXES) and e["name"].endswith(".mzz"):
            sel.append((e["lho"], end, e["name"]))
    return sel


def coalesce(sel):
    runs = []
    for a, b, _ in sel:
        if runs and a == runs[-1][1]:
            runs[-1][1] = b
        else:
            runs.append([a, b])
    return runs


def fetch_batch(batch):
    hdr = "bytes=" + ",".join(f"{a}-{b - 1}" for a, b in batch)
    req = urllib.request.Request(URL, headers={**UA, "Range": hdr})
    with urllib.request.urlopen(req, timeout=300) as r:
        assert r.status == 206, r.status
        ctype = r.headers["Content-Type"]
        body = r.read()
    if len(batch) == 1 and not ctype.startswith("multipart/"):
        return {batch[0][0]: body}
    m = re.search(r"boundary=([^\s;]+)", ctype)
    assert m, ctype
    delim = b"\r\n--" + m.group(1).encode()
    out = {}
    pos = 0
    while True:
        i = body.find(delim, pos)
        assert i >= 0
        j = i + len(delim)
        if body[j:j + 2] == b"--":
            break
        h_end = body.find(b"\r\n\r\n", j)
        head = body[j:h_end].decode("latin-1")
        m2 = re.search(r"[Cc]ontent-[Rr]ange:\s*bytes\s+(\d+)-(\d+)/(\d+)", head)
        a, b = int(m2.group(1)), int(m2.group(2))
        data = body[h_end + 4:h_end + 4 + (b - a + 1)]
        assert len(data) == b - a + 1
        out[a] = data
        pos = h_end + 4 + (b - a + 1)
    return out


def main(cd_path, raw_dir):
    cd = json.load(open(cd_path))
    sel = select(cd)
    runs = coalesce(sel)
    total = sum(b - a for a, b in runs)
    print("members", len(sel), "runs", len(runs), "bytes", total, flush=True)
    assert total < 60_000_000
    os.makedirs(raw_dir, exist_ok=True)
    blob_path = os.path.join(raw_dir, "blob.bin")
    index = []
    got = 0
    t0 = time.time()
    with open(blob_path, "wb") as f:
        for k in range(0, len(runs), BATCH):
            batch = runs[k:k + BATCH]
            for attempt in range(4):
                try:
                    parts = fetch_batch(batch)
                    break
                except Exception as ex:  # noqa
                    print("retry", k, attempt, repr(ex), flush=True)
                    time.sleep(5 * (attempt + 1))
            else:
                raise SystemExit("failed batch %d" % k)
            for a, b in batch:
                data = parts[a]
                assert len(data) == b - a
                index.append([a, b, f.tell()])
                f.write(data)
                got += len(data)
            if (k // BATCH) % 10 == 0:
                print(f"batch {k // BATCH + 1}/{(len(runs) + BATCH - 1) // BATCH} bytes {got} t={time.time() - t0:.0f}s", flush=True)
            time.sleep(0.4)
    json.dump({"url": URL, "runs": index, "members": [[a, b, n] for a, b, n in sel]}, open(os.path.join(raw_dir, "runs.json"), "w"))
    print("done bytes", got, "requests", (len(runs) + BATCH - 1) // BATCH, "seconds", round(time.time() - t0))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
