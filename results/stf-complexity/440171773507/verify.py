#!/usr/bin/env python3
"""verify.py - re-derives the headline claims of RESULT.md and exits non-zero if one does not hold.

Run:  python -I verify.py        (numpy, scipy, pandas; about half a minute)

Part A  An independent implementation of the paper's two parameters (written here, it does not import
        the code in code/) is run on the four SCARDEC functions of the paper's Fig. 4 and must return
        the values printed in that figure.
Part B  The mechanism, from first principles: one analytic Brune pulse, the same at every duration,
        is cut, smoothed and sampled the way the catalogue functions are; its decay must fall and its
        BRE must rise with duration.  (Time-domain convolution here; code/ does it in the frequency
        domain.)
Part C  The headline trend numbers are recomputed from the cached per-event tables (events.csv.gz,
        nulls.csv.gz, validation.csv.gz) with a second estimator (numpy.polyfit, Theil-Sen) and a
        fresh bootstrap, and compared with result.json.
"""
import os
import sys
import json
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from scipy.stats import theilslopes

HERE = os.path.dirname(os.path.abspath(__file__))
FAIL = []


def check(name, cond, detail=''):
    print(('PASS  ' if cond else 'FAIL  ') + name + ('   [' + detail + ']' if detail else ''))
    if not cond:
        FAIL.append(name)


# ----------------------------------------------------------------------------------------------
# Part A: independent implementation of the definitions (Neely, Park & Baltay 2024, eqs 1, 2, 4)
# ----------------------------------------------------------------------------------------------
C = 0.7721      # 10%-threshold duration of a Brune pulse times its corner frequency (the paper: 0.77)


def dur10(y, dt):
    above = np.where(y >= 0.1 * np.max(y))[0]
    return (above[-1] - above[0]) * dt, above[0]


def fit_spec(y, dt, free):
    n = 5 * len(y)                                        # zero-pad to five times the length
    amp = np.abs(np.fft.rfft(np.concatenate([y, np.zeros(n - len(y))]))) * dt
    f = np.arange(len(amp)) / (n * dt)
    lf = np.arange(np.log10(f[1]), np.log10(f[-1]) + 1e-12, 0.025)   # every 0.025 log10 units
    a = np.interp(10 ** lf, f[1:], amp[1:]) / (np.sum(y) * dt)       # moment fixed to the long-period level
    la = np.log10(a)
    k0 = np.argmax(la < np.log10(0.5))
    if free:
        best = None
        for n0 in (2.0, 1.5, 3.0):
            try:
                p, _ = curve_fit(lambda x, lfc, nn: -np.log10(1 + 10 ** (nn * (x - lfc))), lf, la, p0=[lf[k0], n0], maxfev=20000)
            except RuntimeError:
                continue
            res = np.sum((-np.log10(1 + 10 ** (p[1] * (lf - p[0]))) - la) ** 2)
            if best is None or res < best[0]:
                best = (res, p)
        return 10 ** best[1][0], best[1][1]
    p, _ = curve_fit(lambda x, lfc: -np.log10(1 + 10 ** (2.0 * (x - lfc))), lf, la, p0=[lf[k0]], maxfev=20000)
    return 10 ** p[0], 2.0


def central_energy(y, dt):
    d = np.empty(len(y))
    d[1:-1] = (y[2:] - y[:-2]) / (2 * dt)                 # central differences written out
    d[0] = (y[1] - y[0]) / dt
    d[-1] = (y[-1] - y[-2]) / dt
    return np.sum(d ** 2) * dt


def bre_of(y, dt):
    T, i0 = dur10(y, dt)
    m0 = np.sum(y) * dt
    w = 2 * np.pi * C / T                                 # Brune pulse with the same 10% duration
    t = np.clip((np.arange(len(y)) - i0) * dt, 0, None)
    brune = m0 * w * w * t * np.exp(-w * t)
    return central_energy(y, dt) / central_energy(brune, dt)


