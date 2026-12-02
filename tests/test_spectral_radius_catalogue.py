"""Run with the spectral-radius checker's NumPy and mpmath environment."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / 'results/math2/438803684204'


class SpectralRadiusCatalogueTest(unittest.TestCase):
    def test_full_check_requires_the_catalogue_helper(self):
        with tempfile.TemporaryDirectory() as directory:
            for filename in ('verify.py', 'minimisers_table.csv', 'minimisers_all.json'):
                shutil.copyfile(RESULT / filename, Path(directory) / filename)
            run = subprocess.run(
                [sys.executable, '-I', 'verify.py', '--full'],
                cwd=directory, capture_output=True, text=True,
            )

        output = run.stdout + run.stderr
        self.assertEqual(run.returncode, 1, output)
        self.assertIn('Cannot rescan the graph catalogue', output)
        self.assertNotIn('ALL CHECKS PASSED', output)


if __name__ == '__main__':
    unittest.main()
