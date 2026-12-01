#!/usr/bin/env python3
"""Step 2: resolution measurements, equalisation and null models.  At most 4 processes.

Usage: python -I run_tests.py stf_all.npz baseline.csv outdir
Writes outdir/events_tests.csv (real events, every treatment) and outdir/null_<name>.csv.
"""
import os
import sys
import time
import numpy as np
import pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stfmetrics as sm   # noqa: E402
import restests as rt     # noqa: E402

G = {}
F_G = 0.9                 # central estimate of the catalogue's Gaussian-equivalent low-pass (Hz)


def init(npz, base):
    z = np.load(npz)
    b = pd.read_csv(base)
    b = b[b.kind == 'opt'].reset_index(drop=True)
    assert (b.event.values == z['keys']).all()
    G.update(off=z['off'], dts=z['dt'], opt=z['opt'], b=b,
             T=b['T'].values, Mw=b.Mw.values, a_on=b.onset_step.values * 0.999, a_end=b.end_step.values * 0.999,
             ntrail=(b.nsamp.values - 1 - b.last_nz.values).astype(int), first=b.first_nz.values, last=b.last_nz.values)
    for m in (7.0, 7.5):
        lib = np.nonzero(G['Mw'] >= m)[0]
        G['lib%g' % m] = lib[np.argsort(G['T'][lib])]
        G['libT%g' % m] = G['T'][G['lib%g' % m]]


def stf(i):
    return G['opt'][G['off'][i]:G['off'][i + 1]], G['dts'][i]


def job_real(i):
    """Assumption-free variants on the real function: edge-free BRE, band-limited decay fits."""
    y, dt = stf(i)
    T, i0, i1 = sm.duration10(y, dt)
    area = y.sum() * dt
    d = np.gradient(y, dt)
    e = d * d
    F, L = G['first'][i], G['last'][i]
    t = (np.arange(len(y)) - i0) * dt
    eb = sm.energy(sm.brune_pulse(t, area, sm.C_BRUNE / T), dt, 'grad')
    mask = np.ones(len(y), bool)
    mask[[F - 1, F, L, L + 1]] = False
    bre_noedge = e[mask].sum() * dt / eb
    bre_on = e[[F - 1, F]].sum() * dt / eb
    bre_end = e[[L, L + 1]].sum() * dt / eb
    f, A = sm.amp_spectrum(y, dt, 5)
    out = [i, bre_noedge, bre_on, bre_end]
    fcT = sm.C_BRUNE / T
    for kap in (3.0, 5.0, 10.0, 20.0):
        fr, Ar = sm.log_resample(f, A, 0.025, 'lin', fmax=kap * fcT)
        if len(fr) < 8:
            out += [np.nan, np.nan]
            continue
        fcn, n, _ = sm.fit_spectrum(fr, Ar, area, True)
        out += [n, fcn]
    return out


def job_e1(args):
    """Equalisation: every event shown at the relative resolution of an event of duration T_ref."""
    i, T_ref, f_g = args
    if G['T'][i] < T_ref:
        return [i, np.nan, np.nan, np.nan, np.nan]
    y, dt = stf(i)
    y2 = rt.degrade(y, dt, G['T'][i], T_ref, f_g, G['a_on'][i], G['a_end'][i], n_trail=42, dt_out=dt)
    T, fc2, fcn, dec, bre = rt.measure(y2, dt)
    return [i, T, fcn, dec, bre]


def job_e0(args):
    """Sampling-only equalisation: resample to K samples per duration (anti-alias Gaussian at 0.35 x new
    sampling rate, i.e. f_g = 0.35/dt_new in the new time), no re-cut of the ends."""
    i, K = args
    if G['T'][i] / G['dts'][i] < K:
        return [i, np.nan, np.nan, np.nan]
    y, dt = stf(i)
    T_ref = K * dt
    y2 = rt.degrade(y, dt, G['T'][i], T_ref, 0.35 / dt, 0, 0, n_trail=42, dt_out=dt, already_smoothed=False, cut=False)
    T, fc2, fcn, dec, bre = rt.measure(y2, dt)
    return [i, T, dec, bre]


