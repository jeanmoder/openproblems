"""Check the published dijoin report against complete and stale B shards."""
import json
from pathlib import Path
import pickle
import shutil
import subprocess
import sys
import tempfile


RESULT = Path(__file__).resolve().parents[1] / "results/math3/316329600405"

with tempfile.TemporaryDirectory() as directory:
    folder = Path(directory)
    work = folder / "min_order_work"
    shutil.copytree(RESULT / work.name, work)
    report = folder / "min_order.json"
    published = (RESULT / report.name).read_bytes()
    report.write_bytes(published)

    def run_report(shards=3):
        return subprocess.run(
            [sys.executable, str(RESULT / "min_order.py"), "report", str(shards)],
            cwd=folder, capture_output=True, text=True, check=False,
        )

    complete = run_report()
    assert complete.returncode == 0, complete.stderr
    assert json.loads(report.read_bytes()) == json.loads(published)
    complete_report = report.read_bytes()
    original_shards = [(work / f"B_{i}_3.pkl").read_bytes() for i in range(3)]
    for i in range(3):
        (work / f"B_{i}_3.pkl").write_bytes(pickle.dumps([]))
    empty = run_report()
    assert empty.returncode == 1 and "B shard 0/3" in empty.stderr, empty
    assert report.read_bytes() == complete_report

    for i, data in enumerate(original_shards):
        (work / f"B_{i}_3.pkl").write_bytes(data)
    rows = pickle.loads(original_shards[1])
    exception = next(i for i, row in enumerate(rows) if row["inv_C3_dijoin_le_3"])
    rows[exception] = rows[0]
    (work / "B_1_3.pkl").write_bytes(pickle.dumps(rows))
    duplicate = run_report()
    assert duplicate.returncode == 1 and "B shard 1/3" in duplicate.stderr, duplicate
    assert report.read_bytes() == complete_report

    zero = run_report(0)
    assert zero.returncode == 1 and "Number of B shards must be positive" in zero.stderr, zero
    assert report.read_bytes() == complete_report
