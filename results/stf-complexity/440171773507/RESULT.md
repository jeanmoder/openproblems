# Is the magnitude trend of "decay" and "BRE" in SCARDEC source time functions real?

Produced by an AI agent on 2026-11-27. Not reviewed by a seismologist.

## Problem

**Sentence in the map (verbatim):** "Both the decay and BRE parameters vary systematically with magnitude, but whether this magnitude-complexity relationship is real remains unresolved."

**Paper:** J. S. Neely, S. Park, A. Baltay, "The Impact of Source Time Function Complexity on Stress-Drop Estimates", Bull. Seismol. Soc. Am. (2024), doi:10.1785/0120240022 (OpenAlex W4401717735). The journal copy is closed; the full text was read from the open deposit in the NSF Public Access Repository, https://par.nsf.gov/servlets/purl/10542071.

**Statement as recovered from the source.** The abstract ends with the sentence above (printed with a dash: "magnitude–complexity relationship"). The body says (section "Real versus apparent source complexity"): "It is possible that the observed decay (and BRE) changes with magnitude are in fact real. [...] However, the relatively low sampling rate of the STFs (~14 Hz) and the use of teleseismic data, which lack high-frequency information, may not be able to resolve the complexities in smaller earthquakes [...] These magnitude patterns may also arise from the different processing approaches SCARDEC applies depending on the earthquake's magnitude (Vallée and Douet, 2016)." The conclusions end: "Whether this decay-magnitude trend reflects real variations or limitations of the SCARDEC data analyzed remains unresolved."

**Definitions, from the paper** (equations checked on the typeset pages, not only in the text layer):

- Data: the *optimal* source time function (STF) of each SCARDEC event.
- Duration T: "the time between the first and last point of the STF that exceeds 10% of the peak moment rate."
- Brune pulse (eq. 1): STF(t) = M0 (2π/T)² (t − t0) exp(−(2π/T)(t − t0)) H(t − t0).
- Spectral model (eq. 2): Ω(f) = M0 / (1 + (f/fc)^n).
- Spectrum: "We pad the STF with zeros to five times its length [...] perform a fast Fourier transform [...] resample the spectrum every 0.025 log10 units of frequency"; the fit runs from the lowest frequency of the padded series to the Nyquist frequency (~7 Hz); "We fix the seismic moment to the long-period amplitude of the spectra".
- **Decay**: "finding both the fc and n that best fit the spectral model in equation (2), in which decay is the best-fitting n value."
- **BRE** (eq. 4): BRE = ∫ (d STF/dt)² dt / ∫ (d Brune/dt)² dt, both integrals over the whole STF record, the Brune pulse having "the same seismic moment and duration".
- "c = 0.77 [...] to ensure that the measured rupture duration using the 10% threshold criteria corresponds to the estimated corner frequency for a Brune source (i.e., c × T⁻¹ = fc)."

**Choices the paper does not spell out, and how they were fixed.** The paper's Fig. 4 prints T, two corner frequencies, decay and BRE for four named events. The following choices return all 20 printed values to the printed precision:
- the fit is least squares on log10 amplitude (the paper describes the usual fit of eq. 2 as made "in log–log space");
- the Brune reference is the pulse whose own 10% duration equals T, that is, corner frequency 0.772/T. Putting T directly into eq. 1 (corner 1/T) gives BRE about 2.2 times smaller (1.56 instead of the printed 3.4 for one event), so the examples exclude it;
- the reference has the area of the STF as its moment (the catalogue M0 gives 3.20 instead of the printed 3.7 for one event) and is sampled on the STF's own time axis from the first sample above 10% of the peak (the closed-form energy of the pulse gives 3.46 for the same event);
- derivatives are central differences, `numpy.gradient` (forward differences give 3.57 for that event).

The examples do not discriminate linear from logarithmic interpolation when the spectrum is resampled (both give the printed values; linear is used), and the starting point of the reference pulse was not varied.

## Status

**evidence added**

*Changed after a second reading on 27 November 2026.* This was first filed as "partly solved", with a headline
saying the trends are what fixed resolution does to sources that do not change with magnitude and that nothing of
them survives equalisation. A separate AI agent acting as referee reproduced the numbers with its own code and
then showed that the equal-resolution test is blind: applied to synthetic sources with a real trend, it erases
75 to 100% of that trend too. So the evidence supports "these trends cannot be told apart from a resolution effect
with these functions", not "these trends are a resolution effect". The headline, section 7 and section 8 are
reworded below; the measurements are unchanged.

## Result

**Headline.** The two SCARDEC trends reproduce to the printed precision. Truncation, a band limit near 1 Hz and fixed sampling reproduce the decay–magnitude trend whatever the sources are, and at least 40% of the BRE trend likewise: every optimal function stops abruptly at about 8% of its peak, is band-limited near 0.8–1 Hz and is sampled at 14.2 Hz whatever its duration. Replacing only the cut ends by smooth ramps removes 53% of the decay trend; identical Brune pulses passed through catalogue-like processing reproduce the catalogue's binned median decays within 0.05. When every event is shown at the same relative resolution no positive trend remains (−16% of the decay slope, 95% interval −21% to −11%; −22% of the log BRE slope, −34% to −13%), but that treatment also erases 75 to 100% of a real trend in synthetic tests, so it cannot decide the question. These functions cannot show whether source complexity changes with magnitude.