def job_n1(args):
    """Analytic null: sum of Brune pulses, shape distribution independent of magnitude."""
    i, seed, lam, f_g = args
    rng = np.random.default_rng([seed, i])
    dx, g, T10, nsub = rt.synth_shape(rng, lam)
    dt = G['dts'][i]
    y2 = rt.degrade(g, dx, T10, G['T'][i], f_g, G['a_on'][i], G['a_end'][i], n_trail=G['ntrail'][i], dt_out=dt,
                    already_smoothed=False, phase=rng.uniform())
    T, fc2, fcn, dec, bre = rt.measure(y2, dt)
    return [i, nsub, T, fcn, dec, bre]


def job_n2(args):
    """Empirical null: every event below lib_mw replaced by a randomly chosen function of an event at
    or above lib_mw (and at least as long), compressed to the small event's duration and processed like
    the catalogue. Events at or above lib_mw are kept as they are."""
    i, seed, f_g, lib_mw = args
    b = G['b']
    if G['Mw'][i] >= lib_mw:
        return [i, i, b['T'].values[i], b.fcn.values[i], b.decay.values[i], b.BRE.values[i]]
    rng = np.random.default_rng([seed, i])
    lib, libT = G['lib%g' % lib_mw], G['libT%g' % lib_mw]
    lo = min(np.searchsorted(libT, G['T'][i]), len(lib) - 1)
    j = int(lib[rng.integers(lo, len(lib))])
    y, dtj = stf(j)
    dt = G['dts'][i]
    y2 = rt.degrade(y, dtj, G['T'][j], G['T'][i], f_g, G['a_on'][i], G['a_end'][i], n_trail=G['ntrail'][i], dt_out=dt,
                    already_smoothed=True, phase=rng.uniform())
    T, fc2, fcn, dec, bre = rt.measure(y2, dt)
    return [i, j, T, fcn, dec, bre]


def job_val(args):
    """Known-truth test of the equalisation.
    trend=0: shapes independent of magnitude (1 + Poisson(1) Brune pulses);
    trend=1: the number of pulses grows with magnitude (a real trend in time-domain complexity);
    trend=2: one pulse whose spectral fall-off exponent p + 1 goes from 2.4 at Mw 5.5 to 1.6 at Mw 8.5
             (a real trend in spectral decay of about the observed size)."""
    i, seed, trend, T_ref = args
    rng = np.random.default_rng([seed, i, 77])
    if trend == 0:
        dx, g, T10, nsub = rt.synth_shape(rng, 1.0)
    elif trend == 1:
        dx, g, T10, nsub = rt.synth_shape(rng, max(0.0, 0.25 + 1.0 * (G['Mw'][i] - 5.5)))
    else:
        dx, g, T10, nsub = rt.synth_shape(rng, 0.0, p=1.4 - 0.8 * (G['Mw'][i] - 5.5) / 3.0)
    dt = G['dts'][i]
    a_on, a_end = G['a_on'][i], G['a_end'][i]
    ycat = rt.degrade(g, dx, T10, G['T'][i], F_G, a_on, a_end, n_trail=G['ntrail'][i], dt_out=dt, already_smoothed=False)
    Tc, _, _, dec_c, bre_c = rt.measure(ycat, dt)
    if Tc >= T_ref:
        yeq = rt.degrade(ycat, dt, Tc, T_ref, F_G, a_on, a_end, n_trail=42, dt_out=dt)
        _, _, _, dec_e, bre_e = rt.measure(yeq, dt)
    else:
        dec_e = bre_e = np.nan
    ytr = rt.degrade(g, dx, T10, T_ref, F_G, a_on, a_end, n_trail=42, dt_out=dt, already_smoothed=False)
    _, _, _, dec_t, bre_t = rt.measure(ytr, dt)
    return [i, nsub, Tc, dec_c, bre_c, dec_e, bre_e, dec_t, bre_t]


