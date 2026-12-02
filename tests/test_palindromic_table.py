from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / 'results/math1/712416506302'
TABLE = 'table_m2_256.csv'


class PalindromicTableTest(unittest.TestCase):
    def test_rejects_table_missing_the_last_modulus(self):
        with tempfile.TemporaryDirectory() as directory:
            bundle = Path(directory)
            for name in ('verify.py', 'pal.py'):
                shutil.copyfile(RESULT / name, bundle / name)
            lines = (RESULT / TABLE).read_text().splitlines()
            (bundle / TABLE).write_text('\n'.join(lines[:-1]) + '\n')
            run = subprocess.run([sys.executable, 'verify.py'], cwd=bundle,
                                 capture_output=True, text=True)

        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn('one row for each modulus from 2 to 256', run.stdout)


if __name__ == '__main__':
    unittest.main()
