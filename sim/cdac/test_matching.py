"""Checks of matching.py against cases with known answers."""

import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import matching as m  # noqa: E402


def ideal(name):
    return m.units(name)[:, None]


class MatchingTest(unittest.TestCase):
    def test_mismatch_leaves_room_for_reference_settling(self):
        _, bound_lsb = m.BOUNDS["budget_inl_rms"]
        mismatch = bound_lsb * m.params.LSB
        self.assertGreater(mismatch, 0)
        self.assertAlmostEqual(mismatch + m.params.REFERENCE_SETTLING_ALLOWANCE,
                               m.params.ALLOC_DETERMINISTIC[m.params.CDAC_KEY], places=12)

    def test_ideal_arrays_are_linear(self):
        for name in m.ARRAYS:
            dnl, inl = m.linearity(name, ideal(name), ideal(name))
            self.assertEqual(dnl.shape[0], 1022)
            self.assertLess(np.abs(dnl).max(), 1e-9, name)
            self.assertLess(np.abs(inl).max(), 1e-9, name)

    def test_matches_a_bit_by_bit_conversion_of_a_ramp(self):
        # Independent path: convert a dense ramp one bit at a time on a badly
        # mismatched binary array and grade it with the behavioral model.
        rng = np.random.default_rng(7)
        u = ideal("binary")
        p, n = (u * (1 + 0.08 * rng.standard_normal(u.shape) / np.sqrt(u)) for _ in "pn")
        weights = 256 * (p[:9, 0] / p.sum() + n[:9, 0] / n.sum())  # LSB
        codes = []
        for v in (np.arange(-544 * 64, 544 * 64) + 0.5) / 64:  # LSB
            decision = v >= 0
            code, level = int(decision), 0.0
            for w in weights:
                level += w if decision else -w
                decision = v >= level
                code = 2 * code + int(decision)
            codes.append(code)
        dnl, inl = m.linearity("binary", p, n)
        # Samples below each transition into codes 1..1023, then the spec's fit.
        edges = np.cumsum(np.bincount(codes, minlength=1024))[:-1].astype(float)
        k = np.arange(edges.size)
        slope, offset = np.polyfit(k, edges, 1)
        graded_dnl = np.abs(np.diff(edges) / slope - 1).max()
        graded_inl = np.abs((edges - offset) / slope - k).max()
        self.assertGreater(graded_dnl, 0.3)  # the case is far from ideal
        self.assertAlmostEqual(np.abs(dnl).max(), graded_dnl, delta=0.04)
        self.assertAlmostEqual(np.abs(inl).max(), graded_inl, delta=0.04)

    def test_static_grade_uses_the_best_fit_line(self):
        # DR-0003's study, seed 3, batches of 250: zero-based draw 1033 fails
        # INL < 1.0 LSB on an end-point line and passes on the specified fit.
        rng = np.random.default_rng(m.SEED)
        u = ideal("segmented")
        for _ in range(1033 // 250 + 1):
            sides = [u * (1 + 0.029 * rng.standard_normal((u.size, 250)) / np.sqrt(u))
                     for _ in range(2)]
        _, inl = m.linearity("segmented", *(side[:, [1033 % 250]] for side in sides))
        self.assertAlmostEqual(np.abs(inl).max(), 0.8731, delta=5e-4)
        endpoint = inl - np.linspace(inl[0], inl[-1], inl.shape[0])
        self.assertAlmostEqual(np.abs(endpoint).max(), 1.033, delta=2e-3)

    def test_split_as_drawn_fails_the_static_bounds_without_mismatch(self):
        nominal = m.split_nominal()
        self.assertAlmostEqual(nominal["max_dnl"], 2.103, delta=0.002)
        self.assertAlmostEqual(nominal["max_inl"], 2.163, delta=0.002)

    def test_binary_worst_code_sigma(self):
        # Major carry of a differential 512-unit-per-side array: the step is
        # c256 - (rest), variance ~ (511 + 256) units per side, two sides.
        sigma = 0.01
        rng = np.random.default_rng(1)
        u = ideal("binary")
        sides = [u * (1 + sigma * rng.standard_normal((u.size, 4000)) / np.sqrt(u)) for _ in "pn"]
        dnl, _ = m.linearity("binary", *sides)
        # The largest carry is beside mid-scale: 256 units against the 255
        # below them. Its DNL is the widest-spread code of the array.
        measured = dnl.std(axis=1).max()
        self.assertAlmostEqual(measured / (sigma * np.sqrt(511 / 2)), 1.0, delta=0.1)


if __name__ == "__main__":
    unittest.main()
