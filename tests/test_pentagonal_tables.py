import csv
import gzip
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / 'results/math1/440092191603'
FULL_TABLE = 'all_triples_y_le_1e6_z_le_1e40.csv.gz'
COMPLETE_TABLE = 'products_complete_x_le_1224746912634.csv'


class PentagonalTablesTest(unittest.TestCase):
    def test_rejects_one_missing_row_outside_the_recomputed_ranges(self):
        with tempfile.TemporaryDirectory() as directory:
            bundle = Path(directory)
            for name in ('verify.py', 'pent.py', COMPLETE_TABLE):
                shutil.copyfile(RESULT / name, bundle / name)
            with gzip.open(RESULT / FULL_TABLE, 'rt', newline='') as source:
                header, *rows = csv.reader(source)
            index = next(i for i, (x, y, z) in enumerate(rows)
                         if int(x) > 1_224_746_912_634 and int(y) > 1500 and int(z) > 2500)
            del rows[index]
            with gzip.open(bundle / FULL_TABLE, 'wt', newline='') as target:
                writer = csv.writer(target)
                writer.writerow(header)
                writer.writerows(rows)
            run = subprocess.run([sys.executable, 'verify.py'], cwd=bundle,
                                 capture_output=True, text=True)

        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn('expected 27308 rows in the full table', run.stdout)


if __name__ == '__main__':
    unittest.main()
