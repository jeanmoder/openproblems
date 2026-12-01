#!/usr/bin/env python3
"""Step 3: trends, bootstrap intervals, summary numbers, compact tables, figure.

Usage: python -I analyze.py workdir/tests outdir
  reads  workdir/tests/{events_tests.csv,nulls.csv,validation.csv}
  writes outdir/{events.csv.gz,nulls.csv.gz,validation.csv.gz,summary.json,trends.png}
"""
import os
import sys
import json
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import restests as rt   # noqa: E402

OFFSET = 0.633          # the paper's printed magnitudes = SCARDEC Mw - about 0.63 (see RESULT.md)
PAPER_CENTRES = np.arange(5.25, 7.76, 0.25)
PAPER_DECAY = [2.1, 2.0, 1.9, 1.8, 1.8, 1.8, 1.7, 1.7, 1.6, 1.6, 1.5]
PAPER_BRE = [0.8, 0.9, 1.0, 1.1, 1.2, 1.2, 1.3, 1.6, 3.3, 2.4, 3.1]
NB = 2000
LO, HI = 6.0, 7.5       # "small" = Mw < 6.0, "large" = Mw >= 7.5 for the difference of medians


def r4(x):
    return None if x is None or not np.isfinite(x) else round(float(x), 4)


def slope_ci(mw, q, seed=0):
    ok = np.isfinite(q) & np.isfinite(mw)
    s, lo, hi = rt.boot_slope(mw[ok], q[ok], NB, seed)
    return dict(slope=r4(s), lo=r4(lo), hi=r4(hi), n=int(ok.sum()))


def ratio_ci(mw, num, den, seed=0):
    ok = np.isfinite(num) & np.isfinite(den)
    r, lo, hi = rt.boot_ratio(mw[ok], num[ok], den[ok], NB, seed)
    return dict(ratio=round(r, 4), lo=round(lo, 4), hi=round(hi, 4), n=int(ok.sum()))


def dmed(mw, q):
    return float(np.median(q[mw >= HI]) - np.median(q[mw < LO]))


def dmed_ci(mw, q, seed=0, q_ref=None):
    """Median(q | Mw >= 7.5) - median(q | Mw < 6.0), bootstrap over events. With q_ref also the ratio
    of this difference to the same difference for q_ref (paired bootstrap)."""
    ok = np.isfinite(q) & (np.isfinite(q_ref) if q_ref is not None else True)
    mw, q = mw[ok], q[ok]
    qr = q_ref[ok] if q_ref is not None else None
    rng = np.random.default_rng(seed)
    n = len(mw)
    d = np.empty(NB)
    rr = np.empty(NB)
    for k in range(NB):
        j = rng.integers(0, n, n)
        d[k] = dmed(mw[j], q[j])
        if qr is not None:
            rr[k] = d[k] / dmed(mw[j], qr[j])
    out = dict(diff=r4(dmed(mw, q)), lo=r4(np.percentile(d, 2.5)), hi=r4(np.percentile(d, 97.5)),
               n_small=int((mw < LO).sum()), n_large=int((mw >= HI).sum()))
    if qr is not None:
        out.update(ratio=round(dmed(mw, q) / dmed(mw, qr), 3), ratio_lo=round(float(np.percentile(rr, 2.5)), 3),
                   ratio_hi=round(float(np.percentile(rr, 97.5)), 3))
    return out


def binned(mw, q, centres=PAPER_CENTRES + OFFSET, half=0.125, seed=0):
    rng = np.random.default_rng(seed)
    out = []
    for c in centres:
        v = q[(mw >= c - half) & (mw < c + half) & np.isfinite(q)]
        if len(v) < 5:
            out.append(dict(Mw=round(float(c), 3), n=int(len(v)), median=None, lo=None, hi=None))
            continue
        bs = [np.median(v[rng.integers(0, len(v), len(v))]) for _ in range(1000)]
        out.append(dict(Mw=round(float(c), 3), n=int(len(v)), median=round(float(np.median(v)), 3),
                        lo=round(float(np.percentile(bs, 2.5)), 3), hi=round(float(np.percentile(bs, 97.5)), 3)))
    return out


def meds(b):
    return [x['median'] for x in b]


