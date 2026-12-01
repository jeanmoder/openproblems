#!/usr/bin/env python3
"""Step 2(i), part 2: is there a band limit at a fixed absolute frequency in the catalogue?

For classes of duration T, stack the amplitude spectra of the optimal STFs (median of log10 A/M0 on a
common absolute frequency grid) and report (a) the frequency at which the stacked spectrum falls off
most steeply between 0.3 and 3 Hz, and (b) for classes long enough to have a power-law band below
0.5 Hz, the frequency at which the stack drops 3 dB below the power law fitted on 0.12-0.5 Hz.

Usage: python -I bandlimit.py stf_all.npz baseline.csv out.json [figure.png]
"""
import os
import sys
import json
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stfmetrics as sm   # noqa: E402


def main(npz, base, out, fig=None):
    z = np.load(npz)
    off, dts, opt = z['off'], z['dt'], z['opt']
    b = pd.read_csv(base)
    b = b[b.kind == 'opt'].reset_index(drop=True)
    T = b['T'].values
    fg = 10 ** np.arange(-2.0, np.log10(7.0), 0.02)
    S = np.full((len(T), len(fg)), np.nan)
    for i in range(len(T)):
        y = opt[off[i]:off[i + 1]]
        f, A = sm.amp_spectrum(y, dts[i], pad=8)
        S[i] = np.log10(np.maximum(np.interp(fg, f[1:], A[1:], left=np.nan, right=np.nan) / (y.sum() * dts[i]), 1e-12))
    classes = [(1.0, 2.5), (2.5, 4.0), (4.0, 6.0), (6.0, 9.0), (9.0, 14.0), (14.0, 22.0), (22.0, 40.0), (40.0, 400.0)]
    res = []
    stacks = {}
    lf = np.log10(fg)
    for lo, hi in classes:
        sel = (T >= lo) & (T < hi)
        med = np.nanmedian(S[sel], axis=0)
        stacks['%g-%g' % (lo, hi)] = med
        sl = np.gradient(med, lf)
        k = 15                                    # smooth the local slope over 0.3 decade
        sls = np.convolve(sl, np.ones(k) / k, mode='same')
        band = (fg >= 0.3) & (fg <= 3.0)
        j = np.argmin(np.where(band, sls, np.inf))
        r = dict(T_lo=lo, T_hi=hi, n=int(sel.sum()), median_fcT_Hz=round(float(np.median(sm.C_BRUNE / T[sel])), 4),
                 f_steepest_Hz=round(float(fg[j]), 2), steepest_slope=round(float(sls[j]), 2))
        if hi <= 400 and lo >= 9.0:
            pb = (fg >= 0.12) & (fg <= 0.5)
            p = np.polyfit(lf[pb], med[pb], 1)
            dev = med - np.polyval(p, lf)
            jj = np.nonzero((dev < -0.15) & (fg > 0.5))[0]
            r['powerlaw_slope_0.12_0.5Hz'] = round(float(p[0]), 2)
            r['f_minus3dB_Hz'] = round(float(fg[jj[0]]), 2) if len(jj) else None
        res.append(r)
    # time-domain counterpart: the steepest interior slope of each function, as a time scale
    # t_fast = peak / max |dy/dt| (the two cut samples at each end excluded), by magnitude
    mw = b.Mw.values
    tfast = np.zeros(len(T))
    for i in range(len(T)):
        y = opt[off[i]:off[i + 1]]
        d = np.abs(np.gradient(y, dts[i]))
        F, L = int(b.first_nz.values[i]), int(b.last_nz.values[i])
        d[[F - 1, F, L, L + 1]] = 0.0
        tfast[i] = y.max() / d.max()
    tf = []
    for lo in np.arange(5.5, 8.6, 0.5):
        sel = (mw >= lo) & (mw < lo + 0.5)
        if sel.sum() >= 5:
            tf.append(dict(Mw_lo=float(lo), n=int(sel.sum()), median_T_s=round(float(np.median(T[sel])), 1),
                           t_fast_p5_s=round(float(np.percentile(tfast[sel], 5)), 2), t_fast_median_s=round(float(np.median(tfast[sel])), 2),
                           t_fast_over_T_median=round(float(np.median(tfast[sel] / T[sel])), 3)))
    for r in tf:
        print(r)
    json.dump(dict(classes=res, fastest_rise_by_magnitude=tf, t_fast_min_all_s=round(float(tfast.min()), 3),
                   t_fast_p1_all_s=round(float(np.percentile(tfast, 1)), 3)), open(out, 'w'), indent=1)
    for r in res:
        print(r)
    if fig:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fg_, ax = plt.subplots(1, 2, figsize=(10, 4))
        cols = plt.cm.viridis(np.linspace(0, 0.95, len(classes)))
        for (name, med), c in zip(stacks.items(), cols):
            ax[0].plot(fg, med, color=c, lw=1.2, label='T %s s' % name)
            sl = np.convolve(np.gradient(med, lf), np.ones(15) / 15, mode='same')
            ax[1].plot(fg[8:-8], sl[8:-8], color=c, lw=1.2)
        ax[0].set_xscale('log'); ax[1].set_xscale('log')
        ax[0].set_xlabel('frequency (Hz)'); ax[1].set_xlabel('frequency (Hz)')
        ax[0].set_ylabel('median log10 amplitude / moment'); ax[1].set_ylabel('local log-log slope of the stack')
        ax[0].legend(fontsize=7, frameon=False); ax[1].set_ylim(-4, 0.5)
        for a in ax:
            a.axvspan(0.7, 1.0, color='0.85', zorder=0); a.grid(alpha=0.3)
        ax[0].set_title('SCARDEC optimal STF spectra stacked by duration', fontsize=9)
        ax[1].set_title('steepest fall-off at 0.8-1.15 Hz in seven of eight classes (grey: 0.7-1 Hz)', fontsize=9)
        fg_.tight_layout(); fg_.savefig(fig, dpi=90)


if __name__ == '__main__':
    main(*sys.argv[1:])
