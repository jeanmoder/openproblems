"""Decay and BRE for a source time function, following Neely, Park & Baltay (2024, BSSA,
doi:10.1785/0120240022; open copy https://par.nsf.gov/servlets/purl/10542071).

Definitions taken from the paper:
  T      duration = time between the first and last sample of the STF that exceed 10% of the peak
         moment rate (their text, after Courboulex et al. 2016).
  eq. 1  Brune STF(t) = M0 (2 pi / Tb)^2 (t - t0) exp(-(2 pi / Tb)(t - t0)) H(t - t0), corner fc = 1/Tb.
  eq. 2  spectral model  Omega(f) = M0 / (1 + (f/fc)^n).
  c      "c = 0.77 ... to ensure that the measured rupture duration using the 10% threshold criteria
         corresponds to the estimated corner frequency for a Brune source (c / T = fc)".
  decay  the n of the best-fitting (fc, n) of eq. 2, fitted in log-log space to the amplitude spectrum
         of the STF zero-padded to five times its length, resampled every 0.025 log10 units of
         frequency, from the lowest frequency of the padded series to the Nyquist frequency, with M0
         fixed to the long-period spectral level.
  BRE    eq. 4 = int (d STF/dt)^2 dt / int (d Brune/dt)^2 dt over the whole STF record, the Brune
         pulse having "the same seismic moment and rupture duration T".

Choices the paper does not spell out are arguments here (see RESULT.md for how each was fixed
against the paper's own published per-event values):
  brune_conv  'c077'  -> Brune pulse whose own 10%-threshold duration equals T (fc = C_BRUNE / T)
              'eq1'   -> T inserted literally in eq. 1 (fc = 1 / T)
  m0          'area' (integral of the STF) or a number (catalogue M0)
  interp      'lin' (linear interpolation of amplitude on the log-frequency grid) or 'log'
"""
import numpy as np
from scipy.optimize import least_squares, brentq

# 10%-threshold duration of the Brune pulse x exp(1 - x), x = 2 pi fc t:  T10 = (x2 - x1) / (2 pi fc)
_x1 = brentq(lambda x: x * np.exp(1 - x) - 0.1, 1e-6, 1.0)
_x2 = brentq(lambda x: x * np.exp(1 - x) - 0.1, 1.0, 50.0)
C_BRUNE = (_x2 - _x1) / (2 * np.pi)      # = 0.7721...; the paper rounds to 0.77


def duration10(y, dt, frac=0.1):
    """Duration between first and last sample >= frac * peak. Returns T, first index, last index."""
    idx = np.nonzero(y >= frac * y.max())[0]
    return (idx[-1] - idx[0]) * dt, int(idx[0]), int(idx[-1])


def amp_spectrum(y, dt, pad=5):
    n = len(y) * pad
    A = np.abs(np.fft.rfft(y, n=n)) * dt
    f = np.fft.rfftfreq(n, dt)
    return f, A


def log_resample(f, A, step=0.025, interp='lin', fmax=None):
    """Resample the amplitude spectrum every `step` log10 units from the first non-zero frequency."""
    hi = f[-1] if fmax is None else min(fmax, f[-1])
    lf = np.arange(np.log10(f[1]), np.log10(hi) + 1e-12, step)
    fr = 10.0 ** lf
    if interp == 'lin':
        Ar = np.interp(fr, f[1:], A[1:])
    else:
        Ar = 10.0 ** np.interp(lf, np.log10(f[1:]), np.log10(np.maximum(A[1:], 1e-300)))
    return fr, Ar


def _model_log(lf, lfc, n):
    # log10 of 1 / (1 + (f/fc)^n), numerically safe
    return -np.logaddexp(0.0, n * (lf - lfc) * np.log(10.0)) / np.log(10.0)


def fit_spectrum(fr, Ar, m0, free_n=True, floor=1e-12):
    """Least squares in log10 amplitude. Returns fc, n, rms residual (log10 units)."""
    lf = np.log10(fr)
    ly = np.log10(np.maximum(Ar / m0, floor))
    # starting corner: where the spectrum first drops below half the plateau
    below = np.nonzero(ly < np.log10(0.5))[0]
    lfc0 = lf[below[0]] if len(below) else lf[len(lf) // 2]
    if free_n:
        best = None
        for n0 in (2.0, 1.5, 3.0):
            r = least_squares(lambda p: _model_log(lf, p[0], p[1]) - ly, x0=[lfc0, n0],
                              bounds=([lf[0] - 1, 0.2], [lf[-1] + 1, 20.0]))
            if best is None or r.cost < best.cost:
                best = r
        return 10.0 ** best.x[0], best.x[1], float(np.sqrt(2 * best.cost / len(lf)))
    r = least_squares(lambda p: _model_log(lf, p[0], 2.0) - ly, x0=[lfc0],
                      bounds=([lf[0] - 1], [lf[-1] + 1]))
    return 10.0 ** r.x[0], 2.0, float(np.sqrt(2 * r.cost / len(lf)))


def brune_pulse(t, m0, fc):
    """eq. 1 with 2 pi / T = 2 pi fc; t measured from the onset (zero before it)."""
    w = 2 * np.pi * fc
    tt = np.maximum(t, 0.0)
    return m0 * w * w * tt * np.exp(-w * tt)


def energy(y, dt, deriv='diff'):
    """int (dy/dt)^2 dt on the sampled series."""
    d = np.diff(y) / dt if deriv == 'diff' else np.gradient(y, dt)
    return float(np.sum(d * d) * dt)


def bre(y, dt, T, i0, m0='area', brune_conv='c077', denom='sampled', deriv='diff'):
    """Brune relative energy (eq. 4).

    y, dt : the STF record;  T, i0 : 10% duration and index of its first sample (Brune onset)
    denom : 'sampled' -> the Brune pulse sampled on the STF time axis from the onset to the end of the
            record, differentiated the same way; 'analytic' -> M0^2 (2 pi fc)^3 / 4 (infinite record)
    """
    M = float(np.sum(y) * dt) if m0 == 'area' else float(m0)
    fc = (C_BRUNE if brune_conv == 'c077' else 1.0) / T
    if denom == 'analytic':
        eb = M * M * (2 * np.pi * fc) ** 3 / 4.0
    else:
        t = (np.arange(len(y)) - i0) * dt
        eb = energy(brune_pulse(t, M, fc), dt, deriv)
    return energy(y, dt, deriv) / eb


def measure(y, dt, m0_cat=None, interp='lin', m0='area', brune_conv='c077', denom='sampled',
            deriv='diff', pad=5, step=0.025, fmax=None):
    """All per-event quantities with one set of choices. Returns a dict."""
    T, i0, i1 = duration10(y, dt)
    f, A = amp_spectrum(y, dt, pad)
    fr, Ar = log_resample(f, A, step, interp, fmax)
    area = float(np.sum(y) * dt)
    fc2, _, rms2 = fit_spectrum(fr, Ar, area, free_n=False)
    fcn, n, rmsn = fit_spectrum(fr, Ar, area, free_n=True)
    b = bre(y, dt, T, i0, m0=(area if m0 == 'area' else m0_cat), brune_conv=brune_conv,
            denom=denom, deriv=deriv)
    return dict(T=T, i0=i0, i1=i1, area=area, fc2=fc2, fcn=fcn, decay=n, rms2=rms2, rmsn=rmsn, BRE=b)
