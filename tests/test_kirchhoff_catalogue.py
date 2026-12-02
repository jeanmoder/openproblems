"""Regression for the Kirchhoff checker. Prepare G6DIR as in results/REPRODUCE.md."""
import csv
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


RESULTS = Path(__file__).resolve().parents[1] / 'results'
RESULT = RESULTS / 'math2' / '312298426406'


class KirchhoffCatalogueTest(unittest.TestCase):
    def test_rejects_partial_catalogue_even_if_all_violations_are_present(self):
        catalogue = Path(os.environ.get('G6DIR', RESULTS / '.g6')).resolve()
        with (RESULT / 'counterexamples_n9_n10.csv').open(newline='') as source:
            order_nine = [row['graph6'] for row in csv.DictReader(source) if row['n'] == '9']
        self.assertEqual(len(order_nine), 10)

        with tempfile.TemporaryDirectory() as directory:
            partial = Path(directory)
            for order in range(3, 9):
                name = f'graph{order}.g6'
                (partial / name).symlink_to(catalogue / name)
            (partial / 'graph9.g6').write_text('\n'.join(order_nine) + '\n', encoding='ascii')
            run = subprocess.run([sys.executable, str(RESULT / 'verify.py')],
                                 env={**os.environ, 'G6DIR': directory}, capture_output=True, text=True)

        output = run.stdout + run.stderr
        self.assertEqual(run.returncode, 1, output)
        self.assertIn('n=9: expected 261080 connected graphs, scanned 10', output)


if __name__ == '__main__':
    unittest.main()
