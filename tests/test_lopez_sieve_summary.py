import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / 'results/math1/439396758105'
SUMMARY = 'sieve_summary.json'


class LopezSieveSummaryTest(unittest.TestCase):
    def test_rejects_a_missing_segment_even_if_the_total_is_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            bundle = Path(directory)
            for name in ('verify.py', 'es_ab.py', 'hardest_primes.csv'):
                shutil.copyfile(RESULT / name, bundle / name)
            summary = json.loads((RESULT / SUMMARY).read_text())
            missing = summary['runs'].pop()
            summary['runs'][-1]['n_primes'] += missing['n_primes']
            (bundle / SUMMARY).write_text(json.dumps(summary))
            run = subprocess.run([sys.executable, 'verify.py'], cwd=bundle,
                                 capture_output=True, text=True)

        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn('published sieve ranges and per-run counts', run.stdout)


if __name__ == '__main__':
    unittest.main()
