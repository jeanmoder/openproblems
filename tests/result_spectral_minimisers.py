"""Run with the spectral-radius checker's Python and G6DIR catalogue."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


RESULT = Path(__file__).resolve().parents[1] / 'results/math2/438803684204'
catalogue = Path(os.environ.get('G6DIR', RESULT.parents[1] / '.g6')).resolve()
if not (catalogue / 'graph9.g6').is_file():
    sys.exit('Set G6DIR to McKay\'s graph6 catalogue for orders 2–9.')

summary = json.loads((RESULT / 'minimisers_all.json').read_text())
# DUw is connected and balanced, but has a larger radius than DFw.
summary['5,6'].update(minimisers=['DUw'], min_rho='2.481194304092015622633537')

with TemporaryDirectory() as directory:
    fixture = Path(directory)
    for name in ('verify.py', 'g6util.py', 'minimisers_table.csv'):
        shutil.copyfile(RESULT / name, fixture / name)
    (fixture / 'minimisers_all.json').write_text(json.dumps(summary))
    run = subprocess.run(
        [sys.executable, 'verify.py'], cwd=fixture, capture_output=True, text=True,
        env={**os.environ, 'G6DIR': str(catalogue)}, timeout=120,
    )

assert run.returncode == 1 and 'FAIL: 5,6: table minimiser is missing from the list' in run.stdout, run.stdout + run.stderr
print('ok   the checker rejects a larger-radius graph substituted for the minimiser')
