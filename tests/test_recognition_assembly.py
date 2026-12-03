"""The spectral recognition rebuild must preserve existing outputs on partial input."""
import csv
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


RESULT = Path(__file__).resolve().parents[1] / 'results/math2/440396931110'


class RecognitionAssemblyTest(unittest.TestCase):
    def test_incomplete_search_inputs_leave_outputs_intact(self):
        smaller = {str(n): {} for n in range(3, 8)}
        eight_nine, eight_ten = {}, {}
        with gzip.open(RESULT / 'witnesses.csv.gz', 'rt', newline='') as source:
            for row in csv.DictReader(source):
                target, order, host = row['G_graph6'], row['n'], int(row['host_order'])
                witness = {'N': host, 'H1': row['H1_contains_G_graph6'], 'H2': row['H2_avoids_G_graph6']}
                if order != '8':
                    smaller[order][target] = witness
                elif host <= 9:
                    eight_nine[target] = witness
                elif host == 10:
                    eight_ten[target] = witness

        omitted, _ = eight_ten.popitem()
        duplicate, witness = next(iter(eight_nine.items()))
        for late in (eight_ten, {**eight_ten, duplicate: witness}):
            with self.subTest(omitted=omitted, duplicate=duplicate in late), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                shutil.copy(RESULT / 'assemble.py', directory)
                for name, data in (('search_N9.json', smaller), ('search8_N9.json', eight_nine), ('search8_N10.json', late)):
                    (directory / name).write_text(json.dumps({'witnesses': data}), encoding='utf-8')
                outputs = [directory / 'witnesses.csv.gz', directory / 'summary.json']
                for output in outputs:
                    output.write_bytes(b'previous output')
                run = subprocess.run([sys.executable, 'assemble.py'], cwd=directory, capture_output=True, text=True)
                self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
                self.assertIn('Incomplete spectral recognition witnesses', run.stderr)
                self.assertTrue(all(output.read_bytes() == b'previous output' for output in outputs))


if __name__ == '__main__':
    unittest.main()