def main(npz, base, outdir):
    os.makedirs(outdir, exist_ok=True)
    init(npz, base)
    n = len(G['T'])
    idx = list(range(n))
    t0 = time.time()
    with Pool(4, initializer=init, initargs=(npz, base)) as pool:
        def run(fn, args, cols, name):
            r = pool.map(fn, args, chunksize=64)
            df = pd.DataFrame(r, columns=cols)
            print('%-28s %6d rows  %.0f s elapsed' % (name, len(df), time.time() - t0), flush=True)
            return df
        ev = G['b'][['event', 'year', 'Mw', 'depth_km', 'dt', 'nsamp', 'onset_step', 'end_step', 'T', 'fc2', 'fcn',
                     'decay', 'BRE', 'BRE_diff', 'decay_loginterp']].copy()
        r = run(job_real, idx, ['i', 'BRE_noedge', 'BRE_onset', 'BRE_end', 'decay_k3', 'fc_k3', 'decay_k5', 'fc_k5',
                                'decay_k10', 'fc_k10', 'decay_k20', 'fc_k20'], 'real variants')
        ev = pd.concat([ev, r.drop(columns='i')], axis=1)
        # (f_g None = decimation with no low-pass at all: aliased, kept in events_tests.csv but not used in the report)
        for T_ref, f_g in ((2.0, 0.9), (3.0, 0.9), (4.0, 0.9), (6.0, 0.9), (12.0, 0.9), (20.0, 0.9),
                           (2.0, 0.6), (2.0, 1.3), (3.0, 0.6), (3.0, 1.3), (2.0, None), (3.0, None)):
            tag = 'eq%g_fg%s' % (T_ref, 'none' if f_g is None else '%g' % f_g)
            r = run(job_e1, [(i, T_ref, f_g) for i in idx], ['i', 'T_' + tag, 'fc_' + tag, 'decay_' + tag, 'BRE_' + tag], 'E1 ' + tag)
            ev = pd.concat([ev, r.drop(columns=['i', 'fc_' + tag])], axis=1)
        for K in (26, 43):
            tag = 'samp%d' % K
            r = run(job_e0, [(i, K) for i in idx], ['i', 'T_' + tag, 'decay_' + tag, 'BRE_' + tag], 'E0 ' + tag)
            ev = pd.concat([ev, r.drop(columns=['i'])], axis=1)
        ev.to_csv(os.path.join(outdir, 'events_tests.csv'), index=False, float_format='%.5g')
        nulls = []
        for name, lam, f_g, seeds in (('brune_fg0.9', 0.0, 0.9, (1,)), ('brune_fgnone', 0.0, None, (1,)),
                                      ('multi_fg0.9', 1.0, 0.9, (1, 2)), ('multi_fg0.6', 1.0, 0.6, (1,)),
                                      ('multi_fg1.3', 1.0, 1.3, (1,)), ('multi_fgnone', 1.0, None, (1,))):
            for sd in seeds:
                r = run(job_n1, [(i, sd, lam, f_g) for i in idx], ['i', 'src', 'T', 'fcn', 'decay', 'BRE'], 'N1 %s seed %d' % (name, sd))
                r['null'] = name; r['seed'] = sd; nulls.append(r)
        for name, f_g, lib_mw, seeds in (('lib7_fg0.9', 0.9, 7.0, (1, 2)), ('lib7_fg0.6', 0.6, 7.0, (1,)), ('lib7_fg1.3', 1.3, 7.0, (1,)),
                                         ('lib7.5_fg0.9', 0.9, 7.5, (1, 2))):
            for sd in seeds:
                r = run(job_n2, [(i, sd, f_g, lib_mw) for i in idx], ['i', 'src', 'T', 'fcn', 'decay', 'BRE'], 'N2 %s seed %d' % (name, sd))
                r['null'] = name; r['seed'] = sd; nulls.append(r)
        nd = pd.concat(nulls, ignore_index=True)
        nd['Mw'] = G['Mw'][nd.i.values]
        nd.to_csv(os.path.join(outdir, 'nulls.csv'), index=False, float_format='%.5g')
        vals = []
        for T_ref in (2.0, 3.0):
            for trend in (0, 1, 2):
                r = run(job_val, [(i, 5, trend, T_ref) for i in idx],
                        ['i', 'nsub', 'T_cat', 'decay_cat', 'BRE_cat', 'decay_eq', 'BRE_eq', 'decay_true', 'BRE_true'],
                        'VAL trend=%d T_ref=%g' % (trend, T_ref))
                r['trend'] = trend; r['T_ref'] = T_ref; vals.append(r)
        vd = pd.concat(vals, ignore_index=True)
        vd['Mw'] = G['Mw'][vd.i.values]
        vd.to_csv(os.path.join(outdir, 'validation.csv'), index=False, float_format='%.5g')
    print('done in %.0f s' % (time.time() - t0))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
