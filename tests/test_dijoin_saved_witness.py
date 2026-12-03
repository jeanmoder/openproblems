"""Run with the result dependencies installed: python -m unittest discover -s tests -p test_dijoin_saved_witness.py."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / "results" / "math3" / "316329600405"


class SavedDijoinWitnessTest(unittest.TestCase):
    def test_rejects_witness_that_leaves_a_directed_triangle(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory)
            for name in ("count8.json", "small_pairs.json"):
                shutil.copyfile(RESULT / name, fixture / name)
            report = json.loads((RESULT / "min_order.json").read_text())
            entry = report["exceptions"][0]
            entry["witness"] = [[0, 0, 0], [0, 0, 0]]
            (fixture / "min_order.json").write_text(json.dumps(report))

            run = subprocess.run([sys.executable, str(RESULT / "verify.py")], cwd=fixture,
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
            self.assertIn(f"invalid codes: [{entry['code']}]", run.stdout)
