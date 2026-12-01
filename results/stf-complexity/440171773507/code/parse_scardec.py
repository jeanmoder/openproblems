#!/usr/bin/env python3
"""Stream the public SCARDEC archive (tar.bz2) and store every source time function in one npz.

Nothing is extracted to disk.  Usage:
    python -I parse_scardec.py /path/to/sourcefunction_archive_all.tar.bz2 /path/to/stf_all.npz

Archive: https://scardec.projects.sismo.ipgp.fr/sourcefunction_archive_all.tar.bz2
File format (from the SCARDEC web page):
  line 1: YYYY MM DD HH MM SS.0 latitude longitude          (NEIC origin time and epicentre)
  line 2: depth(km) M0(N.m) Mw strike1 dip1 rake1 strike2 dip2 rake2   (SCARDEC)
  other lines: time(s) moment-rate(N.m/s)
"""
import sys
import tarfile
import numpy as np


def parse(text):
    lines = [l for l in text.split('\n') if l.strip()]
    h1 = lines[0].split()
    h2 = lines[1].split()
    arr = np.array([[float(x) for x in l.split()] for l in lines[2:]], dtype=float)
    return h1, h2, arr[:, 0], arr[:, 1]


def main(path, out):
    ev = {}
    with tarfile.open(path, 'r:bz2') as tf:
        for m in tf:
            if not m.isfile():
                continue
            base = m.name.split('/')[-1]
            if base.startswith('fctoptsource_'):
                kind, key = 'opt', base[len('fctoptsource_'):]
            elif base.startswith('fctmoysource_'):
                kind, key = 'moy', base[len('fctmoysource_'):]
            else:
                continue
            text = tf.extractfile(m).read().decode('ascii', 'replace')
            h1, h2, t, y = parse(text)
            d = ev.setdefault(key, {})
            d[kind] = (t, y)
            d['h1_' + kind] = h1
            d['h2_' + kind] = h2
    keys = sorted(ev)
    n = len(keys)
    meta = np.zeros((n, 17))
    off = np.zeros(n + 1, dtype=np.int64)
    t0 = np.zeros(n)
    dt = np.zeros(n)
    opt_chunks, moy_chunks = [], []
    bad = []
    for i, k in enumerate(keys):
        d = ev[k]
        if 'opt' not in d or 'moy' not in d:
            bad.append((k, 'missing opt or moy'))
        to, yo = d['opt']
        tm, ym = d['moy']
        if len(to) != len(tm) or np.max(np.abs(to - tm)) > 1e-9:
            bad.append((k, 'opt and moy time axes differ'))
        if d['h1_opt'] != d['h1_moy'] or d['h2_opt'] != d['h2_moy']:
            bad.append((k, 'opt and moy headers differ'))
        steps = np.diff(to)
        if np.max(np.abs(steps - steps[0])) > 1e-6:
            bad.append((k, 'non-uniform sampling'))
        h1 = [float(x) for x in d['h1_opt']]
        h2 = [float(x) for x in d['h2_opt']]
        meta[i, :8] = h1[:8]
        meta[i, 8:17] = h2[:9]
        t0[i] = to[0]
        dt[i] = steps[0]
        off[i + 1] = off[i] + len(to)
        opt_chunks.append(yo)
        moy_chunks.append(ym if len(ym) == len(yo) else np.full(len(yo), np.nan))
    np.savez_compressed(out, keys=np.array(keys), meta=meta, off=off, t0=t0, dt=dt,
                        opt=np.concatenate(opt_chunks), moy=np.concatenate(moy_chunks),
                        meta_cols=np.array(['year', 'month', 'day', 'hour', 'minute', 'second', 'lat', 'lon',
                                            'depth_km', 'M0_Nm', 'Mw', 'strike1', 'dip1', 'rake1',
                                            'strike2', 'dip2', 'rake2']))
    print('events', n, 'samples', int(off[-1]), 'problems', len(bad))
    for b in bad[:20]:
        print('  PROBLEM', b)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
