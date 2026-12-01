"""List the members of the remote deposit ZIP by reading only its central directory
(HTTP Range requests). Nothing but the directory is downloaded.
Usage: python -I list_zip.py OUT_JSON
"""
import sys, struct, json, urllib.request

URL = "https://researchdata.gla.ac.uk/1235/1/Rapid_age-grading_and_species_identification_of_natural_mosquitoes.zip"
UA = {"User-Agent": "research-script/1.0"}


def fetch(start, end):
    req = urllib.request.Request(URL, headers={**UA, "Range": f"bytes={start}-{end}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        assert r.status == 206, r.status
        return r.read()


def head_size():
    req = urllib.request.Request(URL, headers=UA, method="HEAD")
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(r.headers["Content-Length"])


def main(out):
    size = head_size()
    tail_len = 70000
    tail = fetch(size - tail_len, size - 1)
    i = tail.rfind(b"PK\x05\x06")
    assert i >= 0, "no EOCD"
    (sig, disk, cd_disk, n_disk, n_total, cd_size, cd_off, clen) = struct.unpack("<IHHHHIIH", tail[i:i + 22])
    zip64 = False
    if n_total == 0xFFFF or cd_off == 0xFFFFFFFF or cd_size == 0xFFFFFFFF:
        j = tail.rfind(b"PK\x06\x06")
        assert j >= 0, "zip64 EOCD not in tail"
        (sig, rec_size, vmade, vneed, d1, d2, n_disk, n_total, cd_size, cd_off) = struct.unpack("<IQHHIIQQQQ", tail[j:j + 56])
        zip64 = True
    print("archive bytes", size, "entries", n_total, "central dir bytes", cd_size, "offset", cd_off, "zip64", zip64)
    cd = fetch(cd_off, cd_off + cd_size - 1)
    entries = []
    p = 0
    while p < len(cd):
        assert cd[p:p + 4] == b"PK\x01\x02", (p, cd[p:p + 4])
        (sig, vmade, vneed, flag, method, mtime, mdate, crc, csize, usize, nlen, elen, clen2, dstart, iattr, eattr,
         lho) = struct.unpack("<IHHHHHHIIIHHHHHII", cd[p:p + 46])
        name = cd[p + 46:p + 46 + nlen]
        extra = cd[p + 46 + nlen:p + 46 + nlen + elen]
        # zip64 extra
        q = 0
        while q + 4 <= len(extra):
            hid, hsz = struct.unpack("<HH", extra[q:q + 4])
            if hid == 1:
                vals = extra[q + 4:q + 4 + hsz]
                o = 0
                if usize == 0xFFFFFFFF:
                    usize = struct.unpack("<Q", vals[o:o + 8])[0]; o += 8
                if csize == 0xFFFFFFFF:
                    csize = struct.unpack("<Q", vals[o:o + 8])[0]; o += 8
                if lho == 0xFFFFFFFF:
                    lho = struct.unpack("<Q", vals[o:o + 8])[0]; o += 8
            q += 4 + hsz
        try:
            nm = name.decode("utf-8")
        except UnicodeDecodeError:
            nm = name.decode("cp437")
        entries.append({"name": nm, "method": method, "csize": csize, "usize": usize, "lho": lho, "crc": crc,
                        "nlen": nlen, "elen": elen})
        p += 46 + nlen + elen + clen2
    assert len(entries) == n_total, (len(entries), n_total)
    json.dump({"archive_bytes": size, "cd_offset": cd_off, "cd_size": cd_size, "entries": entries}, open(out, "w"))
    print("wrote", out, len(entries))


if __name__ == "__main__":
    main(sys.argv[1])