def main(tdir, outdir):
    ev = pd.read_csv(os.path.join(tdir, 'events_tests.csv'))
    nd = pd.read_csv(os.path.join(tdir, 'nulls.csv'))
    vd = pd.read_csv(os.path.join(tdir, 'validation.csv'))
    tp = pd.read_csv(os.path.join(tdir, 'taper.csv'))
    assert (tp.i.values == np.arange(len(ev))).all()
    ev = pd.concat([ev, tp.drop(columns='i')], axis=1)
    mw = ev.Mw.values
    ev['NT'] = ev['T'] / ev['dt']
    dec, bre = ev.decay.values, ev.BRE.values
    lb = np.log10(bre)
    S = {}

    # ---- the paper's magnitude axis
    ex = {'20161027_081750': 5.1, '19970625_095012': 5.2, '20161214_020122': 5.4, '19960328_195107': 5.2}
    lo_w, hi_w = -np.inf, np.inf
    cons = []
    for k, printed in list(ex.items()) + [('min', 4.9), ('max', 8.4)]:
        m = float(mw.min()) if k == 'min' else float(mw.max()) if k == 'max' else float(ev.Mw[ev.event.str.startswith(k)].iloc[0])
        a, b = m - (printed + 0.05), m - (printed - 0.05)     # offsets for which m - offset rounds to the printed value
        cons.append(dict(item=k, scardec_Mw=m, printed=printed, offset_min=round(a, 3), offset_max=round(b, 3)))
        lo_w, hi_w = max(lo_w, a), min(hi_w, b)
    S['magnitude_offset'] = dict(constraints=cons, common_window=[round(lo_w, 3), round(hi_w, 3)], used=OFFSET,
                                 note='printed magnitude = SCARDEC Mw - offset; 0.633 = 6.7 - 6.067 is one value inside the window')

    # ---- reproduction (events through 2021, the paper's period) and baseline trend (all events)
    p21 = (ev.year <= 2021).values
    rng = np.random.default_rng(1)

    def med_ci(v):
        bs = [np.median(v[rng.integers(0, len(v), len(v))]) for _ in range(1000)]
        return [round(float(np.median(v)), 3), round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)]
    R = dict(
        n_all=int(len(ev)), n_through_2021=int(p21.sum()), paper_n=3951,
        Mw_range_archive=[float(mw.min()), float(mw.max())], paper_Mw_range=[4.9, 8.4],
        median_BRE_through_2021=med_ci(bre[p21]), paper_median_BRE=[0.97, 0.93, 1.01],
        median_decay_through_2021=med_ci(dec[p21]), paper_median_decay=[1.94, 1.93, 1.95],
        BRE_range=[round(float(bre[p21].min()), 2), round(float(bre[p21].max()), 1)], paper_BRE_range=[0.3, 152],
        decay_range=[round(float(dec[p21].min()), 2), round(float(dec[p21].max()), 2)], paper_decay_range=[1.2, 3.4],
        n_decay_lt2_BRE_gt1=int(((dec < 2) & (bre > 1))[p21].sum()), paper_n_decay_lt2_BRE_gt1=1398,
        binned_decay_through_2021=binned(mw[p21], dec[p21]), paper_binned_decay=PAPER_DECAY,
        binned_BRE_through_2021=binned(mw[p21], bre[p21]), paper_binned_BRE=PAPER_BRE)
    R['max_abs_diff_binned_decay'] = round(float(np.max(np.abs(np.array(meds(R['binned_decay_through_2021'])) - PAPER_DECAY))), 3)
    dB = np.abs(np.array(meds(R['binned_BRE_through_2021'])) - PAPER_BRE)
    R['abs_diff_binned_BRE'] = [round(float(x), 2) for x in dB]
    S['reproduction'] = R
    S['baseline_trend'] = dict(decay=slope_ci(mw, dec), log10BRE=slope_ci(mw, lb),
                               decay_dmed=dmed_ci(mw, dec), log10BRE_dmed=dmed_ci(mw, lb),
                               binned_decay=binned(mw, dec), binned_BRE=binned(mw, bre),
                               spearman_decay=round(float(pd.Series(mw).corr(pd.Series(dec), method='spearman')), 3),
                               spearman_BRE=round(float(pd.Series(mw).corr(pd.Series(bre), method='spearman')), 3))
    # step at Mw 7 (where the SCARDEC processing branch changes): local linear fit on 6.5 <= Mw < 7.5
    w = (mw >= 6.5) & (mw < 7.5)

    def step7(q, seed=0):
        x = mw[w] - 7.0
        A = np.column_stack([np.ones(w.sum()), x, (x >= 0).astype(float)])
        yq = q[w]
        est = np.linalg.lstsq(A, yq, rcond=None)[0][2]
        rg = np.random.default_rng(seed)
        bs = []
        for _ in range(NB):
            j = rg.integers(0, len(x), len(x))
            bs.append(np.linalg.lstsq(A[j], yq[j], rcond=None)[0][2])
        return dict(step=r4(est), lo=r4(np.percentile(bs, 2.5)), hi=r4(np.percentile(bs, 97.5)), n=int(w.sum()))
    S['step_at_Mw7'] = dict(decay=step7(dec), log10BRE=step7(lb))

    # ---- (i) resolution versus magnitude
    res = []
    for lo in np.arange(5.5, 8.6, 0.25):
        b = (mw >= lo) & (mw < lo + 0.25)
        if b.sum() < 5:
            continue
        res.append(dict(Mw_lo=float(lo), n=int(b.sum()), median_T_s=round(float(np.median(ev['T'][b])), 2),
                        samples_per_T_p5=round(float(np.percentile(ev.NT[b], 5)), 0),
                        samples_per_T_median=round(float(np.median(ev.NT[b])), 0),
                        samples_per_T_p95=round(float(np.percentile(ev.NT[b], 95)), 0),
                        nyquist_over_fcT=round(float(np.median(0.5 / ev.dt[b] * ev['T'][b] / 0.77214)), 0),
                        cycles_of_0p9Hz_per_T=round(float(np.median(0.9 * ev['T'][b])), 1),
                        median_end_step=round(float(np.median(ev.end_step[b])), 4),
                        median_onset_step=round(float(np.median(ev.onset_step[b])), 4)))
    S['resolution_by_magnitude'] = res
    S['resolution_slopes'] = dict(log10_samples_per_T=slope_ci(mw, np.log10(ev.NT.values)),
                                  end_step=slope_ci(mw, ev.end_step.values), onset_step=slope_ci(mw, ev.onset_step.values))
    S['sampling'] = dict(dt_values=sorted(set(np.round(ev.dt.values, 7).tolist())),
                         n_by_dt={str(k): int(v) for k, v in ev.dt.round(7).value_counts().items()},
                         end_step_percentiles_5_50_95=[round(float(x), 4) for x in np.percentile(ev.end_step, [5, 50, 95])],
                         onset_step_percentiles_5_50_95=[round(float(x), 4) for x in np.percentile(ev.onset_step, [5, 50, 95])])

    # ---- magnitude or duration? regress on Mw and on log10(samples per duration) together
    lnt = np.log10(ev.NT.values)

    def two(y, seed=0):
        def fit(yy, cols):
            A = np.column_stack([np.ones(len(yy))] + cols)
            c = np.linalg.lstsq(A, yy, rcond=None)[0]
            return c, 1 - np.var(yy - A.dot(c)) / np.var(yy)
        c1, r1 = fit(y, [mw]); c3, r3 = fit(y, [lnt]); c2, r2 = fit(y, [mw, lnt])
        rg = np.random.default_rng(seed)
        bs = np.array([fit(y[j], [mw[j], lnt[j]])[0][1:] for j in (rg.integers(0, len(y), len(y)) for _ in range(NB))])
        return dict(Mw_only=dict(coef=r4(c1[1]), R2=round(float(r1), 3)), samples_only=dict(coef_per_decade=r4(c3[1]), R2=round(float(r3), 3)),
                    both=dict(coef_Mw=r4(c2[1]), coef_Mw_ci=[r4(np.percentile(bs[:, 0], 2.5)), r4(np.percentile(bs[:, 0], 97.5))],
                              coef_log10_samples=r4(c2[2]), coef_log10_samples_ci=[r4(np.percentile(bs[:, 1], 2.5)), r4(np.percentile(bs[:, 1], 97.5))],
                              R2=round(float(r2), 3)))
    S['magnitude_or_duration'] = dict(corr_Mw_log10_samples_per_T=round(float(np.corrcoef(mw, lnt)[0, 1]), 3), decay=two(dec), log10BRE=two(lb))
    # ---- edge steps in BRE (assumption-free, on the catalogue functions themselves)
    edge = (ev.BRE_onset + ev.BRE_end).values
    S['edge_steps'] = dict(
        median_edge_share_of_BRE_by_bin=[dict(Mw_lo=r['Mw_lo'], share=round(float(np.median((edge / bre)[(mw >= r['Mw_lo']) & (mw < r['Mw_lo'] + 0.25)])), 3)) for r in res],
        slope_log10BRE=slope_ci(mw, lb), slope_log10BRE_noedge=slope_ci(mw, np.log10(ev.BRE_noedge.values)),
        ratio_noedge_over_full=ratio_ci(mw, np.log10(ev.BRE_noedge.values), lb),
        binned_BRE_noedge=binned(mw, ev.BRE_noedge.values))
    # ---- truncation steps replaced by smooth ramps (taper_test.py): what the two cut ends do to the trends
    S['taper'] = {}
    for t in (5, 10, 20):
        dt_, bt_ = ev['decay_taper%d' % t].values, np.log10(ev['BRE_taper%d' % t].values)
        S['taper']['ramp_%d_percent_of_T' % t] = dict(
            decay=slope_ci(mw, dt_), decay_surviving_fraction=ratio_ci(mw, dt_, dec),
            log10BRE=slope_ci(mw, bt_), log10BRE_surviving_fraction=ratio_ci(mw, bt_, lb),
            binned_decay=binned(mw, dt_), binned_BRE=binned(mw, ev['BRE_taper%d' % t].values),
            n_decay_below_2_at_Mw_ge_7=int(((dt_ < 2) & (mw >= 7)).sum()), n_Mw_ge_7=int((mw >= 7).sum()),
            n_decay_below_2_at_Mw_ge_7_catalogue=int(((dec < 2) & (mw >= 7)).sum()))
    # ---- decay fitted on the same relative band f <= kappa * fcT
    S['band_limited_decay'] = {}
    for k in (3, 5, 10, 20):
        q = ev['decay_k%d' % k].values
        inband = (k * 0.77214 / ev['T'].values) <= 0.7
        S['band_limited_decay']['kappa_%d' % k] = dict(
            all=slope_ci(mw, q), n_fit_band_below_0p7Hz=int(inband.sum()),
            Mw_min_inband=r4(mw[inband].min()) if inband.any() else None,
            only_band_below_0p7Hz=slope_ci(mw[inband], q[inband]) if inband.sum() > 50 else None,
            full_band_decay_same_events=slope_ci(mw[inband], dec[inband]) if inband.sum() > 50 else None,
            binned=binned(mw, q), binned_inband=binned(mw[inband], q[inband]) if inband.sum() > 50 else None)

    # ---- (ii) equalisation
    S['equalised'] = {}
    for tag in [c[len('decay_'):] for c in ev.columns if (c.startswith('decay_eq') or c.startswith('decay_samp')) and not c.endswith('fgnone')]:
        de, bev = ev['decay_' + tag].values, ev['BRE_' + tag].values
        be = np.log10(bev)
        ok = np.isfinite(de)
        E = dict(
            n=int(ok.sum()), n_excluded_too_short=int((~ok).sum()), Mw_min=float(mw[ok].min()),
            decay_before=slope_ci(mw[ok], dec[ok]), decay_after=slope_ci(mw[ok], de[ok]),
            decay_surviving_fraction=ratio_ci(mw[ok], de[ok], dec[ok]),
            log10BRE_before=slope_ci(mw[ok], lb[ok]), log10BRE_after=slope_ci(mw[ok], be[ok]),
            log10BRE_surviving_fraction=ratio_ci(mw[ok], be[ok], lb[ok]),
            decay_dmed_before=dmed_ci(mw[ok], dec[ok]), decay_dmed_after=dmed_ci(mw[ok], de[ok], q_ref=dec[ok]),
            log10BRE_dmed_before=dmed_ci(mw[ok], lb[ok]), log10BRE_dmed_after=dmed_ci(mw[ok], be[ok], q_ref=lb[ok]),
            binned_decay_after=binned(mw[ok], de[ok]), binned_BRE_after=binned(mw[ok], bev[ok]),
            binned_decay_before=binned(mw[ok], dec[ok]), binned_BRE_before=binned(mw[ok], bre[ok]))
        # bracket for the events too short to be equalised: keep them, unmodified
        de2, be2 = np.where(ok, de, dec), np.where(ok, be, lb)
        E['keeping_short_events_unmodified'] = dict(decay_after=slope_ci(mw, de2), decay_surviving_fraction=ratio_ci(mw, de2, dec),
                                                    log10BRE_after=slope_ci(mw, be2), log10BRE_surviving_fraction=ratio_ci(mw, be2, lb))
        S['equalised'][tag] = E

    # ---- (iii) null models
    S['null'] = {}
    wide = pd.DataFrame({'i': np.arange(len(ev))})
    lt7 = mw < 7
    S['observed'] = dict(decay=slope_ci(mw, dec), log10BRE=slope_ci(mw, lb), decay_dmed=dmed_ci(mw, dec), log10BRE_dmed=dmed_ci(mw, lb),
                         below_Mw7=dict(decay=slope_ci(mw[lt7], dec[lt7]), log10BRE=slope_ci(mw[lt7], lb[lt7])),
                         median_decay_Mw_lt6=r4(np.median(dec[mw < LO])), median_BRE_Mw_lt6=r4(np.median(bre[mw < LO])),
                         median_decay_Mw_ge7p5=r4(np.median(dec[mw >= HI])), median_BRE_Mw_ge7p5=r4(np.median(bre[mw >= HI])))
    for (name, seed), g in nd.groupby(['null', 'seed'], sort=False):
        g = g.sort_values('i')
        assert (g.i.values == np.arange(len(ev))).all()
        dn, bnv = g.decay.values, g.BRE.values
        bn = np.log10(bnv)
        key = '%s_s%d' % (name, seed)
        wide['decay_' + key] = dn
        wide['BRE_' + key] = bnv
        S['null'][key] = dict(
            decay_null=slope_ci(mw, dn), decay_fraction_of_observed=ratio_ci(mw, dn, dec),
            decay_residual_obs_minus_null=slope_ci(mw, dec - dn),
            decay_dmed=dmed_ci(mw, dn, q_ref=dec),
            log10BRE_null=slope_ci(mw, bn), log10BRE_fraction_of_observed=ratio_ci(mw, bn, lb),
            log10BRE_residual_obs_minus_null=slope_ci(mw, lb - bn),
            log10BRE_dmed=dmed_ci(mw, bn, q_ref=lb),
            below_Mw7=dict(decay=slope_ci(mw[lt7], dn[lt7]), decay_fraction_of_observed=ratio_ci(mw[lt7], dn[lt7], dec[lt7]),
                           log10BRE=slope_ci(mw[lt7], bn[lt7]), log10BRE_fraction_of_observed=ratio_ci(mw[lt7], bn[lt7], lb[lt7])),
            binned_decay=binned(mw, dn), binned_BRE=binned(mw, bnv),
            max_abs_diff_binned_decay_vs_observed=round(float(np.max(np.abs(np.array(meds(binned(mw, dn))) - np.array(meds(binned(mw, dec)))))), 3),
            median_decay_Mw_lt6=r4(np.median(dn[mw < LO])), median_BRE_Mw_lt6=r4(np.median(bnv[mw < LO])),
            median_decay_Mw_ge7p5=r4(np.median(dn[mw >= HI])), median_BRE_Mw_ge7p5=r4(np.median(bnv[mw >= HI])))

    # ---- known-truth test of the equalisation
    S['validation'] = {}
    vwide = pd.DataFrame({'i': np.arange(len(ev))})
    for (tr, tref), g in vd.groupby(['trend', 'T_ref'], sort=False):
        g = g.sort_values('i')
        m = g.Mw.values
        ok = np.isfinite(g.decay_eq.values)
        tag = 't%d_ref%g' % (tr, tref)
        for c in ('decay_cat', 'BRE_cat', 'decay_eq', 'BRE_eq', 'decay_true', 'BRE_true'):
            vwide['%s_%s' % (c, tag)] = g[c].values
        S['validation'][tag] = dict(
            n=int(ok.sum()),
            decay_as_catalogued=slope_ci(m[ok], g.decay_cat.values[ok]), decay_equalised=slope_ci(m[ok], g.decay_eq.values[ok]),
            decay_truth_at_equal_resolution=slope_ci(m[ok], g.decay_true.values[ok]),
            log10BRE_as_catalogued=slope_ci(m[ok], np.log10(g.BRE_cat.values[ok])), log10BRE_equalised=slope_ci(m[ok], np.log10(g.BRE_eq.values[ok])),
            log10BRE_truth_at_equal_resolution=slope_ci(m[ok], np.log10(g.BRE_true.values[ok])),
            binned_decay_as_catalogued=meds(binned(m[ok], g.decay_cat.values[ok])), binned_decay_equalised=meds(binned(m[ok], g.decay_eq.values[ok])),
            binned_decay_truth=meds(binned(m[ok], g.decay_true.values[ok])),
            binned_BRE_as_catalogued=meds(binned(m[ok], g.BRE_cat.values[ok])), binned_BRE_equalised=meds(binned(m[ok], g.BRE_eq.values[ok])),
            binned_BRE_truth=meds(binned(m[ok], g.BRE_true.values[ok])),
            median_abs_err_decay_eq_vs_truth=round(float(np.median(np.abs(g.decay_eq.values[ok] - g.decay_true.values[ok]))), 3),
            median_abs_err_log10BRE_eq_vs_truth=round(float(np.median(np.abs(np.log10(g.BRE_eq.values[ok] / g.BRE_true.values[ok])))), 3))

    # ---- compact tables
    os.makedirs(outdir, exist_ok=True)
    keep = ev.copy()
    keep['event'] = keep.event.str.slice(0, 15)
    keep = keep.drop(columns=[c for c in keep.columns if c.startswith('fc_k') or c in ('NT', 'fc2', 'depth_km', 'nsamp')])
    keep = keep.drop(columns=[c for c in keep.columns if c.startswith('T_eq') or c.startswith('T_samp') or c.endswith('fgnone')])
    keep.to_csv(os.path.join(outdir, 'events.csv.gz'), index=False, float_format='%.4g', compression='gzip')
    wide.to_csv(os.path.join(outdir, 'nulls.csv.gz'), index=False, float_format='%.4g', compression='gzip')
    vwide.to_csv(os.path.join(outdir, 'validation.csv.gz'), index=False, float_format='%.4g', compression='gzip')
    with open(os.path.join(outdir, 'summary.json'), 'w') as f:
        json.dump(S, f, indent=1)
    figure(S, os.path.join(outdir, 'trends.png'))
    return S


