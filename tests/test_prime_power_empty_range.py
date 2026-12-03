"""Run with the result dependencies installed: python -m unittest discover -s tests -p test_prime_power_empty_range.py."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np


SIEVE = Path(__file__).resolve().parents[1] / "results" / "math3" / "441709986802" / "ppsieve.py"


class EmptyPrimePowerRangeTest(unittest.TestCase):
    def test_bounds_with_no_prime_powers(self):
        with tempfile.TemporaryDirectory() as directory:
            for bound in range(5):
                with self.subTest(bound=bound):
                    run = subprocess.run([sys.executable, str(SIEVE), str(bound)], cwd=directory,
                                         capture_output=True, text=True)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    missing = list(range(bound))
                    self.assertIn(f"not a sum of 2..5 prime powers: {missing}", run.stdout)
                    largest = bound - 1 if bound > 1 else None
                    self.assertIn(f"prime powers: {max(0, bound - 1)} largest: {largest}", run.stdout)
                    saved = np.load(Path(directory) / f"X4_M{bound}.npy")
                    self.assertEqual(saved.tolist(), missing)