def part_a():
    ex = json.load(open(os.path.join(HERE, 'fig4_examples.json')))['events']
    offs = []
    for e in ex:
        y = np.array(e['moment_rate_Nm_per_s'])
        dt = e['dt']
        p = e['paper_fig4']
        T, _ = dur10(y, dt)
        fc2, _ = fit_spec(y, dt, False)
        fcn, n = fit_spec(y, dt, True)
        b = bre_of(y, dt)
        name = e['event'][:15]
        det = 'T %.2f/%.1f  fc(n=2) %.3f/%.2f  fc(free) %.3f/%.2f  decay %.2f/%.1f  BRE %.2f/%.1f' % (
            T, p['T'], fc2, p['fc_n2'], fcn, p['fc_free'], n, p['decay'], b, p['BRE'])
        ok = (abs(T - p['T']) <= 0.055 and abs(fc2 - p['fc_n2']) <= 0.0056 and abs(fcn - p['fc_free']) <= 0.0056
              and abs(n - p['decay']) <= 0.055 and abs(b - p['BRE']) <= 0.055)
        check('A  Fig. 4 event %s: mine/printed agree to the printed precision' % name, ok, det)
        # magnitude printed in the paper versus magnitude in the SCARDEC file
        offs.append((e['scardec_Mw'] - p['Mw_printed'] - 0.05, e['scardec_Mw'] - p['Mw_printed'] + 0.05))
        # eq. 3 time-domain stress drop with the SCARDEC moment (k = 0.37, beta = 3600 m/s, c = 0.77)
        ds = 7 / 16 * e['scardec_M0_Nm'] * (0.77 / (0.37 * 3600 * T)) ** 3 / 1e6
        check('A  event %s: eq. 3 with the SCARDEC moment gives the printed stress drop (within 20%% + rounding)' % name,
              abs(ds - p['stress_drop_T_MPa']) <= 0.2 * ds + 0.05, '%.2f MPa vs printed %.1f' % (ds, p['stress_drop_T_MPa']))
    lo, hi = max(o[0] for o in offs), min(o[1] for o in offs)
    return lo, hi


# ----------------------------------------------------------------------------------------------
# Part B: one Brune pulse, cut / smoothed / sampled like the catalogue, at several durations
# ----------------------------------------------------------------------------------------------
DT = 0.0703125


def processed_brune(T, f_g, a_on=0.028, a_end=0.078, cut=True):
    """Brune pulse of 10% duration T; optional Gaussian low-pass exp(-(f/f_g)^2/2) by direct convolution
    on a fine grid; sampled at DT; optionally cut where it first exceeds a_on and last exceeds a_end of
    the peak (the catalogue functions start near 3% and stop near 8% of their peak)."""
    w = 2 * np.pi * C / T
    fine = DT / 16
    t = np.arange(-3.0, 3.0 * T + 6.0, fine)
    g = np.where(t > 0, w * w * t * np.exp(-w * np.clip(t, 0, None)), 0.0)
    if f_g:
        sig = 1.0 / (2 * np.pi * f_g)
        k = np.arange(-6 * sig, 6 * sig + fine, fine)
        ker = np.exp(-0.5 * (k / sig) ** 2)
        g = np.convolve(g, ker / ker.sum(), mode='same')
    y = g[::16]
    if cut:
        pk = y.max()
        i0 = np.where(y >= a_on * pk)[0][0]
        i1 = np.where(y >= a_end * pk)[0][-1]
        y = y[i0:i1 + 1]
    else:
        nz = np.where(y > 1e-7 * y.max())[0]
        y = y[nz[0]:nz[-1] + 1]
    return np.concatenate([np.zeros(17), y, np.zeros(42)])


def part_b():
    rows = {}
    for label, f_g, cut in (('ideal (no cut, no smoothing)', None, False), ('cut only', None, True), ('cut + 0.9 Hz smoothing', 0.9, True)):
        out = []
        for T in (3.0, 6.0, 12.0, 25.0, 50.0, 100.0):
            y = processed_brune(T, f_g, cut=cut)
            out.append((T, fit_spec(y, DT, True)[1], bre_of(y, DT)))
        rows[label] = out
        print('      Brune pulse, %-28s' % label + '  '.join('T=%g: n=%.2f BRE=%.2f' % o for o in out))
    ideal, cutonly, full = rows['ideal (no cut, no smoothing)'], rows['cut only'], rows['cut + 0.9 Hz smoothing']
    check('B  ideal Brune pulse (no cut, no smoothing): decay within 0.1 of 2 at every duration',
          all(abs(o[1] - 2) < 0.1 for o in ideal), ' '.join('%.2f' % o[1] for o in ideal))
    check('B  ideal Brune pulse: BRE within 0.05 of 1 from T = 12 s up, but only 0.80-0.95 at T = 3 s (the 10% duration is counted in whole samples)',
          all(abs(o[2] - 1) < 0.05 for o in ideal[2:]) and 0.80 < ideal[0][2] < 0.95, ' '.join('%.2f' % o[2] for o in ideal))
    check('B  cut alone: decay falls by more than 0.25 and BRE rises by more than 40% from T = 6 s to T = 100 s',
          cutonly[1][1] - cutonly[-1][1] > 0.25 and cutonly[-1][2] / cutonly[1][2] > 1.4,
          'decay %.2f -> %.2f, BRE %.2f -> %.2f' % (cutonly[1][1], cutonly[-1][1], cutonly[1][2], cutonly[-1][2]))
    check('B  cut + 0.9 Hz smoothing: decay above 2.1 at T = 3 s, below 1.6 at T = 100 s; BRE below 0.8 at 3 s, above 1.5 at 100 s',
          full[0][1] > 2.1 and full[-1][1] < 1.6 and full[0][2] < 0.8 and full[-1][2] > 1.5,
          'decay %.2f -> %.2f, BRE %.2f -> %.2f' % (full[0][1], full[-1][1], full[0][2], full[-1][2]))
    return rows


