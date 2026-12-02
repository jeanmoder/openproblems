from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / "results/math3/431916565311"
SUMMARIES = ("t11_N500000.json", "law_N300000.json")


class Level11SummariesTest(unittest.TestCase):
    def test_verifier_requires_each_long_run_summary(self):
        for present, missing in (SUMMARIES, SUMMARIES[::-1]):
            with self.subTest(missing=missing), tempfile.TemporaryDirectory() as directory:
                for filename in ("verify.py", "t11.py", "t11_law.py", present):
                    shutil.copyfile(RESULT / filename, Path(directory) / filename)
                run = subprocess.run(
                    [sys.executable, "verify.py"], cwd=directory, capture_output=True, text=True,
                )
                self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
                self.assertIn(f"missing long-run summary {missing}", run.stderr)
                self.assertNotIn("VERIFIED.", run.stdout)


if __name__ == "__main__":
    unittest.main()
