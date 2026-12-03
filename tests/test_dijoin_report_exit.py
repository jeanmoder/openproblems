import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RESULT = Path(__file__).resolve().parents[1] / "results/math3/316329600405"


class DijoinReportExitTest(unittest.TestCase):
    def test_exit_status_matches_saved_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp)
            work = bundle / "min_order_work"
            work.mkdir()
            shutil.copyfile(RESULT / "min_order.json", bundle / "min_order.json")
            for source in (RESULT / work.name).glob("small_pairs_*.json"):
                shutil.copyfile(source, work / source.name)
            command = [sys.executable, str(RESULT / "small_pairs.py"), "report"]
            summary = bundle / "small_pairs.json"

            good = subprocess.run(command, cwd=bundle, capture_output=True, text=True)
            self.assertEqual(good.returncode, 0, good.stderr)
            self.assertTrue(json.loads(summary.read_text())["verified"])

            pair = work / "small_pairs_0_0.json"
            data = json.loads(pair.read_text())
            data["no_3_family"] = False
            pair.write_text(json.dumps(data))

            bad = subprocess.run(command, cwd=bundle, capture_output=True, text=True)
            self.assertIn("NOT VERIFIED", bad.stdout)
            self.assertFalse(json.loads(summary.read_text())["verified"])
            self.assertEqual(bad.returncode, 1)


if __name__ == "__main__":
    unittest.main()
