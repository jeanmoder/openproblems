#!/usr/bin/env python3
"""How faithful is the emulated processing?  Regenerate the null functions of two magnitude classes
and compare their stacked spectra with the stacked spectra of the real catalogue functions of the same
events, at fixed absolute frequencies (the band above about 0.7 Hz is controlled by the processing,
so the two should agree there if the emulation is adequate).

Usage: python -I check_emulation.py stf_all.npz baseline.csv tests/nulls.csv out.json [figure.png]
"""
import os
import sys
import json
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stfmetrics as sm   # noqa: E402
import restests as rt     # noqa: E402
import run_tests as R     # noqa: E402

FQ = [0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 5.0, 7.0]


def make_n1(i, seed, lam, f_g):
    G = R.G
    rng = np.random.default_rng([seed, i])
    dx, g, T10, nsub = rt.synth_shape(rng, lam)
    dt = G['dts'][i]
    return rt.degrade(g, dx, T10, G['T'][i], f_g, G['a_on'][i], G['a_end'][i], n_trail=G['ntrail'][i], dt_out=dt,
                      already_smoothed=False, phase=rng.uniform()), dt


def make_n2(i, seed, f_g, lib_mw):
    G = R.G
    rng = np.random.default_rng([seed, i])
    lib, libT = G['lib%g' % lib_mw], G['libT%g' % lib_mw]
    lo = min(np.searchsorted(libT, G['T'][i]), len(lib) - 1)
    j = int(lib[rng.integers(lo, len(lib))])
    y, dtj = R.stf(j)
    dt = G['dts'][i]
    return rt.degrade(y, dtj, G['T'][j], G['T'][i], f_g, G['a_on'][i], G['a_end'][i], n_trail=G['ntrail'][i], dt_out=dt,
                      already_smoothed=True, phase=rng.uniform()), dt


def logspec(y, dt, fg):
    f, A = sm.amp_spectrum(y, dt, pad=8)
    return np.log10(np.maximum(np.interp(fg, f[1:], A[1:], left=np.nan, right=np.nan) / (y.sum() * dt), 1e-12))


def main(npz, base, nulls_csv, out, fig=None):
    R.init(npz, base)
    G = R.G
    nd = pd.read_csv(nulls_csv)
    mw = G['Mw']
    fg = 10 ** np.arange(-2.0, np.log10(7.0), 0.02)
    res = {}
    stacks = {}
    for cname, sel in (('Mw_lt_6.0', np.nonzero(mw < 6.0)[0]), ('Mw_6.5_to_7.0', np.nonzero((mw >= 6.5) & (mw < 7.0))[0])):
        real = np.array([logspec(*R.stf(i), fg) for i in sel])
        entry = dict(n=int(len(sel)), frequencies_Hz=FQ,
                     real=[round(float(np.nanmedian(real[:, np.argmin(np.abs(fg - f))])), 3) for f in FQ])
        stacks[cname] = dict(real=np.nanmedian(real, axis=0))
        for name, maker in (('brune_fg0.9', lambda i: make_n1(i, 1, 0.0, 0.9)), ('multi_fg0.9', lambda i: make_n1(i, 1, 1.0, 0.9)),
                            ('multi_fgnone', lambda i: make_n1(i, 1, 1.0, None)),
                            ('lib7.5_fg0.9', lambda i: make_n2(i, 1, 0.9, 7.5)), ('lib7.5_fg0.6', lambda i: make_n2(i, 1, 0.6, 7.5)),
                            ('lib7.5_fg1.3', lambda i: make_n2(i, 1, 1.3, 7.5))):
            specs = []
            chk = []
            stored = nd[(nd.null == name) & (nd.seed == 1)].set_index('i') if ((nd.null == name) & (nd.seed == 1)).any() else None
            for k, i in enumerate(sel):
                y, dt = maker(i)
                specs.append(logspec(y, dt, fg))
                if stored is not None and k < 40:          # the regenerated function must be the one that was measured
                    chk.append(abs(rt.measure(y, dt)[3] - stored.decay[i]))
            specs = np.array(specs)
            stacks[cname][name] = np.nanmedian(specs, axis=0)
            entry[name] = [round(float(np.nanmedian(specs[:, np.argmin(np.abs(fg - f))])), 3) for f in FQ]
            if chk:
                assert max(chk) < 2e-3, (name, max(chk))
                entry[name + '_regeneration_max_decay_diff'] = float(max(chk))
        res[cname] = entry
        print(cname, json.dumps(entry, indent=0)[:1500])
    json.dump(res, open(out, 'w'), indent=1)
    if fig:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        f_, ax = plt.subplots(1, 2, figsize=(10, 4))
        for a, (cname, st) in zip(ax, stacks.items()):
            for name, c, ls in (('real', 'k', '-'), ('brune_fg0.9', 'C1', '-'), ('multi_fg0.9', 'C2', '-'), ('multi_fgnone', 'C2', ':'),
                                ('lib7.5_fg0.9', 'C0', '-'), ('lib7.5_fg0.6', 'C0', ':'), ('lib7.5_fg1.3', 'C0', '--')):
                a.plot(fg, st[name], color=c, ls=ls, lw=2 if name == 'real' else 1.1, label=name)
            a.set_xscale('log'); a.set_xlim(0.03, 7.2); a.set_ylim(-4.2, 0.2); a.grid(alpha=0.3)
            a.set_xlabel('frequency (Hz)'); a.set_ylabel('median log10 amplitude / moment'); a.set_title(cname, fontsize=9)
        ax[0].legend(fontsize=7, frameon=False)
        f_.tight_layout(); f_.savefig(fig, dpi=85)


if __name__ == '__main__':
    main(*sys.argv[1:])
