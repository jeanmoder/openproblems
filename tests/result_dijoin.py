"""Run with the result environment's Python to check the saved dijoin summary."""

import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


RESULT = Path(__file__).resolve().parents[1] / 'results/math3/316329600405'
summary = json.loads((RESULT / 'small_pairs.json').read_text())
pairs = summary['pairs_5_5']
pairs[-1] = pairs[0]  # Duplicate (0, 0) and omit (2, 2).

with TemporaryDirectory() as directory:
    fixture = Path(directory)
    for name in ('verify.py', 'inversion.py', 'min_order.py', 'min_order.json', 'count8.json'):
        shutil.copyfile(RESULT / name, fixture / name)
    (fixture / 'small_pairs.json').write_text(json.dumps(summary))
    run = subprocess.run(
        [sys.executable, 'verify.py'], cwd=fixture, capture_output=True, text=True, timeout=240,
    )

assert run.returncode == 1 and 'FAIL s = 4 (2+2): stored result' in run.stdout, run.stdout + run.stderr
print('ok   the checker rejects nine rows with a duplicate ordered pair')
