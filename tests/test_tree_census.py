import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / 'results/math1/316110258307'


class TreeCensusTest(unittest.TestCase):
    def test_exports_all_published_counts(self):
        flags = ['-X', 'int_max_str_digits=4300'] if hasattr(sys, 'get_int_max_str_digits') else []
        with (RESULT / 'tree_table.csv').open(newline='') as table:
            expected = list(csv.DictReader(table))
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'census.json'
            process = subprocess.run(
                [sys.executable, *flags, str(RESULT / 'tree.py'), str(output)],
                capture_output=True, text=True,
            )
            self.assertEqual(process.returncode, 0, process.stderr)
            rows = json.loads(output.read_text())

        self.assertEqual(len(rows), 51)
        self.assertEqual(len(process.stdout.splitlines()), len(rows))
        self.assertEqual(len(rows), len(expected))
        for actual, published in zip(rows, expected):
            with self.subTest(n=actual['n'], h=actual['h']):
                self.assertEqual((actual['n'], actual['h']), (int(published['n']), int(published['h'])))
                self.assertEqual(actual['aut_counted'], actual['formula'])
                self.assertEqual(len(actual['aut_counted']), int(published['digits_of_Aut']))
                self.assertTrue(actual['equal'])


if __name__ == '__main__':
    unittest.main()
