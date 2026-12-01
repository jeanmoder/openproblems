#!/usr/bin/env python3
"""Self-checks of the degradation function and of the null model, printed (not asserted):
 (a) degrading every catalogue function with no change of duration must give the function back;
 (b) the effect of standardising the trailing zeros to 42 samples (300 random events);
 (c) catalogue against the identical-Brune-pulse null: median, mean, spread by magnitude bin and by duration class.

Usage: python -I selfcheck.py stf_all.npz baseline.csv OUT/nulls.csv.gz OUT/events.csv.gz
"""
import os
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import restests as rt   # noqa: E402


def main(npz, base, nulls, events):
    z = np.load(npz)
    off, dts, opt = z['off'], z['dt'], z['opt']
    b = pd.read_csv(base)
    b = b[b.kind == 'opt'].reset_index(drop=True)
    n = len(b)
    dd = np.zeros(n); db = np.zeros(n); same = np.zeros(n, bool)
    for i in range(n):
        y = opt[off[i]:off[i + 1]]; dt = dts[i]
        ntrail = len(y) - 1 - b.last_nz[i]
        y2 = rt.degrade(y, dt, b['T'][i], b['T'][i], 0.9, b.onset_step[i] * 0.999, b.end_step[i] * 0.999, n_trail=ntrail, dt_out=dt)
        same[i] = (len(y2) == len(y)) and np.array_equal(y2, y)
        T, fc2, fcn, dec, bre = rt.measure(y2, dt)
        dd[i] = dec - b.decay[i]; db[i] = np.log10(bre / b.BRE[i])
    ns = ~same
    print('(a) identical series for %d of %d events; among them max |d decay| %.1e, max |d log10 BRE| %.1e' % (
        same.sum(), n, np.abs(dd[same]).max(), np.abs(db[same]).max()))
    print('    the other %d: %d have a number of leading zeros other than 17; |d decay| median %.3f, max %.3f; max |d log10 BRE| %.1e' % (
        ns.sum(), (b.first_nz[ns] != 17).sum(), np.median(np.abs(dd[ns])), np.abs(dd[ns]).max(), np.abs(db[ns]).max()))
    rng = np.random.default_rng(3)
    d42 = []; b42 = []
    for i in rng.choice(n, 300, replace=False):
        y = opt[off[i]:off[i + 1]]; dt = dts[i]
        y2 = rt.degrade(y, dt, b['T'][i], b['T'][i], 0.9, b.onset_step[i] * 0.999, b.end_step[i] * 0.999, n_trail=42, dt_out=dt)
        T, fc2, fcn, dec, bre = rt.measure(y2, dt)
        d42.append(dec - b.decay[i]); b42.append(np.log10(bre / b.BRE[i]))
    print('(b) 42 trailing zeros instead of the file\'s own: d decay 5%%, 50%%, 95%%: %s; d log10 BRE: %s' % (
        np.percentile(d42, [5, 50, 95]).round(3), np.percentile(b42, [5, 50, 95]).round(4)))
    nu = pd.read_csv(nulls); ev = pd.read_csv(events)
    mw = ev.Mw.values; dn = nu['decay_brune_fg0.9_s1'].values; dec = ev.decay.values; T = ev['T'].values
    print('(c) SCARDEC Mw bin: n | catalogue median, mean, s.d., 90th pct | identical Brune pulses median, mean, s.d., 90th pct')
    for c in np.arange(5.25, 7.76, 0.25) + 0.633:
        s = (mw >= c - 0.125) & (mw < c + 0.125)
        print('    %.2f %4d | %.3f %.3f %.3f %.3f | %.3f %.3f %.3f %.3f' % (c, s.sum(), np.median(dec[s]), dec[s].mean(), dec[s].std(), np.percentile(dec[s], 90),
                                                                    np.median(dn[s]), dn[s].mean(), dn[s].std(), np.percentile(dn[s], 90)))
    for lo, hi in ((0, 2), (2, 3), (3, 4.5), (4.5, 7), (7, 12), (12, 25), (25, 500)):
        s = (T >= lo) & (T < hi)
        print('    T %4.1f-%5.1f s n=%4d catalogue median %.3f | identical Brune pulses median %.3f' % (lo, hi, s.sum(), np.median(dec[s]), np.median(dn[s])))


if __name__ == '__main__':
    main(*sys.argv[1:])