def figure(S, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.6))
    xs = PAPER_CENTRES + OFFSET

    def line(a, b, label, **kw):
        y = np.array([np.nan if v['median'] is None else v['median'] for v in b])
        a.plot(xs, y, label=label, **kw)

    def band(a, b, color):
        ok = [v['median'] is not None for v in b]
        a.fill_between(xs[ok], [v['lo'] for v in b if v['median'] is not None], [v['hi'] for v in b if v['median'] is not None],
                       color=color, alpha=0.25, lw=0)
    for col, (kb, pk, lab) in enumerate((('binned_decay', PAPER_DECAY, 'decay (binned median)'), ('binned_BRE', PAPER_BRE, 'BRE (binned median)'))):
        a = ax[0, col]
        band(a, S['baseline_trend'][kb], 'k')
        line(a, S['baseline_trend'][kb], 'SCARDEC, this work', color='k', marker='o', ms=4, lw=1.5)
        a.plot(xs, pk, 's', mfc='none', mec='0.4', ms=8, label='printed in the paper (Fig. 7)')
        line(a, S['null']['brune_fg0.9_s1'][kb], 'null: one Brune pulse at every magnitude', color='C1', lw=1.5)
        line(a, S['null']['multi_fg0.9_s1'][kb], 'null: 1+Poisson(1) Brune pulses', color='C2', lw=1.5)
        line(a, S['null']['lib7.5_fg0.9_s1'][kb], 'null: shapes of Mw>=7.5 events', color='C0', lw=1.5, ls='--')
        line(a, S['null']['brune_fgnone_s1'][kb], 'null: one Brune pulse, cut + sampling only', color='C1', lw=1, ls=':')
        a.set_ylabel(lab); a.set_title('catalogue view: data and magnitude-independent sources', fontsize=9)
        a = ax[1, col]
        for tag, c in (('eq2_fg0.9', 'C3'), ('eq3_fg0.9', 'C4'), ('eq6_fg0.9', 'C5'), ('eq12_fg0.9', 'C6'), ('eq20_fg0.9', 'C9')):
            kk = kb + '_after'
            band(a, S['equalised'][tag][kk], c)
            line(a, S['equalised'][tag][kk], 'equalised to T_ref = %s s (n=%d)' % (tag[2:].split('_')[0], S['equalised'][tag]['n']), color=c, marker='.', lw=1.2)
        line(a, S['baseline_trend'][kb], 'as catalogued', color='k', marker='o', ms=4, lw=1.5)
        a.set_ylabel(lab); a.set_title('every event shown at the same relative resolution', fontsize=9)
    for a in ax.flat:
        a.set_xlabel('SCARDEC Mw (the paper prints Mw - 0.63)'); a.grid(alpha=0.3)
    ax[0, 1].set_yscale('log'); ax[1, 1].set_yscale('log')
    ax[0, 0].legend(fontsize=7, frameon=False); ax[1, 0].legend(fontsize=7, frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=85)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
