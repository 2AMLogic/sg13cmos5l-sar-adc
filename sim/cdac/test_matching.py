"""Checks of matching.py against cases with known answers."""

import pathlib
import sys
import unittest

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import matching as m  # noqa: E402

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "adc-model"))
import model  # noqa: E402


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
        graded = model.linearity(codes)
        self.assertGreater(graded["dnl"], 0.3)  # the case is far from ideal
        self.assertAlmostEqual(np.abs(dnl).max(), graded["dnl"], delta=0.04)
        self.assertAlmostEqual(np.abs(inl).max(), graded["inl"], delta=0.04)

    def test_split_as_drawn_fails_the_static_bounds_without_mismatch(self):
        nominal = m.split_nominal()
        self.assertAlmostEqual(nominal["max_dnl"], 2.116, delta=0.002)
        self.assertAlmostEqual(nominal["max_inl"], 4.099, delta=0.002)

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
