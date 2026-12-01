#!/usr/bin/env python3
"""Step 1: decay and BRE for every SCARDEC optimal STF, as defined in Neely, Park & Baltay (2024).

Usage: python -I run_catalogue.py stf_all.npz baseline.csv
"""
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # the code directory (works with python -I)
import stfmetrics as sm  # noqa: E402

# implementation choices fixed against the paper's four worked examples (its Fig. 4); see RESULT.md
CH = dict(interp='lin', m0='area', brune_conv='c077', denom='sampled', deriv='grad')


def main(npz, out):
    z = np.load(npz)
    keys, meta, off, dts = z['keys'], z['meta'], z['off'], z['dt']
    rows = []
    for kind in ('opt', 'moy'):
        arr = z[kind]
        for i, k in enumerate(keys):
            y = arr[off[i]:off[i + 1]]
            dt = dts[i]
            r = sm.measure(y, dt, meta[i, 9], **CH)
            T, i0, i1 = r['T'], r['i0'], r['i1']
            alt = {}
            if kind == 'opt':
                alt['BRE_diff'] = sm.bre(y, dt, T, i0, m0='area', brune_conv='c077', denom='sampled', deriv='diff')
                alt['BRE_catM0'] = sm.bre(y, dt, T, i0, m0=meta[i, 9], brune_conv='c077', denom='sampled', deriv='grad')
                alt['BRE_eq1'] = sm.bre(y, dt, T, i0, m0='area', brune_conv='eq1', denom='sampled', deriv='grad')
                f, A = sm.amp_spectrum(y, dt, 5)
                fr, Ar = sm.log_resample(f, A, 0.025, 'log')
                alt['decay_loginterp'] = sm.fit_spectrum(fr, Ar, r['area'], True)[1]
            nz = np.nonzero(y > 0)[0]
            rows.append((kind, k, int(meta[i, 0]), meta[i, 10], meta[i, 9], meta[i, 8], dt, len(y),
                         int(nz[0]), int(nz[-1]), y[nz[0]] / y.max(), y[nz[-1]] / y.max(),
                         T, r['area'], r['fc2'], r['fcn'], r['decay'], r['rmsn'], r['BRE'],
                         alt.get('BRE_diff', np.nan), alt.get('BRE_catM0', np.nan), alt.get('BRE_eq1', np.nan),
                         alt.get('decay_loginterp', np.nan)))
    with open(out, 'w') as f:
        f.write('kind,event,year,Mw,M0,depth_km,dt,nsamp,first_nz,last_nz,onset_step,end_step,T,area,fc2,fcn,decay,rms_fit,'
                'BRE,BRE_diff,BRE_catM0,BRE_eq1,decay_loginterp\n')
        for r in rows:
            f.write('%s,%s,%d,%.3f,%.4e,%g,%.8f,%d,%d,%d,%.5f,%.5f,%.5f,%.5e,%.5f,%.5f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f\n' % r)
    print('wrote', out, len(rows))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
