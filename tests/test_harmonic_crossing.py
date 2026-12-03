from fractions import Fraction
from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'results/math1/713361938007'))
from harm import ONE, crossing_j2, small_range


class HarmonicCrossingTest(unittest.TestCase):
    def test_crossing_at_first_index_of_chunk(self):
        base = 1_000_000
        checkpoints = small_range(base + 3, 2, checkpoints=range(base, base + 4))['checkpoints']
        base_lo, base_hi = checkpoints[base][1]

        for offset, chunk in ((1, 500_000), (3, 500_001), (3, 500_002)):
            with self.subTest(offset=offset, chunk=chunk):
                expected = base + offset
                before_hi = Fraction(checkpoints[expected - 1][1][1], ONE)
                at_lo, at_hi = (Fraction(value, ONE) for value in checkpoints[expected][1])
                self.assertLess(before_hi, at_lo)
                threshold = (before_hi + at_lo) / 2

                result = crossing_j2(threshold, base, base_lo, base_hi, expected,
                                     chunk=chunk)

                self.assertEqual(result['n_star'], expected)
                self.assertGreater(result['below'], 0)
                self.assertGreater(result['above'], 0)
                self.assertLessEqual(result['h2_lo'], at_lo)
                self.assertGreaterEqual(result['h2_hi'], at_hi)


if __name__ == '__main__':
    unittest.main()
