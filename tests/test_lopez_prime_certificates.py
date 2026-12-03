from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / 'results/math1/439396758105'
TABLE = 'hardest_primes.csv'


class LopezPrimeCertificatesTest(unittest.TestCase):
    def test_requires_forty_distinct_certificates(self):
        header, *rows = (RESULT / TABLE).read_text().splitlines()
        for name, certificates in (
            ('one certificate', rows[:1]),
            ('duplicate among the first forty', rows[:39] + [rows[0]] + rows[40:]),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                bundle = Path(directory)
                for filename in ('verify.py', 'es_ab.py', 'sieve_summary.json'):
                    shutil.copyfile(RESULT / filename, bundle / filename)
                (bundle / TABLE).write_text('\n'.join([header, *certificates]) + '\n')
                run = subprocess.run([sys.executable, 'verify.py'], cwd=bundle,
                                     capture_output=True, text=True)

                self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
                self.assertIn('expected 40 distinct prime certificates', run.stderr)


if __name__ == '__main__':
    unittest.main()
