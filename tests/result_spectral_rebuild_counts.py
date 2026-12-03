"""Run with the spectral-radius checker's Python. No graph catalogue needed."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile


RESULT = Path(__file__).resolve().parents[1] / 'results/math2/438803684204'
with (RESULT / 'minimisers_table.csv').open() as f:
    published = {(r['n'], r['m']): r for r in csv.DictReader(f)}

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    script = folder / 'analyse.py'
    script.write_bytes((RESULT / script.name).read_bytes())
    table = folder / 'minimisers_table.csv'
    original = (RESULT / table.name).read_bytes()
    table.write_bytes(original)

    # Build scan summaries from the published counts for orders 2 through 9.
    scans = {}
    for (n, m), row in published.items():
        scan = scans.setdefault(n, {'per_m': {}, 'connected': 0})
        for kind, column in (('bal', 'balanced'), ('unbal', 'unbalanced')):
            count = int(row[f'n_{column}'])
            scan['per_m'].setdefault(m, {}).update({
                f'n_{kind}': count, f'min_{kind}': float(row[f'min_rho_{column}']) if count else None,
                f'arg_{kind}': None, f'near_{kind}': [],
            })
            scan['connected'] += count
    for n, scan in scans.items():
        if n != '10':
            (folder / f'min_n{n}_0.json').write_text(json.dumps(scan))

    def run_analysis():
        return subprocess.run([sys.executable, str(script)], capture_output=True, text=True, check=False)

    missing = run_analysis()
    assert missing.returncode == 1 and 'Order 10: scan files cover 0 connected graphs' in missing.stderr, missing
    assert table.read_bytes() == original

    shard = folder / 'min_n10_0.json'
    partial = scans['10']
    complete_graph = partial['per_m'].pop('45')
    partial['connected'] -= 1
    shard.write_text(json.dumps(partial))
    incomplete = run_analysis()
    assert incomplete.returncode == 1 and '11,716,570 connected graphs, expected 11,716,571' in incomplete.stderr, incomplete
    assert table.read_bytes() == original

    (folder / 'min_n10_1.json').write_text(json.dumps({'per_m': {'45': complete_graph}, 'connected': 1}))
    complete = run_analysis()
    assert complete.returncode == 0, complete.stderr
    with table.open() as f:
        rebuilt = {(r['n'], r['m']): r for r in csv.DictReader(f)}
    assert rebuilt.keys() == published.keys()
    for key in published:
        for col in ('n_balanced', 'n_unbalanced'):
            assert rebuilt[key][col] == published[key][col], key
