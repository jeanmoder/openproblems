import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / 'results/sombor-energy/437662700706'
SUMMARY = 'exhaustive_sombor.json'


class SomborSummaryTest(unittest.TestCase):
    def test_rejects_missing_saved_ten_vertex_run(self):
        with tempfile.TemporaryDirectory() as directory:
            bundle = Path(directory)
            for name in ('verify.py', 'exhaustive.py', 'exhaustive_elliptic.json',
                         'exhaustive_diminished.json'):
                shutil.copyfile(RESULT / name, bundle / name)

            for summary_present in (False, True):
                with self.subTest(summary_present=summary_present):
                    if summary_present:
                        summary = json.loads((RESULT / SUMMARY).read_text())
                        del summary['per_n']['10']
                        (bundle / SUMMARY).write_text(json.dumps(summary))
                    run = subprocess.run([sys.executable, 'verify.py'], cwd=bundle,
                                         capture_output=True, text=True)
                    self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
                    self.assertIn(f'FAIL {SUMMARY} contains the saved 10-vertex run', run.stdout)


if __name__ == '__main__':
    unittest.main()