All magnitudes below are the Mw in the SCARDEC files. Slopes are ordinary least squares over events, per unit of Mw, with 95% percentile bootstrap intervals (2000 resamples of events). "log BRE" is log10.

### 1. Reproduction

SCARDEC archive downloaded 2026-11-27: 4364 events, 1992–2024, 31.9 MB. The paper used 3951 events, 1992–2021; the archive now has 3957 in those years.

| quantity (events through 2021) | this work | paper |
|---|---|---|
| median decay | 1.935 (1.929–1.943) | 1.94 (1.93–1.95) |
| median BRE | 0.960 (0.921–1.000) | 0.97 (0.93–1.01) |
| range of decay | 1.22–3.35 | 1.2–3.4 |
| range of BRE | 0.32–150.4 | 0.3–152 |
| events with decay < 2 and BRE > 1 | 1395 | 1398 |
| log10 stress drop, time domain: mean, s.d. | 0.022, 0.808 | 0.02, 0.81 |
| log10 stress drop, frequency domain: mean, s.d. | −0.058, 0.524 | −0.06, 0.52 |
| correlation of the two stress drops | 0.745 | 0.74 |

Binned medians, the paper's eleven 0.25-wide bins (its Fig. 7b, d):

| paper's bin centre | 5.25 | 5.5 | 5.75 | 6.0 | 6.25 | 6.5 | 6.75 | 7.0 | 7.25 | 7.5 | 7.75 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SCARDEC Mw of the centre | 5.88 | 6.13 | 6.38 | 6.63 | 6.88 | 7.13 | 7.38 | 7.63 | 7.88 | 8.13 | 8.38 |
| events | 983 | 1031 | 767 | 439 | 292 | 150 | 79 | 57 | 34 | 13 | 8 |
| decay, this work | 2.07 | 1.97 | 1.91 | 1.84 | 1.80 | 1.76 | 1.70 | 1.69 | 1.62 | 1.58 | 1.54 |
| decay, paper | 2.1 | 2.0 | 1.9 | 1.8 | 1.8 | 1.8 | 1.7 | 1.7 | 1.6 | 1.6 | 1.5 |
| BRE, this work | 0.75 | 0.94 | 0.99 | 1.09 | 1.14 | 1.22 | 1.25 | 1.64 | 2.80 | 2.44 | 3.08 |
| BRE, paper | 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.2 | 1.3 | 1.6 | 3.3 | 2.4 | 3.1 |

Largest difference: 0.04 for decay; 0.06 for BRE except the bin printed 3.3, where I get 2.80 (bootstrap interval 2.09–8.15, 34 events).

The four events of the paper's Fig. 4 (mine / printed):

| event | T (s) | fc, n = 2 (Hz) | fc, n free (Hz) | decay | BRE |
|---|---|---|---|---|---|
| 2016-10-27 Northern Molucca Sea | 3.09 / 3.1 | 0.168 / 0.17 | 0.219 / 0.22 | 2.30 / 2.3 | 0.72 / 0.7 |
| 1997-06-25 Western Honshu | 4.85 / 4.9 | 0.155 / 0.16 | 0.208 / 0.21 | 2.31 / 2.3 | 3.72 / 3.7 |
| 2016-12-14 Mariana Islands | 6.12 / 6.1 | 0.117 / 0.12 | 0.090 / 0.09 | 1.78 / 1.8 | 0.72 / 0.7 |
| 1996-03-28 Aleutian (Fox) Islands | 9.98 / 10.0 | 0.101 / 0.10 | 0.082 / 0.08 | 1.83 / 1.8 | 3.36 / 3.4 |

**The paper's magnitude axis is shifted.** The paper gives the catalogue range as Mw 4.9–8.4 and labels the four events Mw 5.1, 5.2, 5.4, 5.2. The SCARDEC files give 5.525–9.026 for the range and 5.761, 5.798, 5.997, 5.862 for the four events. One constant offset between 0.612 and 0.647 satisfies all six. The bins above match the paper only with this offset (0.633 used); there is no event below Mw 5.5 in the archive. The stress drops in the paper's Fig. 4 agree with the SCARDEC moments, so the moments are right and only the printed magnitude is low. I cannot tell why; 0.633 is what Mw = (2/3) log10 M0 − 6.7 would give instead of − 6.07, which is a guess.

**Baseline trend, all 4364 events:** decay −0.274 (−0.285, −0.263) per magnitude unit; log BRE +0.224 (0.193, 0.257). Median decay 2.087 for Mw < 6 (1143 events) and 1.641 for Mw ≥ 7.5 (125 events); median BRE 0.741 and 2.230.

### 2. (i) Resolution as a function of magnitude

Sampling interval: 0.0703125 s for the 3395 events of 1992–2017, 0.0704346 s for the 969 events of 2018–2024 (Nyquist 7.1 Hz).