# ----------------------------------------------------------------------------------------------
# Part C: headline numbers from the cached per-event tables
# ----------------------------------------------------------------------------------------------
def slope(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    return float(np.polyfit(x[ok], y[ok], 1)[0])


def boot(x, y, nb=400, seed=12345):
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = x[ok], y[ok]
    rng = np.random.default_rng(seed)
    s = [slope(x[j], y[j]) for j in (rng.integers(0, len(x), len(x)) for _ in range(nb))]
    return float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))


def binned(mw, q, off=0.633):
    out = []
    for c in np.arange(5.25, 7.76, 0.25) + off:
        v = q[(mw >= c - 0.125) & (mw < c + 0.125) & np.isfinite(q)]
        out.append(np.median(v) if len(v) >= 5 else np.nan)
    return np.array(out)


def part_c(off_window):
    ev = pd.read_csv(os.path.join(HERE, 'events.csv.gz'))
    nu = pd.read_csv(os.path.join(HERE, 'nulls.csv.gz'))
    va = pd.read_csv(os.path.join(HERE, 'validation.csv.gz'))
    res = json.load(open(os.path.join(HERE, 'result.json')))
    N = res['numbers']
    mw = ev.Mw.values
    dec, bre = ev.decay.values, ev.BRE.values
    lb = np.log10(bre)

    # -- the paper's magnitude axis
    lo = max(off_window[0], mw.min() - 4.95, mw.max() - 8.45)
    hi = min(off_window[1], mw.min() - 4.85, mw.max() - 8.35)
    check('C  one constant offset maps SCARDEC Mw onto all six magnitudes printed in the paper', lo < hi and lo <= 0.633 <= hi,
          'offset window %.3f-%.3f; archive Mw %.3f-%.3f, paper 4.9-8.4' % (lo, hi, mw.min(), mw.max()))

    # -- reproduction of the published numbers (events through 2021, the paper's period)
    p = (ev.year <= 2021).values
    pd_dec = np.array([2.1, 2.0, 1.9, 1.8, 1.8, 1.8, 1.7, 1.7, 1.6, 1.6, 1.5])
    pd_bre = np.array([0.8, 0.9, 1.0, 1.1, 1.2, 1.2, 1.3, 1.6, 3.3, 2.4, 3.1])
    bd, bb = binned(mw[p], dec[p]), binned(mw[p], bre[p])
    check('C  binned median decay (11 bins) within 0.05 of the values printed in the paper Fig. 7d',
          np.max(np.abs(bd - pd_dec)) <= 0.0501, 'mine ' + ' '.join('%.2f' % v for v in bd))
    check('C  binned median BRE within 0.07 of the paper Fig. 7b in the 8 bins up to printed Mw 7.0',
          np.max(np.abs(bb[:8] - pd_bre[:8])) <= 0.07, 'mine ' + ' '.join('%.2f' % v for v in bb))
    check('C  without the offset the paper bins cannot be reproduced (no events below SCARDEC Mw 5.5)', mw.min() > 5.5)
    check('C  median decay and BRE inside the paper intervals 1.93-1.95 and 0.93-1.01',
          1.93 <= round(float(np.median(dec[p])), 2) <= 1.95 and 0.93 <= np.median(bre[p]) <= 1.01,
          'decay %.3f, BRE %.3f, n = %d (paper 3951)' % (np.median(dec[p]), np.median(bre[p]), p.sum()))
    nq = int(((dec < 2) & (bre > 1))[p].sum())
    check('C  events with decay < 2 and BRE > 1: within 10 of the 1398 in the paper', abs(nq - 1398) <= 10, str(nq))

    # -- baseline trend
    s_dec, s_bre = slope(mw, dec), slope(mw, lb)
    ci_d, ci_b = boot(mw, dec), boot(mw, lb)
    check('C  baseline: decay falls and log10 BRE rises with Mw, both intervals exclude zero',
          ci_d[1] < 0 < ci_b[0], 'decay %.3f (%.3f, %.3f); log10 BRE %.3f (%.3f, %.3f) per Mw unit' % (s_dec, *ci_d, s_bre, *ci_b))
    check('C  result.json baseline slopes equal the recomputed ones',
          abs(N['decay_slope_per_Mw'] - s_dec) < 2e-3 and abs(N['log10BRE_slope_per_Mw'] - s_bre) < 2e-3)
    sub = np.random.default_rng(7).choice(len(mw), 1500, replace=False)
    ts_d = theilslopes(dec[sub], mw[sub])[0]
    ts_b = theilslopes(lb[sub], mw[sub])[0]
    check('C  Theil-Sen slopes (1500 random events) have the same signs', ts_d < -0.1 and ts_b > 0.05, 'decay %.3f, log10 BRE %.3f' % (ts_d, ts_b))

    # -- magnitude or duration?  decay ~ Mw + log10(samples per duration)
    lnt = np.log10(ev['T'].values / ev.dt.values)
    A = np.column_stack([np.ones(len(mw)), mw, lnt])
    cf = np.linalg.lstsq(A, dec, rcond=None)[0]
    r2_both = 1 - np.var(dec - A.dot(cf)) / np.var(dec)
    r2_mw = np.corrcoef(mw, dec)[0, 1] ** 2
    r2_nt = np.corrcoef(lnt, dec)[0, 1] ** 2
    check('C  at a fixed number of samples per duration the decay no longer depends on magnitude (|coefficient| < 0.03 against -0.27 alone)',
          abs(cf[1]) < 0.03 and r2_nt > 2 * r2_mw and r2_both - r2_nt < 0.005,
          'Mw coefficient %.3f; R2: Mw only %.3f, samples only %.3f, both %.3f' % (cf[1], r2_mw, r2_nt, r2_both))

    # -- (ii) equalisation: nothing of either trend survives
    for tag in ('eq2_fg0.9', 'eq2_fg0.6', 'eq2_fg1.3', 'eq3_fg0.9', 'eq3_fg0.6', 'eq3_fg1.3'):
        de, be = ev['decay_' + tag].values, np.log10(ev['BRE_' + tag].values)
        ok = np.isfinite(de)
        fd = slope(mw[ok], de[ok]) / slope(mw[ok], dec[ok])
        fb = slope(mw[ok], be[ok]) / slope(mw[ok], lb[ok])
        check('C  equalised %-10s: less than 25%% of the decay trend survives, BRE trend does not survive (ratio < 0.25)' % tag,
              fd < 0.25 and fb < 0.25, 'decay ratio %+.2f, log10 BRE ratio %+.2f, n = %d' % (fd, fb, ok.sum()))
    de, be = ev['decay_eq2_fg0.9'].values, np.log10(ev['BRE_eq2_fg0.9'].values)
    ok = np.isfinite(de)
    check('C  result.json equalised slopes (T_ref = 2 s) equal the recomputed ones',
          abs(N['equalised_Tref2_decay_slope_after'] - slope(mw[ok], de[ok])) < 2e-3
          and abs(N['equalised_Tref2_decay_slope_before'] - slope(mw[ok], dec[ok])) < 2e-3
          and abs(N['equalised_Tref2_log10BRE_slope_after'] - slope(mw[ok], be[ok])) < 2e-3
          and abs(N['equalised_Tref2_log10BRE_slope_before'] - slope(mw[ok], lb[ok])) < 2e-3,
          'decay %.3f -> %.3f, log10 BRE %.3f -> %.3f' % (slope(mw[ok], dec[ok]), slope(mw[ok], de[ok]), slope(mw[ok], lb[ok]), slope(mw[ok], be[ok])))
    ci = boot(mw[ok], de[ok])
    check('C  equalised decay slope (T_ref = 2 s): fresh bootstrap interval lies above -0.03 per Mw unit', ci[0] > -0.03, '(%.3f, %.3f)' % ci)
    tsd = theilslopes(de[ok][:1500], mw[ok][:1500])[0]
    check('C  Theil-Sen equalised decay slope is not negative beyond -0.03', tsd > -0.03, '%.3f' % tsd)
    # equal samples per duration alone does not remove the decay trend
    for tag in ('samp26', 'samp43'):
        d2, b2 = ev['decay_' + tag].values, np.log10(ev['BRE_' + tag].values)
        ok2 = np.isfinite(d2)
        r = slope(mw[ok2], d2[ok2]) / slope(mw[ok2], dec[ok2])
        rb = slope(mw[ok2], b2[ok2]) / slope(mw[ok2], lb[ok2])
        check('C  equal samples per duration WITHOUT equal band limit (%s): decay trend stays (ratio > 1), BRE trend drops below 40%%' % tag,
              r > 1.0 and rb < 0.4, 'decay ratio %.2f, log10 BRE ratio %.2f' % (r, rb))

    # -- the two cut ends replaced by smooth ramps (10% of T at the end, 5% at the start)
    dt_ = ev['decay_taper10'].values
    r = slope(mw, dt_) / s_dec
    rb = slope(mw, np.log10(ev['BRE_taper10'].values)) / s_bre
    check('C  ramps instead of cut ends: 40-55% of the decay slope and more than 90% of the log BRE slope remain', 0.40 <= r <= 0.55 and rb > 0.9,
          'decay ratio %.3f, log10 BRE ratio %.3f' % (r, rb))
    check('C  result.json ramp numbers equal the recomputed ones', abs(N['taper_decay_surviving_fraction'][0] - r) < 5e-3
          and abs(N['taper_log10BRE_surviving_fraction'][0] - rb) < 5e-3)
    big = mw >= 7
    check('C  at Mw >= 7 nearly every catalogue decay is below 2 (> 95%), with ramps fewer than 20% are',
          (dec[big] < 2).mean() > 0.95 and (dt_[big] < 2).mean() < 0.2,
          '%d of %d in the catalogue, %d with ramps' % ((dec[big] < 2).sum(), big.sum(), (dt_[big] < 2).sum()))
    for t in ('taper5', 'taper20'):
        rr = slope(mw, ev['decay_' + t].values) / s_dec
        check('C  same with ramp length %s: 40-55%% of the decay slope remains' % t, 0.40 <= rr <= 0.55, '%.3f' % rr)

    # -- decay fitted on a band that is the same multiple of each corner frequency and lies below 0.7 Hz
    for k in (3, 5, 10):
        q = ev['decay_k%d' % k].values
        inb = (k * 0.77214 / ev['T'].values <= 0.7) & np.isfinite(q)
        sl = slope(mw[inb], q[inb])
        ci_k = boot(mw[inb], q[inb], nb=300)
        check('C  decay fitted up to %d corner frequencies, events whose band stays below 0.7 Hz: no decrease with Mw' % k, ci_k[0] > 0,
              'slope %.3f (%.3f, %.3f), n = %d; full-band decay of the same events %.3f' % (sl, ci_k[0], ci_k[1], inb.sum(), slope(mw[inb], dec[inb])))

    # -- (iii) null models
    for key, lo_d, hi_d in (('brune_fg0.9_s1', 0.6, 0.9), ('multi_fg0.9_s1', 0.6, 0.9), ('multi_fg0.9_s2', 0.6, 0.9),
                            ('lib7.5_fg0.9_s1', 0.6, 0.95), ('lib7_fg0.9_s1', 0.6, 0.95)):
        dn, bn = nu['decay_' + key].values, np.log10(nu['BRE_' + key].values)
        fd, fb = slope(mw, dn) / s_dec, slope(mw, bn) / s_bre
        check('C  null %-16s: processing alone gives %.0f%%-%.0f%% of the decay slope' % (key, 100 * lo_d, 100 * hi_d), lo_d <= fd <= hi_d,
              'decay %.0f%%, log10 BRE %.0f%% of the observed slope' % (100 * fd, 100 * fb))
    dn = nu['decay_brune_fg0.9_s1'].values
    bn_ = binned(mw, dn, 0.633)
    bo_ = binned(mw, dec, 0.633)
    check('C  null of identical Brune pulses reproduces the observed binned median decay within 0.06 in all 11 bins',
          np.nanmax(np.abs(bn_ - bo_)) <= 0.06, 'null ' + ' '.join('%.2f' % v for v in bn_) + ' | observed ' + ' '.join('%.2f' % v for v in bo_))
    Tdur = ev['T'].values
    worst = 0.0
    det = []
    for lo_, hi_ in ((2, 3), (3, 4.5), (4.5, 7), (7, 12), (12, 25), (25, 500)):
        sel = (Tdur >= lo_) & (Tdur < hi_)
        a, b = np.median(dec[sel]), np.median(dn[sel])
        worst = max(worst, abs(a - b))
        det.append('%g-%g s: %.2f/%.2f' % (lo_, hi_, a, b))
    short = Tdur < 2
    check('C  by duration class the identical-Brune null follows the catalogue median decay within 0.04 above 2 s, and is lower by more than 0.1 below 2 s',
          worst <= 0.04 and np.median(dec[short]) - np.median(dn[short]) > 0.1,
          'catalogue/null ' + ', '.join(det) + '; < 2 s: %.2f/%.2f (n = %d)' % (np.median(dec[short]), np.median(dn[short]), short.sum()))
    check('C  result.json null fractions equal the recomputed ones',
          abs(N['null_brune_decay_fraction'] - slope(mw, dn) / s_dec) < 5e-3
          and abs(N['null_brune_log10BRE_fraction'] - slope(mw, np.log10(nu['BRE_brune_fg0.9_s1'].values)) / s_bre) < 5e-3
          and abs(N['null_multi_log10BRE_fraction_seed1'] - slope(mw, np.log10(nu['BRE_multi_fg0.9_s1'].values)) / s_bre) < 5e-3)

    # -- known-truth tests on synthetic catalogues (as catalogued / equalised / truth at equal resolution)
    def vs(col, tag, log=False):
        q = va[col + '_' + tag].values
        okv = np.isfinite(va['decay_eq_' + tag].values) & np.isfinite(q)
        return slope(mw[okv], np.log10(q[okv]) if log else q[okv])
    for tag in ('t0_ref2', 't0_ref3'):
        a, b, t = vs('decay_cat', tag), vs('decay_eq', tag), vs('decay_true', tag)
        c, d, u = vs('BRE_cat', tag, True), vs('BRE_eq', tag, True), vs('BRE_true', tag, True)
        check('C  synthetic catalogue without any real trend (%s): trends appear in the catalogue view, the equalisation removes them and returns the truth' % tag,
              a < -0.1 and c > 0.05 and abs(b - t) < 0.02 and abs(d - u) < 0.02 and b > -0.01 and abs(d) < 0.03,
              'decay %.3f -> %.3f (truth %.3f); log10 BRE %.3f -> %.3f (truth %.3f)' % (a, b, t, c, d, u))
    for ref in ('ref2', 'ref3'):
        a0, a2 = vs('decay_cat', 't0_' + ref), vs('decay_cat', 't2_' + ref)
        b0, b2 = vs('decay_eq', 't0_' + ref), vs('decay_eq', 't2_' + ref)
        check('C  LIMIT OF THE TEST (%s): a real fall-off trend (2.4 at Mw 5.5 to 1.6 at Mw 8.5) changes neither the catalogue-view nor the equalised decay slope by more than 0.02' % ref,
              abs(a2 - a0) < 0.02 and abs(b2 - b0) < 0.02, 'catalogue view %.3f vs %.3f without; equalised %.3f vs %.3f without' % (a2, a0, b2, b0))
        c0, c1 = vs('BRE_cat', 't0_' + ref, True), vs('BRE_cat', 't1_' + ref, True)
        d0, d1 = vs('BRE_eq', 't0_' + ref, True), vs('BRE_eq', 't1_' + ref, True)
        check('C  LIMIT OF THE TEST (%s): a real trend in the number of sub-events raises the catalogue-view BRE slope by > 0.08 but the equalised slope by < 0.05 (and > 0)' % ref,
              c1 - c0 > 0.08 and 0 < d1 - d0 < 0.05, 'catalogue view %.3f vs %.3f without; equalised %.3f vs %.3f without' % (c1, c0, d1, d0))
    de, be = ev['decay_eq2_fg0.9'].values, np.log10(ev['BRE_eq2_fg0.9'].values)
    ok = np.isfinite(de)
    check('C  observed equalised log10 BRE slope (T_ref = 2 s) is not positive (fresh bootstrap upper bound < 0)', boot(mw[ok], be[ok])[1] < 0,
          '%.3f (%.3f, %.3f)' % ((slope(mw[ok], be[ok]),) + boot(mw[ok], be[ok])))
    return N


def main():
    off_window = part_a()
    part_b()
    part_c(off_window)
    print()
    if FAIL:
        print('%d check(s) FAILED:' % len(FAIL))
        for f in FAIL:
            print('   ', f)
        sys.exit(1)
    print('all checks passed')


if __name__ == '__main__':
    main()
