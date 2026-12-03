import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RESULT = Path(__file__).resolve().parents[1] / "results/math3/441709986802"
SUMMARY = "far_range_M1000000000.json"


class PrimeSquareCutoffTest(unittest.TestCase):
    def test_cutoff_just_before_first_unsupported_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp)
            shutil.copyfile(RESULT / "X4_M1000000000.npy", bundle / "X4_M1000000000.npy")
            summary = bundle / SUMMARY
            shutil.copyfile(RESULT / SUMMARY, summary)
            published = summary.read_bytes()
            command = [sys.executable, str(RESULT / "far_range.py"), "1e9"]

            short = subprocess.run(command + ["3826156"], cwd=bundle, capture_output=True, text=True)
            self.assertEqual(short.returncode, 1)
            self.assertIn("No unhandled prime interval found with PMAX=3826156", short.stderr)
            self.assertNotIn("Traceback", short.stderr)
            self.assertEqual(summary.read_bytes(), published)

            full = subprocess.run(command + ["3826157"], cwd=bundle, capture_output=True, text=True)
            self.assertEqual(full.returncode, 0, full.stderr)
            self.assertEqual(json.loads(summary.read_bytes()), json.loads(published))


if __name__ == "__main__":
    unittest.main()
