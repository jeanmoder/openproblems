#!/usr/bin/env python3
"""Step 4: write result.json from summary.json, bandlimit.json and emulation_check.json.

Usage: python -I make_result.py outdir
"""
import os
import sys
import json


def tri(d, key='slope'):
    return [d[key], d['lo'], d['hi']]


def main(outdir):
    S = json.load(open(os.path.join(outdir, 'summary.json')))
    B = json.load(open(os.path.join(outdir, 'bandlimit.json')))
    R, E, N, V, T = S['reproduction'], S['equalised'], S['null'], S['validation'], S['taper']
    e2 = E['eq2_fg0.9']
    res = S['resolution_by_magnitude']
    numbers = {
        # reproduction
        'n_events_in_archive': R['n_all'], 'n_events_through_2021': R['n_through_2021'], 'paper_n_events': R['paper_n'],
        'median_decay_through_2021': R['median_decay_through_2021'], 'paper_median_decay': R['paper_median_decay'],
        'median_BRE_through_2021': R['median_BRE_through_2021'], 'paper_median_BRE': R['paper_median_BRE'],
        'n_decay_lt2_BRE_gt1': R['n_decay_lt2_BRE_gt1'], 'paper_n_decay_lt2_BRE_gt1': R['paper_n_decay_lt2_BRE_gt1'],
        'binned_median_decay_mine': [b['median'] for b in R['binned_decay_through_2021']], 'binned_median_decay_paper': R['paper_binned_decay'],
        'binned_median_BRE_mine': [b['median'] for b in R['binned_BRE_through_2021']], 'binned_median_BRE_paper': R['paper_binned_BRE'],
        'max_abs_diff_binned_decay': R['max_abs_diff_binned_decay'], 'abs_diff_binned_BRE': R['abs_diff_binned_BRE'],
        'magnitude_offset_window': S['magnitude_offset']['common_window'], 'scardec_Mw_range': R['Mw_range_archive'], 'paper_Mw_range': R['paper_Mw_range'],
        # baseline trend, all events, per unit of SCARDEC Mw (OLS over events, 95% bootstrap interval)
        'decay_slope_per_Mw': S['baseline_trend']['decay']['slope'], 'decay_slope_ci': tri(S['baseline_trend']['decay'])[1:],
        'log10BRE_slope_per_Mw': S['baseline_trend']['log10BRE']['slope'], 'log10BRE_slope_ci': tri(S['baseline_trend']['log10BRE'])[1:],
        'median_decay_Mw_lt6': S['observed']['median_decay_Mw_lt6'], 'median_decay_Mw_ge7p5': S['observed']['median_decay_Mw_ge7p5'],
        'median_BRE_Mw_lt6': S['observed']['median_BRE_Mw_lt6'], 'median_BRE_Mw_ge7p5': S['observed']['median_BRE_Mw_ge7p5'],
        'step_at_Mw7_decay': [S['step_at_Mw7']['decay'][k] for k in ('step', 'lo', 'hi')],
        'step_at_Mw7_log10BRE': [S['step_at_Mw7']['log10BRE'][k] for k in ('step', 'lo', 'hi')],
        'decay_coef_Mw_alone_and_with_samples_per_duration': [S['magnitude_or_duration']['decay']['Mw_only']['coef'], S['magnitude_or_duration']['decay']['both']['coef_Mw']] + S['magnitude_or_duration']['decay']['both']['coef_Mw_ci'],
        'decay_R2_Mw_only_samples_only_both': [S['magnitude_or_duration']['decay'][k]['R2'] for k in ('Mw_only', 'samples_only', 'both')],
        # (i) resolution
        'sampling_interval_s': S['sampling']['dt_values'],
        'samples_per_duration_median_lowest_bin': res[0]['samples_per_T_median'], 'samples_per_duration_median_highest_bin': res[-1]['samples_per_T_median'],
        'log10_samples_per_duration_slope_per_Mw': tri(S['resolution_slopes']['log10_samples_per_T']),
        'end_step_fraction_of_peak_p5_p50_p95': S['sampling']['end_step_percentiles_5_50_95'],
        'onset_step_fraction_of_peak_p5_p50_p95': S['sampling']['onset_step_percentiles_5_50_95'],
        'band_limit_steepest_falloff_Hz_by_duration_class': [c['f_steepest_Hz'] for c in B['classes']],
        'band_limit_minus3dB_Hz_long_classes': [c.get('f_minus3dB_Hz') for c in B['classes'] if 'f_minus3dB_Hz' in c],
        'corner_frequency_Hz_by_duration_class': [c['median_fcT_Hz'] for c in B['classes']],
        # direct test: the two cut ends replaced by ramps (10% of T at the end, 5% at the start)
        'taper_decay_surviving_fraction': [T['ramp_10_percent_of_T']['decay_surviving_fraction'][k] for k in ('ratio', 'lo', 'hi')],
        'taper_log10BRE_surviving_fraction': [T['ramp_10_percent_of_T']['log10BRE_surviving_fraction'][k] for k in ('ratio', 'lo', 'hi')],
        'taper_decay_surviving_fraction_ramp5_ramp20': [T['ramp_5_percent_of_T']['decay_surviving_fraction']['ratio'], T['ramp_20_percent_of_T']['decay_surviving_fraction']['ratio']],
        'n_Mw_ge7': T['ramp_10_percent_of_T']['n_Mw_ge_7'], 'n_Mw_ge7_decay_below_2_catalogue': T['ramp_10_percent_of_T']['n_decay_below_2_at_Mw_ge_7_catalogue'],
        'n_Mw_ge7_decay_below_2_after_ramps': T['ramp_10_percent_of_T']['n_decay_below_2_at_Mw_ge_7'],
        # (ii) equalisation to the relative resolution of a 2 s event (f_g = 0.9 Hz)
        'equalised_Tref2_n': e2['n'], 'equalised_Tref2_n_too_short': e2['n_excluded_too_short'],
        'equalised_Tref2_decay_slope_before': e2['decay_before']['slope'], 'equalised_Tref2_decay_slope_before_ci': tri(e2['decay_before'])[1:],
        'equalised_Tref2_decay_slope_after': e2['decay_after']['slope'], 'equalised_Tref2_decay_slope_after_ci': tri(e2['decay_after'])[1:],
        'equalised_Tref2_decay_surviving_fraction': tri(e2['decay_surviving_fraction'], 'ratio'),
        'equalised_Tref2_log10BRE_slope_before': e2['log10BRE_before']['slope'], 'equalised_Tref2_log10BRE_slope_before_ci': tri(e2['log10BRE_before'])[1:],
        'equalised_Tref2_log10BRE_slope_after': e2['log10BRE_after']['slope'], 'equalised_Tref2_log10BRE_slope_after_ci': tri(e2['log10BRE_after'])[1:],
        'equalised_Tref2_log10BRE_surviving_fraction': tri(e2['log10BRE_surviving_fraction'], 'ratio'),
        'equalised_Tref2_keeping_short_decay_surviving_fraction': tri(e2['keeping_short_events_unmodified']['decay_surviving_fraction'], 'ratio'),
        'equalised_Tref2_keeping_short_log10BRE_surviving_fraction': tri(e2['keeping_short_events_unmodified']['log10BRE_surviving_fraction'], 'ratio'),
        'equalised_decay_surviving_fraction_other_settings': {k: tri(E[k]['decay_surviving_fraction'], 'ratio') for k in E if k != 'eq2_fg0.9'},
        'equalised_log10BRE_surviving_fraction_other_settings': {k: tri(E[k]['log10BRE_surviving_fraction'], 'ratio') for k in E if k != 'eq2_fg0.9'},
        'equalised_n_other_settings': {k: E[k]['n'] for k in E if k != 'eq2_fg0.9'},
        # (iii) null models: fraction of the observed slope that processing alone produces
        'null_brune_decay_fraction': N['brune_fg0.9_s1']['decay_fraction_of_observed']['ratio'],
        'null_brune_decay_fraction_ci': tri(N['brune_fg0.9_s1']['decay_fraction_of_observed'], 'ratio')[1:],
        'null_brune_decay_max_abs_diff_binned_medians': N['brune_fg0.9_s1']['max_abs_diff_binned_decay_vs_observed'],
        'null_brune_log10BRE_fraction': N['brune_fg0.9_s1']['log10BRE_fraction_of_observed']['ratio'],
        'null_brune_log10BRE_fraction_ci': tri(N['brune_fg0.9_s1']['log10BRE_fraction_of_observed'], 'ratio')[1:],
        'null_multi_log10BRE_fraction_seed1': N['multi_fg0.9_s1']['log10BRE_fraction_of_observed']['ratio'],
        'null_decay_fraction_all': {k: tri(N[k]['decay_fraction_of_observed'], 'ratio') for k in N},
        'null_log10BRE_fraction_all': {k: tri(N[k]['log10BRE_fraction_of_observed'], 'ratio') for k in N},
        'null_decay_median_drop_ratio_all': {k: [N[k]['decay_dmed']['ratio'], N[k]['decay_dmed']['ratio_lo'], N[k]['decay_dmed']['ratio_hi']] for k in N},
        # known-truth tests (synthetic catalogues), slopes per Mw unit: as catalogued / equalised / truth at equal resolution
        'validation_decay_slopes': {k: [V[k]['decay_as_catalogued']['slope'], V[k]['decay_equalised']['slope'], V[k]['decay_truth_at_equal_resolution']['slope']] for k in V},
        'validation_log10BRE_slopes': {k: [V[k]['log10BRE_as_catalogued']['slope'], V[k]['log10BRE_equalised']['slope'], V[k]['log10BRE_truth_at_equal_resolution']['slope']] for k in V},
    }
    f = numbers
    headline = (
        'The two SCARDEC trends reproduce to the printed precision (median decay 2.07 to 1.54 and median BRE 0.75 to 3.1 across the paper\'s '
        'magnitude bins), but they are what the catalogue\'s fixed resolution does to sources that do not change with magnitude: every function '
        'stops abruptly at about 8%% of its peak, is band-limited near 0.8-1 Hz and is sampled at 14.2 Hz whatever its duration. '
        'Replacing only the cut ends by smooth ramps removes %.0f%% of the decay trend; showing every event at the same relative resolution leaves '
        '%.0f%% (95%% interval %.0f%% to %.0f%%) of the decay slope and %.0f%% (%.0f%% to %.0f%%) of the log BRE slope, that is nothing; '
        'identical Brune pulses passed through catalogue-like processing give %.0f%% of the decay slope and %.0f%% of the BRE slope. '
        'Whether a real trend lies underneath cannot be read from these functions: a synthetic catalogue with a real fall-off trend gives the same measured decay trend as one without.'
        % (100 * (1 - f['taper_decay_surviving_fraction'][0]),
           100 * f['equalised_Tref2_decay_surviving_fraction'][0], 100 * f['equalised_Tref2_decay_surviving_fraction'][1], 100 * f['equalised_Tref2_decay_surviving_fraction'][2],
           100 * f['equalised_Tref2_log10BRE_surviving_fraction'][0], 100 * f['equalised_Tref2_log10BRE_surviving_fraction'][1], 100 * f['equalised_Tref2_log10BRE_surviving_fraction'][2],
           100 * f['null_brune_decay_fraction'], 100 * f['null_brune_log10BRE_fraction']))
    out = {
        'pid': 440171773507,
        'status': 'partly solved',
        'headline': headline,
        'numbers': numbers,
        'sources': [
            'Neely, Park & Baltay (2024), BSSA, doi:10.1785/0120240022; full text read from the NSF Public Access Repository copy https://par.nsf.gov/servlets/purl/10542071',
            'SCARDEC source time function database, https://scardec.projects.sismo.ipgp.fr/sourcefunction_archive_all.tar.bz2 (31,859,337 bytes, 4364 events 1992-2024, downloaded 2026-11-27, sha256 595bf8471dfa5ac7386e62447690e4709c403ca90f878c587adb51cd087f0a5c)',
            'Vallee & Douet (2016), PEPI, doi:10.1016/j.pepi.2016.05.012; read from https://scardec.projects.sismo.ipgp.fr/Vallee_Douet_SCARDECdatabase_PEPI2016.pdf',
            'OpenAlex list of works citing the source paper, https://api.openalex.org/works?filter=cites:W4401717735 (17 works, titles and abstracts read)',
            'Liu, Huang & Ritsema (2023), BSSA, doi:10.1785/0120220192 (abstract only, through OpenAlex)',
        ],
        'limits': [
            'One catalogue (SCARDEC optimal functions, teleseismic P waves). No independent set of moment-rate functions was analysed; the USGS finite-fault cross-check in the triage plan was not done.',
            'The catalogue band limit is emulated by a Gaussian low-pass at 0.9 Hz (0.6 and 1.3 Hz as alternatives), estimated from the stacked spectra; SCARDEC does not publish the effective bandwidth of each function. The cut-step result (the ramp test) and the measured resolution do not depend on this emulation; the equalisation and the smoothed null models do.',
            'The definitions are the paper\'s, in my implementation; the choices the paper leaves open were fixed by its own four worked examples (20 printed values reproduced). The authors\' code was not available.',
            'The paper prints magnitudes about 0.63 lower than the Mw in the SCARDEC files; all magnitudes here are SCARDEC Mw.',
            'The tests show that resolution is sufficient to produce the trends and that nothing survives at equal resolution. They do not show that small earthquakes are as complex as large ones: in the synthetic tests the decay measured at the resolution of a 2-3 s event is blind to a real change of fall-off exponent from 2.4 to 1.6, and the equalised BRE keeps only about a tenth of a real trend in the number of sub-events.',
            'Equalising at finer relative resolution is possible only for long events (T >= 12 s, n = 935; T >= 20 s, n = 345); there 27% and 51% of an already weaker decay slope remains, in subsets selected on duration.',
            'Not reviewed by a seismologist.',
        ],
    }
    json.dump(out, open(os.path.join(outdir, 'result.json'), 'w'), indent=1)
    print(headline)


if __name__ == '__main__':
    main(sys.argv[1])
