"""Run with the spectral-radius checker's dependencies and G6DIR catalogue."""

import csv
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


RESULT = Path(__file__).resolve().parents[1] / 'results/math2/438803684204'
catalogue = Path(os.environ.get('G6DIR', RESULT.parents[1] / '.g6')).resolve()
if not (catalogue / 'graph9.g6').is_file():
    sys.exit("Set G6DIR to McKay's graph6 catalogue for orders 2–9.")

with (RESULT / 'minimisers_table.csv').open() as table:
    representative = next(
        row['minimiser_g6'] for row in csv.DictReader(table)
        if (row['n'], row['m']) == ('10', '24')
    )

summary = json.loads((RESULT / 'minimisers_all.json').read_text())
group = summary['10,24']['minimisers']
replace, duplicate = [i for i, graph in enumerate(group) if graph != representative][:2]
group[replace] = group[duplicate]

with TemporaryDirectory() as directory:
    fixture = Path(directory)
    for name in ('verify.py', 'g6util.py', 'minimisers_table.csv'):
        shutil.copyfile(RESULT / name, fixture / name)
    (fixture / 'minimisers_all.json').write_text(json.dumps(summary))
    run = subprocess.run(
        [sys.executable, 'verify.py'], cwd=fixture, capture_output=True, text=True,
        env={**os.environ, 'G6DIR': str(catalogue)}, timeout=120,
    )

assert run.returncode == 1 and 'FAIL: 10,24: duplicate minimiser graph6 codes' in run.stdout, run.stdout + run.stderr
print('ok   the checker rejects a repeated minimiser that preserves the list size')
