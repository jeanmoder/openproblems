#!/usr/bin/env python3
"""Direct test on the catalogue functions: remove the truncation steps and nothing else.

Every optimal STF starts with a step of about 3% and stops with a step of about 8% of its peak.
Here each end is continued smoothly to zero with a cos^2 ramp whose length is a fixed fraction of the
event's own duration (default 0.10 T at the end, 0.05 T at the start), so the change is the same in
relative terms for every event.  Decay and BRE are then measured with the unchanged code.

Usage: python -I taper_test.py stf_all.npz baseline.csv out.csv
"""
import os
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import restests as rt   # noqa: E402


def tapered(y, dt, T, F, L, frac_end, frac_on):
    n_end = max(2, int(round(frac_end * T / dt)))
    n_on = max(2, int(round(frac_on * T / dt)))
    k = np.arange(1, n_end + 1)
    tail = y[L] * np.cos(0.5 * np.pi * k / (n_end + 1)) ** 2
    k = np.arange(n_on, 0, -1)
    head = y[F] * np.cos(0.5 * np.pi * k / (n_on + 1)) ** 2
    core = np.concatenate([head, y[F:L + 1], tail])
    return np.concatenate([np.zeros(rt.N_LEAD), core, np.zeros(len(y) - 1 - L)])


def main(npz, base, out):
    z = np.load(npz)
    off, dts, opt = z['off'], z['dt'], z['opt']
    b = pd.read_csv(base)
    b = b[b.kind == 'opt'].reset_index(drop=True)
    rows = []
    for i in range(len(b)):
        y = opt[off[i]:off[i + 1]]
        r = [i]
        for fe, fo in ((0.10, 0.05), (0.05, 0.025), (0.20, 0.10)):
            y2 = tapered(y, dts[i], b['T'].values[i], int(b.first_nz.values[i]), int(b.last_nz.values[i]), fe, fo)
            T, fc2, fcn, dec, bre = rt.measure(y2, dts[i])
            r += [dec, bre]
        rows.append(r)
    pd.DataFrame(rows, columns=['i', 'decay_taper10', 'BRE_taper10', 'decay_taper5', 'BRE_taper5', 'decay_taper20', 'BRE_taper20']).to_csv(
        out, index=False, float_format='%.5g')
    d = pd.DataFrame(rows, columns=['i', 'd10', 'b10', 'd5', 'b5', 'd20', 'b20'])
    mw = b.Mw.values
    print('decay slope: catalogue %.4f | taper 5%% %.4f | 10%% %.4f | 20%% %.4f' % (
        rt.ols_slope(mw, b.decay.values), rt.ols_slope(mw, d.d5.values), rt.ols_slope(mw, d.d10.values), rt.ols_slope(mw, d.d20.values)))
    print('log10 BRE slope: catalogue %.4f | taper 5%% %.4f | 10%% %.4f | 20%% %.4f' % (
        rt.ols_slope(mw, np.log10(b.BRE.values)), rt.ols_slope(mw, np.log10(d.b5.values)), rt.ols_slope(mw, np.log10(d.b10.values)), rt.ols_slope(mw, np.log10(d.b20.values))))
    for lo in np.arange(5.5, 8.5, 0.25):
        s = (mw >= lo) & (mw < lo + 0.25)
        print('  Mw %.2f n=%4d decay cat %.2f taper10 %.2f | BRE cat %.2f taper10 %.2f' % (lo, s.sum(), np.median(b.decay.values[s]), np.median(d.d10.values[s]),
                                                                                    np.median(b.BRE.values[s]), np.median(d.b10.values[s])))


if __name__ == '__main__':
    main(*sys.argv[1:])
