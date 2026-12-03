"""Regression for graph orders in the Kirchhoff counterexample table."""
import csv
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / 'results' / 'math2' / '312298426406'


class KirchhoffWitnessOrdersTest(unittest.TestCase):
    def test_rejects_swapped_orders_with_unchanged_counts(self):
        csv_name = 'counterexamples_n9_n10.csv'
        with (RESULT / csv_name).open(newline='') as source:
            reader = csv.DictReader(source)
            fields = reader.fieldnames
            rows = list(reader)

        # The two rows contribute the same violation counts within each order.
        only_second = [row for row in rows if row['first_ineq_fails'] == '0' and row['second_ineq_fails'] == '1']
        nine = next(row for row in only_second if row['n'] == '9')
        ten = next(row for row in only_second if row['n'] == '10')
        nine['n'], ten['n'] = ten['n'], nine['n']

        with tempfile.TemporaryDirectory() as directory:
            fixture = Path(directory)
            shutil.copy2(RESULT / 'verify.py', fixture)
            with (fixture / csv_name).open('w', newline='') as output:
                writer = csv.DictWriter(output, fields)
                writer.writeheader()
                writer.writerows(rows)
            run = subprocess.run([sys.executable, str(fixture / 'verify.py'), '--no-catalogue'],
                                 capture_output=True, text=True)

        output = run.stdout + run.stderr
        self.assertEqual(run.returncode, 1, output)
        self.assertIn(f"{nine['graph6']}: CSV order 10 does not match graph order 9", output)
        self.assertIn(f"{ten['graph6']}: CSV order 9 does not match graph order 10", output)


if __name__ == '__main__':
    unittest.main()