| Mw | events | median T (s) | samples per T: 5%, median, 95% | Nyquist / corner | cycles of 0.9 Hz per T | last sample / peak |
|---|---|---|---|---|---|---|
| 5.50–5.75 | 96 | 3.1 | 18, 44, 116 | 28 | 2.8 | 8.4% |
| 5.75–6.00 | 1047 | 4.2 | 19, 60, 159 | 39 | 3.8 | 8.2% |
| 6.00–6.25 | 1169 | 5.8 | 27, 83, 202 | 54 | 5.3 | 8.1% |
| 6.25–6.50 | 850 | 7.3 | 36, 104, 301 | 67 | 6.6 | 7.8% |
| 6.50–6.75 | 486 | 9.5 | 51, 135, 429 | 87 | 8.5 | 7.4% |
| 6.75–7.00 | 329 | 11.9 | 65, 169, 573 | 109 | 10.7 | 7.6% |
| 7.00–7.25 | 176 | 13.8 | 83, 196, 600 | 127 | 12.4 | 7.3% |
| 7.25–7.50 | 86 | 16.8 | 134, 239, 1037 | 154 | 15.1 | 7.3% |
| 7.50–7.75 | 65 | 22.7 | 145, 322, 811 | 209 | 20.4 | 7.0% |
| 7.75–8.00 | 34 | 47.9 | 260, 681, 1471 | 441 | 43.1 | 7.0% |
| 8.00–8.25 | 15 | 52.3 | 287, 744, 1651 | 482 | 47.1 | 6.9% |
| 8.25–8.50 | 8 | 81.1 | 465, 1154, 1597 | 747 | 73.0 | 6.8% |

("Corner" is 0.772/T.) The number of samples per duration grows by a factor 10^0.472 (0.455–0.489) ≈ 3 per magnitude unit, 26-fold from the first to the last row.

**Cut ends.** Every optimal function starts and stops with a one-sample step. The last non-zero sample is 7.8% of the peak (5th–95th percentile 6.7%–12.0%); the first is 2.8% (2.0%–5.0%). This is the documented truncation (Vallée & Douet 2016, flowchart: "Each good P-wave ASTF is cut when it approaches zero in the vicinity of the average duration"). The step is somewhat smaller for larger events (median 8.4% at Mw 5.5–5.75, 6.8% at Mw 8.25–8.5).

**Band limit.** Spectra stacked by duration (median of log amplitude, `bandlimit.png`):

| T (s) | events | median corner (Hz) | steepest fall-off of the stack at (Hz) | 3 dB below the 0.12–0.5 Hz power law at (Hz) |
|---|---|---|---|---|
| 1–2.5 | 448 | 0.406 | 1.15 | – |
| 2.5–4 | 631 | 0.239 | 0.79 | – |
| 4–6 | 771 | 0.157 | 1.00 | – |
| 6–9 | 898 | 0.105 | 1.00 | – |
| 9–14 | 911 | 0.071 | 0.95 | 0.83 |
| 14–22 | 391 | 0.047 | 0.91 | 0.69 |
| 22–40 | 192 | 0.028 | 1.00 | 0.83 |
| ≥ 40 | 100 | 0.014 | 0.52 | 0.50 |

The corner frequency changes 29-fold across the classes; the steepest fall-off stays between 0.79 and 1.15 Hz in seven of the eight (0.52 Hz for the longest). A break at the same absolute frequency for events of every size is a property of the data and the deconvolution, not of the sources. Above about 2 Hz the stacked spectra flatten, as the 1/f spectrum of a cut step would make them (section 3a tests the steps directly). In the time domain, the fastest rise of a function (peak divided by steepest interior slope) is never shorter than 0.30 s (1st percentile 0.38 s); its median is 23% of the duration at Mw 5.5–6 and 8.5% at Mw ≥ 8.

So a Mw 5.8 event is described by about 4 resolvable cycles and 60 samples, a Mw 8.3 event by about 70 cycles and 1150 samples, and both carry the same relative cut step, which the fixed 7.1 Hz fitting band sees very differently.

### 3. Three tests on the catalogue functions that use no emulation

**(a) Remove the cut steps, change nothing else.** Each end is continued to zero with a cos² ramp (10% of T at the end, 5% at the start).

| | decay slope | part of the catalogue slope left | log BRE slope | part left |
|---|---|---|---|---|
| catalogue | −0.274 (−0.285, −0.263) | 1 | +0.224 (0.193, 0.257) | 1 |
| ramps 10% / 5% of T | −0.128 (−0.143, −0.114) | 0.47 (0.42–0.51) | +0.211 (0.178, 0.243) | 0.94 (0.93–0.95) |
| ramps 5% / 2.5% | −0.137 | 0.50 (0.46–0.54) | +0.212 | 0.95 |
| ramps 20% / 10% | −0.126 | 0.46 (0.41–0.51) | +0.208 | 0.93 |

Binned median decay with the 10% ramps: 2.38, 2.29, 2.27, 2.24, 2.22, 2.19, 2.20, 2.16, 2.15, 2.16, 2.12. Of the 387 events with Mw ≥ 7, 381 have decay < 2 in the catalogue and 53 with ramps. The paper's observation that large earthquakes have decay below 2 is largely produced by the truncation step: a step has a 1/f spectrum, and the fit band, fixed at 7.1 Hz, reaches hundreds of corner frequencies for a long event.

**(b) Magnitude or duration?** Regressing decay on Mw alone gives −0.274 (R² 0.276); on log10(samples per duration) alone, −0.561 per decade (R² 0.648); on both, the magnitude coefficient is −0.016 (−0.027, −0.005) and R² stays 0.648. At a fixed number of samples per duration, decay does not depend on magnitude. (This shows that duration, not magnitude, is the controlling variable; by itself it does not separate a resolution effect from a physical dependence on rupture duration. Tests (a) and (c) and sections 4 to 6 address that.)

