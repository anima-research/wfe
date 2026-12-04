import itertools
import math
import py_compile
import unittest
from pathlib import Path

from paper.aggregation import kendall_tau_b, spearman_rho


class TestSpearmanAndKendall(unittest.TestCase):
    def test_spearman_perfect_monotone(self):
        x = [1.0, 2.0, 3.0, 4.0, 5.0]
        y = [10.0, 20.0, 30.0, 40.0, 50.0]
        self.assertAlmostEqual(spearman_rho(x, y), 1.0, places=12)
        self.assertAlmostEqual(spearman_rho(x, list(reversed(y))), -1.0, places=12)

    def test_spearman_ties_order_invariance(self):
        # Input with ties in both arrays — must be invariant under any simultaneous permutation
        x = [1.0, 1.0, 2.0, 2.0, 3.0]
        y = [10.0, 20.0, 20.0, 30.0, 30.0]
        baseline = spearman_rho(x, y)
        self.assertFalse(math.isnan(baseline))

        # Check exact hand-computed Pearson on average midranks:
        # r1 = [1.5, 1.5, 3.5, 3.5, 5.0], mean=3.0, centered=[-1.5, -1.5, 0.5, 0.5, 2.0] -> sum sq = 9.0
        # r2 = [1.0, 2.5, 2.5, 4.5, 4.5], mean=3.0, centered=[-2.0, -0.5, -0.5, 1.5, 1.5] -> sum sq = 9.0
        # num = (-1.5)(-2.0) + (-1.5)(-0.5) + (0.5)(-0.5) + (0.5)(1.5) + (2.0)(1.5) = 3.0 + 0.75 - 0.25 + 0.75 + 3.0 = 7.25
        self.assertAlmostEqual(baseline, 7.25 / 9.0, places=12)

        pairs = list(zip(x, y))
        for perm in itertools.permutations(pairs):
            px = [p[0] for p in perm]
            py = [p[1] for p in perm]
            self.assertAlmostEqual(spearman_rho(px, py), baseline, places=12)

    def test_spearman_constant_and_short(self):
        self.assertTrue(math.isnan(spearman_rho([1.0, 1.0, 1.0], [1.0, 2.0, 3.0])))
        self.assertTrue(math.isnan(spearman_rho([1.0, 2.0], [2.0, 3.0])))
        with self.assertRaises(ValueError):
            spearman_rho([1.0, 2.0, 3.0], [1.0, 2.0])

    def test_kendall_tau_b(self):
        self.assertAlmostEqual(kendall_tau_b([1, 2, 3, 4], [1, 2, 3, 4]), 1.0, places=12)
        self.assertAlmostEqual(kendall_tau_b([1, 2, 3, 4], [4, 3, 2, 1]), -1.0, places=12)

        # With ties: x=[1,1,2,3], y=[1,2,2,3]
        # Pairs (i,j):
        # (0,1): dx=0, dy=1 -> T_x
        # (0,2): dx=1, dy=1 -> C
        # (0,3): dx=2, dy=2 -> C
        # (1,2): dx=1, dy=0 -> T_y
        # (1,3): dx=2, dy=1 -> C
        # (2,3): dx=1, dy=1 -> C
        # C=4, D=0, T_x=1, T_y=1 -> 4 / sqrt(5 * 5) = 0.8
        self.assertAlmostEqual(kendall_tau_b([1, 1, 2, 3], [1, 2, 2, 3]), 0.8, places=12)

        # Order invariance with ties
        x = [1, 1, 2, 3]
        y = [1, 2, 2, 3]
        for perm in itertools.permutations(zip(x, y)):
            self.assertAlmostEqual(
                kendall_tau_b([p[0] for p in perm], [p[1] for p in perm]),
                0.8,
                places=12,
            )

        self.assertTrue(math.isnan(kendall_tau_b([2, 2, 2], [1, 2, 3])))
        self.assertTrue(math.isnan(kendall_tau_b([1], [1])))

    def test_precompute_landscape_compiles(self):
        script = Path(__file__).resolve().parent.parent / "scripts" / "precompute_landscape.py"
        py_compile.compile(str(script), doraise=True)


if __name__ == "__main__":
    unittest.main()
