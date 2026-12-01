"""Resolution tests for the magnitude trend of decay and BRE (shared functions).

degrade()  : shows a source time function as a SCARDEC-like catalogue would show it if the event
             lasted T_tgt instead of T_src: time-compress, low-pass with a fixed absolute Gaussian
             response exp(-(f/f_g)^2/2), sample at the catalogue rate, re-cut the two ends at the
             same fraction of the peak at which the catalogue functions start and stop.
synth_shape(): magnitude-independent synthetic source (sum of Brune pulses), dimensionless time.
"""
import os
import sys
import numpy as np
from scipy.interpolate import CubicSpline
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stfmetrics as sm  # noqa: E402

CH = dict(interp='lin', m0='area', brune_conv='c077', denom='sampled', deriv='grad')
DT_CAT = 0.0703125          # catalogue sampling interval (s) for 3395 of 4364 events (others 0.0704346)
N_LEAD = 17                 # every catalogue record starts with 17 zero samples


def degrade(y, dt, T_src, T_tgt, f_g, a_on, a_end, n_lead=N_LEAD, n_trail=42, dt_out=DT_CAT,
            already_smoothed=True, phase=0.0, cut=True):
    """Return the samples (spacing dt_out) of the source after time-scaling by s = T_tgt / T_src and
    catalogue-like processing.

    already_smoothed=True : the source is itself a catalogue function (smoothed at f_g in its own
        time); only the missing part of the Gaussian is applied, so that the total response in the
        new time is exp(-(f/f_g)^2/2):  1/f_add^2 = (1 - s^2)/f_g^2  (no filter if s >= 1).
    already_smoothed=False: the source is unsmoothed; the full Gaussian is applied.
    f_g=None : no smoothing at all (sampling and cutting only).
    """
    s = T_tgt / T_src
    n = len(y)
    npad = int(2 ** np.ceil(np.log2(4 * n + 64)))
    lead = npad // 4
    buf = np.zeros(npad)
    buf[lead:lead + n] = y
    if f_g is None:
        f_add = np.inf
    elif already_smoothed:
        f_add = f_g / np.sqrt(1.0 - s * s) if s < 1.0 else np.inf
    else:
        f_add = f_g
    if np.isfinite(f_add):
        f = np.fft.rfftfreq(npad, dt)
        ys = np.fft.irfft(np.fft.rfft(buf) * np.exp(-0.5 * (f / (s * f_add)) ** 2), npad)
    else:
        ys = buf
    t_src = (np.arange(npad) - lead) * dt
    step = dt_out / s
    t_new = np.arange(t_src[0] + phase * step, t_src[-1], step)
    if abs(step - dt) < 1e-12 and phase == 0.0:
        yn = ys.copy()
    else:
        yn = CubicSpline(t_src, ys)(t_new)
    yn = np.maximum(yn, 0.0)
    if not cut:
        nz = np.nonzero(yn > 1e-9 * yn.max())[0]
        core = yn[nz[0]:nz[-1] + 1]
    else:
        pk = yn.max()
        on = np.nonzero(yn >= a_on * pk)[0][0]
        end = np.nonzero(yn >= a_end * pk)[0][-1]
        core = yn[on:end + 1]
    return np.concatenate([np.zeros(n_lead), core, np.zeros(n_trail)])


def synth_shape(rng, lam=1.0, p=1.0, nx=6000, xmax=6.0):
    """Sum of 1 + Poisson(lam) pulses (x/tau)^p exp(-x/tau) in dimensionless time (p = 1: Brune pulse,
    spectral fall-off f^-(p+1)). Returns x-step, samples, T10, number of pulses."""
    nsub = 1 + rng.poisson(lam)
    onsets = np.concatenate([[0.0], np.sort(rng.uniform(0.0, 1.0, nsub - 1))])
    taus = rng.uniform(0.05, 0.25, nsub)
    w = rng.lognormal(0.0, 0.5, nsub)
    x = np.linspace(0.0, xmax, nx)
    g = np.zeros(nx)
    for o, tau, ww in zip(onsets, taus, w):
        xx = np.maximum(x - o, 0.0) / tau
        pulse = xx ** p * np.exp(-xx)
        g += ww * pulse / (pulse.sum() * (x[1] - x[0]))
    dx = x[1] - x[0]
    T10 = sm.duration10(g, dx)[0]
    return dx, g, T10, nsub


def measure(y, dt):
    r = sm.measure(y, dt, None, **CH)
    return r['T'], r['fc2'], r['fcn'], r['decay'], r['BRE']


def ols_slope(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    xm = x - x.mean()
    return float(np.sum(xm * (y - y.mean())) / np.sum(xm * xm))


def boot_slope(x, y, nb=2000, seed=0):
    """OLS slope with a percentile bootstrap over events. Returns slope, lo, hi."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float); y = np.asarray(y, float)
    n = len(x)
    b = np.empty(nb)
    for k in range(nb):
        j = rng.integers(0, n, n)
        b[k] = ols_slope(x[j], y[j])
    return ols_slope(x, y), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def boot_ratio(x, y_num, y_den, nb=2000, seed=0):
    """Ratio of two OLS slopes on the same events (paired bootstrap). Returns ratio, lo, hi."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float); y_num = np.asarray(y_num, float); y_den = np.asarray(y_den, float)
    n = len(x)
    r = np.empty(nb)
    for k in range(nb):
        j = rng.integers(0, n, n)
        r[k] = ols_slope(x[j], y_num[j]) / ols_slope(x[j], y_den[j])
    return ols_slope(x, y_num) / ols_slope(x, y_den), float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))