**(c) Same relative band, inside the resolved band.** Decay refitted on f ≤ κ × corner frequency, keeping only events for which that band stays below 0.7 Hz:

| κ | events | slope of band-limited decay | slope of catalogue decay, same events |
|---|---|---|---|
| 3 | 3532 | +0.111 (0.053, 0.169) | −0.182 |
| 5 | 2677 | +0.109 (0.061, 0.159) | −0.151 |
| 10 | 1113 | +0.189 (0.139, 0.239) | −0.122 |
| 20 | 290 | +0.227 (0.166, 0.290) | −0.122 |

No decrease with magnitude; the sign is reversed. Caution: the condition keeps only long events at small magnitudes, which may by itself tilt these slopes upward.

No jump at Mw 7, where SCARDEC changes its processing branch: step +0.012 (−0.021, 0.047) in decay and −0.039 (−0.180, 0.091) in log BRE (1077 events, 6.5 ≤ Mw < 7.5). There is no sign that the two branches cause the trend.

### 4. (ii) Equalisation

Sampling only: each function is resampled to K samples per duration after a Gaussian low-pass at 0.35 of the new sampling rate, with no re-cut. Full: each function is time-compressed to a common reference duration T_ref, smoothed so that the total Gaussian low-pass exp(−(f/f_g)²/2) is the same in the compressed time for all events (the catalogue's own smoothing is assumed to be that Gaussian at f_g in real time, and only the missing part is applied), re-cut at its own relative step heights, and resampled at the catalogue interval. Both parameters are then measured with the unchanged code. Events shorter than T_ref cannot be equalised and are left out.

| treatment | events | decay slope before | after | part left | log BRE slope before | after | part left |
|---|---|---|---|---|---|---|---|
| sampling only, 26 per T | 4146 | −0.231 | −0.320 | 1.39 (1.28, 1.49) | +0.189 | +0.046 | 0.24 (0.14, 0.32) |
| sampling only, 43 per T | 3691 | −0.193 | −0.239 | 1.24 (1.14, 1.34) | +0.126 | +0.030 | 0.24 (0.03, 0.36) |
| **full, T_ref 2 s, f_g 0.9 Hz** | 4093 | −0.223 (−0.232, −0.214) | **+0.036 (0.026, 0.046)** | **−0.16 (−0.21, −0.11)** | +0.181 (0.148, 0.214) | **−0.040 (−0.053, −0.027)** | **−0.22 (−0.34, −0.13)** |
| same, the 271 shorter events kept untouched | 4364 | −0.274 | +0.007 (−0.004, 0.018) | −0.02 (−0.07, 0.01) | +0.224 | −0.020 (−0.031, −0.007) | −0.09 (−0.16, −0.03) |
| full, T_ref 2 s, f_g 0.6 Hz | 4093 | −0.223 | +0.017 (0.010, 0.025) | −0.08 (−0.11, −0.04) | +0.181 | −0.040 (−0.049, −0.032) | −0.22 (−0.32, −0.15) |
| full, T_ref 2 s, f_g 1.3 Hz | 4093 | −0.223 | +0.029 (0.017, 0.042) | −0.13 (−0.19, −0.08) | +0.181 | −0.026 (−0.043, −0.010) | −0.15 (−0.28, −0.05) |
| full, T_ref 3 s, f_g 0.9 Hz | 3691 | −0.193 | +0.019 (0.009, 0.029) | −0.10 (−0.15, −0.05) | +0.126 | −0.065 (−0.082, −0.047) | −0.51 (−0.86, −0.30) |
| full, T_ref 4 s | 3263 | −0.170 | +0.003 (−0.006, 0.012) | −0.01 (−0.07, 0.04) | +0.065 | −0.100 | – |
| full, T_ref 6 s | 2492 | −0.148 | −0.004 (−0.015, 0.007) | 0.02 (−0.05, 0.10) | −0.027 | −0.159 | – |
| full, T_ref 12 s | 935 | −0.119 (−0.131, −0.105) | −0.032 (−0.047, −0.016) | 0.27 (0.15, 0.37) | −0.305 | −0.384 | – |
| full, T_ref 20 s | 345 | −0.138 (−0.158, −0.119) | −0.070 (−0.089, −0.052) | 0.51 (0.41, 0.61) | −0.542 | −0.605 | – |

Binned medians after the full equalisation at T_ref = 2 s: decay 2.25, 2.26, 2.27, 2.29, 2.28, 2.27, 2.29, 2.30, 2.31, 2.28, 2.24; BRE 0.59, 0.58, 0.56, 0.56, 0.54, 0.53, 0.51, 0.51, 0.56, 0.52, 0.45 (`trends.png`, lower panels).

Reading:
- Equal sampling alone does not remove the decay trend (it grows), and removes three quarters of the BRE trend. The limiting quantity is the band limit, not the sampling rate.
- With the band limit also made equal in relative terms, neither trend remains; both residual slopes have the opposite sign and are a tenth to a fifth of the original size. The same treatment applied to a synthetic catalogue with no trend at all leaves +0.048 for decay and −0.001 for log BRE (section 6), so the observed +0.036 and −0.040 are what "no trend" looks like for decay and slightly below it for BRE.
- At finer relative resolution only long events can be compared (T ≥ 12 s, T ≥ 20 s). There 27% and 51% of an already weaker decay slope remains (−0.03 and −0.07 per magnitude unit). These subsets are selected on duration, which is tied to both parameters (their small-magnitude events have median equalised BRE of 7 to 21, their large ones about 1.4 to 3), so the BRE columns of the last four rows mean nothing and the decay columns should be read with that in mind.

### 5. (iii) Null models: sources that do not depend on magnitude

Each catalogue event keeps its magnitude, duration, record length and step heights, and its function is replaced by a synthetic one: scaled to the event's duration, low-passed with the Gaussian at f_g, sampled at the catalogue interval, cut at the event's own step heights, measured with the unchanged code. In the two "shapes of large events" models every event below the threshold magnitude receives the function of a randomly chosen event at or above it (and at least as long), and the events at or above the threshold keep their own.

| source at every magnitude | band limit | decay slope / observed | log BRE slope / observed |
|---|---|---|---|
| one Brune pulse | none (cut and sampling only) | 0.46 (0.44–0.48) | 0.22 (0.20–0.25) |
| one Brune pulse | 0.9 Hz | **0.76 (0.74–0.78)** | **0.43 (0.39–0.49)** |
| 1 + Poisson(1) Brune pulses, two realisations | 0.9 Hz | 0.72 (0.70–0.75), 0.71 (0.69–0.74) | 0.72 (0.60–0.85), 0.77 (0.64–0.91) |
| same | 0.6 Hz | 0.60 (0.58–0.63) | 0.87 (0.74–1.01) |
| same | 1.3 Hz | 0.78 (0.75–0.80) | 0.59 (0.48–0.71) |
| same | none | 0.13 (0.10–0.17) | 0.28 (0.17–0.39) |
| shapes of the Mw ≥ 7.5 events, two realisations | 0.9 Hz | 0.72 (0.70–0.74), 0.74 (0.72–0.76) | 1.26 (1.13–1.43), 1.27 (1.14–1.44) |
| shapes of the Mw ≥ 7 events, two realisations | 0.9 Hz | 0.71 (0.69–0.73), 0.71 (0.69–0.73) | 1.20 (1.09–1.32), 1.20 (1.09–1.31) |
| same | 0.6 Hz | 0.63 (0.60–0.65) | 1.37 (1.26–1.51) |
| same | 1.3 Hz | 0.71 (0.68–0.73) | 1.03 (0.93–1.14) |

Binned median decay, identical Brune pulses at 0.9 Hz against the catalogue:

| | 5.88 | 6.13 | 6.38 | 6.63 | 6.88 | 7.13 | 7.38 | 7.63 | 7.88 | 8.13 | 8.38 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| catalogue | 2.07 | 1.97 | 1.92 | 1.85 | 1.80 | 1.76 | 1.71 | 1.69 | 1.62 | 1.57 | 1.54 |
| identical Brune pulses | 2.05 | 1.97 | 1.93 | 1.87 | 1.83 | 1.80 | 1.76 | 1.72 | 1.62 | 1.61 | 1.57 |
| catalogue BRE | 0.75 | 0.94 | 0.97 | 1.09 | 1.14 | 1.22 | 1.25 | 1.56 | 2.80 | 2.69 | 3.08 |
| identical Brune pulses, BRE | 0.81 | 0.88 | 0.92 | 0.97 | 1.00 | 1.03 | 1.07 | 1.10 | 1.26 | 1.33 | 1.38 |

Reading:
- **Decay.** A source that is by definition "decay 2, BRE 1" at every magnitude reproduces the catalogue's binned median decays to within 0.053, and 76% of the per-event regression slope (60–78% over all the smoothed settings tried; 0.89 (0.82–0.94) of the drop in medians between Mw < 6 and Mw ≥ 7.5). By duration class its median follows the catalogue's within 0.04 for every class above 2 s (2.19 against 2.22 at 2–3 s, 1.99 against 1.98 at 4.5–7 s, 1.77 against 1.77 at 12–25 s, 1.63 against 1.67 above 25 s). What it does not reproduce is the 271 events shorter than 2 s (catalogue median 2.47, null 2.32) and the wider spread at small magnitudes (90th percentile of the first bin 2.48 against 2.32).
- **BRE.** The fraction depends on what the sources are assumed to be: 43% for single Brune pulses, 72–77% for a multi-pulse population that is the same at every magnitude, and more than 100% if small events had the shapes of the large ones. The catalogue's BRE trend is therefore compatible with no real change at all, but, unlike decay, the large-event values (medians 2.7–3.1 in the three highest bins against 1.3–1.4 for a single Brune pulse) do carry information about the large events' real sub-structure.
- The emulated processing matches the real stacked spectra of Mw < 6 events within 0.10 log units from 0.2 to 7 Hz for Brune pulses at 0.9 Hz and within 0.15–0.17 for large-event shapes at 0.9 and 0.6 Hz; without smoothing the mismatch is 0.68 (`emulation_check.png`).

### 6. What the tests can and cannot detect (known-truth catalogues)

Synthetic catalogues with the real catalogue's magnitudes, durations and step heights were processed like the catalogue, then equalised like the real data. Slopes per magnitude unit:

| built-in truth | decay: catalogue view | equalised (T_ref 2 s) | truth at equal resolution | log BRE: catalogue view | equalised | truth |
|---|---|---|---|---|---|---|
| no trend (1 + Poisson(1) Brune pulses) | −0.174 | +0.048 | +0.053 | +0.120 | −0.001 | −0.009 |
| real trend in the number of pulses (mean 1.25 at Mw 5.5, rising by 1 per magnitude unit) | −0.178 | +0.040 | +0.037 | +0.222 | +0.019 | +0.013 |
| real trend in spectral fall-off (exponent 2.4 at Mw 5.5 to 1.6 at Mw 8.5, single pulses) | −0.166 | +0.057 | +0.061 | +0.144 | +0.026 | +0.022 |

- The equalisation is self-consistent: it removes trends that are artefacts and returns the value measured at equal resolution within 0.01 (within 0.014 in the same test at T_ref = 3 s). That is not the same as recovering a real trend; the next two points show it does not.
- **The decay measurement is blind.** A real change of fall-off exponent of about the observed size changes the catalogue-view slope from −0.174 to −0.166 and the equalised slope from +0.048 to +0.057: nothing. In the catalogue view the fitted n is set by the smoothing for short events and by the cut step for long ones. So the vanishing of the decay trend after equalisation does not show that there is no real trend; it shows that neither view of these functions can see one. (Without cut and smoothing the same code does return the built-in exponent: 1.64, 2.04, 2.36 for 1.6, 2.0, 2.4 at T = 100 s.)
- **The BRE measurement keeps a little.** A real trend in the number of pulses nearly doubles the catalogue-view slope (+0.120 to +0.222) and moves the equalised slope from −0.001 to +0.019. The observed equalised slope, −0.040 (−0.053, −0.027), or −0.020 (−0.031, −0.007) with the short events kept, is below both. A trend of that kind and size is not supported; smaller or different ones are not excluded.

### 7. How much of the observed trend survives

- **Decay:** no positive trend survives a treatment that would also erase a real one. Equalisation leaves −16% (−21%, −11%) of the slope, −8% and −13% for the other two band limits, −2% (−7%, +1%) if the shortest events are kept. Magnitude-independent sources produce 71–76% of the slope with the central band limit (60–78% over the three band limits, 13–46% with no band limit at all) and, for identical Brune pulses, the binned medians within 0.05. About half of the trend (53%, interval 49–58%) is removed by the ramp test, which involves no emulation. Among long events at finer resolution, 27% (15–37%) and 51% (41–61%) of a weaker slope remains, in duration-selected subsets.
- **BRE:** the equalised slope is −0.040, that is −22% (−34%, −13%) of the original; −9% (−16%, −3%) with the shortest events kept. In the referee's synthetic test a real pulse-count trend of the observed size kept 11% after the same treatment. Processing alone produces 43% (39–49%) to more than 100% of the slope, depending on the assumed sources.

### 8. What this does and does not settle

What it settles, subject to review, for this catalogue and these two parameters as the paper defines them:
- The magnitude trends are not, by themselves, evidence of a magnitude–complexity relationship. The same trends follow from (1) truncation steps of nearly fixed relative height, (2) a band limit fixed near 0.8–1 Hz, (3) a sampling interval and a fitting band fixed in absolute terms, applied to events whose durations span 0.7 to 143 s.
- For most large events the fitted decay is set by the cut: with the cut ends replaced by ramps, 334 of the 387 events with Mw ≥ 7 are at or above 2. In the band these functions do resolve (three times the corner frequency up to 0.4 Hz; 1,514 events of 8 s or longer) the referee found that 67% of real spectra still fall off more slowly than f⁻², with a median exponent of 1.3 to 1.7, against 6% for the Brune null: long events do differ from a single smooth pulse, whatever their trend with magnitude.
- There is no step at Mw 7, where SCARDEC changes its processing branch.

What it does not settle:
- Whether real source complexity depends on magnitude. The decay of these functions cannot answer it at all; their BRE can answer it only weakly. Published counts of sub-events that grow with magnitude (Danré et al. 2019) rest on functions with the same limits, and one study that resampled every function to the same number of points found no clear relation (Yin et al. 2021); see "Prior and related work".
- The exact share attributable to the band limit, which rests on an emulated filter.

What would finish the question:
1. From the SCARDEC group: the effective bandwidth of each deconvolution, or the apparent functions before truncation, to replace the emulated Gaussian and the ramp.
2. The same code and equalisation on an independent set of moment-rate functions with more bandwidth relative to the corner frequency for Mw 5.5–6.5 events (for example empirical-Green's-function functions from dense regional networks), and on finite-fault functions for Mw > 7.
3. Scale-free definitions: ends tapered, decay fitted on a band defined as a multiple of the corner frequency and lying inside the resolved band, BRE computed on the same relative band.
4. The authors' code, to confirm my implementation beyond the 20 printed values.

## How it was checked

- `verify.py` (3 s, 56 checks, exits non-zero on failure):
  - Part A: an independent implementation of the two parameters, written inside `verify.py` with a different fitting routine (`scipy.optimize.curve_fit` instead of bounded `least_squares`) and hand-written central differences, returns the 20 values printed in the paper's Fig. 4 from the four SCARDEC functions stored in `fig4_examples.json`.
  - Part B: one analytic Brune pulse, cut, smoothed (by time-domain convolution; the main code filters in the frequency domain) and sampled like the catalogue at T = 3 to 100 s. Ideal pulse: decay 2.09 to 2.02; BRE 0.85 at 3 s rising to 1.00 at 100 s (the 10% duration is counted in whole samples: 1.7 samples short at T = 3 s, which alone gives (2.883/3)³ = 0.89). Cut only: decay 2.01 to 1.52, BRE 0.93 to 1.65. Cut and 0.9 Hz: decay 2.16 to 1.52, BRE 0.73 to 1.65.
  - Part C: every headline number is recomputed from the cached per-event tables with `numpy.polyfit`, a fresh bootstrap (different seed) and Theil–Sen slopes, and compared with `result.json`.
- Running the degradation with no change of duration returns the identical series for 4301 of the 4364 events. The other 63 (54 of them have more than the usual 17 leading zeros in the file, so their record length changes) change by a median of 0.008 in decay (largest 0.26) and at most 6 × 10⁻⁴ in log BRE. Standardising the trailing zeros to 42 samples, as the equalisation does, moves decay by 0.00 in the median (5th–95th percentile −0.04 to +0.04, 300 random events) and log BRE by less than 0.001: the fitted decay depends a little on how many zeros a record carries, because they set the lowest frequency of the fit.
- `check_emulation.py` regenerates the null functions and confirms, on 40 events per magnitude class and model, that they are the ones that were measured (decay equal to the stored value within 5 × 10⁻⁵).
- Sensitivity: band limit 0.6, 0.9, 1.3 Hz; T_ref 2 to 20 s; ramp length 5%, 10%, 20% of T; two shape libraries; two random realisations; forward instead of central differences (median BRE 0.952 instead of 0.960); logarithmic instead of linear interpolation of the spectrum (median decay 1.934 instead of 1.935).

## Second reading

A separate AI agent, told to break this analysis, on 27 November 2026:
- **Confirmed** the definitions (all 20 printed values of the paper's worked examples reproduced with its own code; each alternative choice breaks a printed value), the data (a fresh download with the same checksum; all 4,364 events agree with this table, decay within 0.0006; the cut at 7.8% of the peak is real and is in the catalogue's published flowchart), and the statistics (slopes, the 53.7% removed by ramps, the Brune null).
- **Found the central test blind**, as described under "Status", and the headline too strong.
- **Found two relevant papers missing** (Danré et al. 2019; Yin et al. 2021), now listed.
- Would sign this headline: "SCARDEC's decay–magnitude trend is reproduced by truncation, a ~1 Hz band limit and fixed sampling whatever the sources are, and at least 40% of its BRE trend likewise; these functions cannot show whether complexity changes with magnitude."

## What is not done, and known limits

- One catalogue. The cross-check on USGS finite-fault moment-rate functions planned in the triage was not done.
- The band limit is emulated as a Gaussian low-pass at 0.9 Hz with 0.6 and 1.3 Hz as alternatives. SCARDEC does not publish the bandwidth of each function; a real filter of another shape, or one that depends on signal-to-noise ratio and hence on magnitude, would change the equalisation and the smoothed null models. Sections 2 and 3 do not depend on it.
- The definitions are the paper's in my implementation, fixed by its four worked examples. The authors' code was not available. The schematic pulses of the paper's Fig. 3 were not reproduced (their parameters are not given).
- Only the optimal functions were analysed, as in the paper; the average functions were not.
- Slopes are per-event least squares over Mw 5.5–9.0 and are dominated by the many events below Mw 6.5. The six highest-magnitude bins hold 8 to 170 events.
- The synthetic sources are sums of Brune-type pulses with arbitrary parameter ranges (time constants 0.05–0.25 of the onset window, lognormal weights). The known-truth statements hold for these families.
- Subsets defined by duration (band-limited fits, T_ref ≥ 4 s) are selected on a quantity tied to both parameters.
- Side observation, not pursued: the stress drops annotated in the paper's Fig. 7a are about 2.2 times mine bin by bin (ratios 1.9–3.1), which is what c = 1 instead of 0.77 would give; the Fig. 4 values and the catalogue means agree with mine, and so do the frequency-domain bins (within 10% except the highest). This does not touch decay or BRE.
- Not reviewed by a specialist.

## Prior and related work

Searched: the 17 works citing the paper in OpenAlex (titles and abstracts read; the list was fetched again after the work and was unchanged); four web searches on SCARDEC bandwidth, truncation, sampling and apparent complexity; OpenAlex search "SCARDEC source time functions" from 2024 (62 works, the 40 best-ranked titles read); arXiv API queries (returned no entries for any query, including the bare term "SCARDEC", so that channel gave nothing). **Nothing found that tests whether these trends are resolution effects, or that reports the effect of the truncation step on spectral fits.**

- Danré, Yin, Lipovsky & Denolle (2019), doi:10.1029/2019GL083093 (found and read as a preprint by the referee; missing from the first search). Counts 1 to 4 sub-events at M 5.5 and 8 to 10 at M 8 and above in SCARDEC functions, weaker in USGS finite-fault functions. Sub-events shorter than 1 s are discarded, so the count shares the resolution limit examined here.
- Yin, Li & Denolle (2021), doi:10.1785/0220200403 (read by the referee). With functions resampled to 100 points, "no obvious correlation between earthquake magnitude and the number of prominent peaks": an earlier duration-normalised result pointing the same way as the equalised one here.
- Meier, Ampuero & Heaton (2017), doi:10.1126/science.aan5643 (abstract only, via the referee). Functions of Mw ≥ 7 events are similar after scaling.
- Vallée & Douet (2016), doi:10.1016/j.pepi.2016.05.012, sections 2 and 3 and the flowchart (Fig. 1) read from https://scardec.projects.sismo.ipgp.fr/Vallee_Douet_SCARDECdatabase_PEPI2016.pdf. Documents the truncation of each function, the Mw 7 split in processing and the frequency-dependent attenuation operator; gives no bandwidth per function.
- Yoshida & Kanamori (2023), doi:10.1093/gji/ggad068 (abstract only). Moment-rate functions of Mw 3–7 earthquakes in Japan from empirical Green's functions: the complexity measure REEF does "not show strong scale dependence". An independent data set pointing the same way; it does not analyse SCARDEC, decay or BRE.
- Pennington et al. (2023), doi:10.1093/gji/ggad023 (abstract only). Complexity of M < 3 earthquakes is detectable only above a resolution threshold; the paper under study cites it for the same concern.
- "Direct Evidence for Diverse Source Complexity in Small Earthquakes (Mw 3.3–5.0) Obtained from Near-Source Borehole Seismic Data" (2024), doi:10.1785/0220230431 (abstract only). At least 25% of 164 small events have multiple sub-events when recorded close enough.
- Liu, Huang & Ritsema (2023), doi:10.1785/0120220192 (abstract only). In SCARDEC "the number of resolvable subevents increases with magnitude"; resolution is not tested.
- "Fault Network Geometry Modulates Earthquake Source Spectra Across Scales" (2025), doi:10.1029/2025GL115592 (abstract only). Uses complexity of moment-rate functions of large earthquakes; does not address this question.
- "A probabilistic view on rupture predictability: all earthquakes evolve similarly", arXiv:2203.08622 (snippet only). Attributes other apparent patterns in SCARDEC functions to processing.

## How to reproduce

```
PY="$PWD/results/.venv/bin/python"
OUT="$PWD/results/stf-complexity/440171773507"
W=/some/empty/work/directory          # about 60 MB
cd "$OUT"

"$PY" -I verify.py                                                   # 3 s; needs only the files in this directory

# full pipeline from the public archive (numpy, scipy, pandas, matplotlib; at most 4 processes; about 10 minutes)
mkdir -p $W/dl $W/tests
curl -L -A "research-script/1.0" -o $W/dl/scardec.tar.bz2 https://scardec.projects.sismo.ipgp.fr/sourcefunction_archive_all.tar.bz2
"$PY" -I code/parse_scardec.py $W/dl/scardec.tar.bz2 $W/stf_all.npz             # streams the archive, nothing is unpacked
"$PY" -I code/run_catalogue.py $W/stf_all.npz $W/baseline.csv                   # decay and BRE of every event, 30 s
"$PY" -I code/compare_with_paper.py $W/baseline.csv                             # comparison with the paper's numbers
"$PY" -I code/run_tests.py $W/stf_all.npz $W/baseline.csv $W/tests              # equalisation, null models, known-truth tests, 6 min
"$PY" -I code/taper_test.py $W/stf_all.npz $W/baseline.csv $W/tests/taper.csv   # ramps instead of cut ends, 1 min
"$PY" -I code/analyze.py $W/tests "$OUT"                                          # summary.json, cached tables, trends.png
"$PY" -I code/bandlimit.py $W/stf_all.npz $W/baseline.csv "$OUT/bandlimit.json" "$OUT/bandlimit.png"
"$PY" -I code/check_emulation.py $W/stf_all.npz $W/baseline.csv $W/tests/nulls.csv "$OUT/emulation_check.json" "$OUT/emulation_check.png"
"$PY" -I code/make_result.py "$OUT"
"$PY" -I code/selfcheck.py $W/stf_all.npz $W/baseline.csv "$OUT/nulls.csv.gz" "$OUT/events.csv.gz"   # prints the self-checks quoted above, 30 s
```

The archive used had sha256 `595bf8471dfa5ac7386e62447690e4709c403ca90f878c587adb51cd087f0a5c` (31,859,337 bytes; the site says "Last update: 2026/10/23"). The SCARDEC group revises it, so later downloads may differ slightly.

Files here: `RESULT.md`, `result.json`, `verify.py`, `summary.json` (the trend numbers above, with intervals and binned medians), `events.csv.gz` (per-event parameters under each treatment), `nulls.csv.gz`, `validation.csv.gz`, `fig4_examples.json`, `bandlimit.json`, `emulation_check.json`, three figures, `code/`.

## Draft note to the authors

*Draft only. Not sent. Written by an AI agent; not reviewed by a seismologist.*

Dear Drs Neely, Park and Baltay, an AI agent reproduced the decay and BRE values of your 2024 BSSA paper from the SCARDEC archive (the four Fig. 4 events, the catalogue medians, the Fig. 7 bins) and tested whether their magnitude trends are a resolution effect. Three findings. (1) Each optimal function ends in a step of about 8% of its peak; replacing the cut ends by short ramps removes about half of the decay trend and lifts most Mw ≥ 7 decays above 2. (2) When every function is shown at the same relative resolution no positive trend remains, but in synthetic tests the same treatment also erases a real trend, so this does not decide the question. (3) Identical Brune pulses, cut, smoothed near 0.9 Hz and sampled like the catalogue, come within 0.07 of your printed binned decay medians. Our reading: these functions cannot show whether complexity changes with magnitude. Separately, your printed magnitudes appear to be SCARDEC Mw minus about 0.63. This has not been checked by a specialist. Code and tables can be shared.
