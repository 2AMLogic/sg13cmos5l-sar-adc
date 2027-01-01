"""Tool-free checks of spec/comparator-requirement-interpretation.md (issues #32, #34).

    python3 -m unittest discover -s verification
"""

import math
import unittest
from fractions import Fraction
from pathlib import Path

import check_comparator_bench as bench

SPEC = Path(__file__).resolve().parents[1] / "spec"
NOTE = (SPEC / "comparator-requirement-interpretation.md").read_text()
REQUIREMENT = (SPEC / "comparator-requirement.md").read_text()
GRID = [(vdd, cm) for vdd in bench.SUPPLIES for cm in bench.COMMON_MODES]


class TestFullOverdrive(unittest.TestCase):
    def test_nominal_and_low_supply_with_high_common_mode(self):
        volts, limit = bench.full_overdrive(1.20, 0.60)
        self.assertEqual((round(volts, 4), limit), (1.0222, "array"))
        volts, limit = bench.full_overdrive(1.08, 0.70)
        self.assertEqual((round(volts, 4), limit), (0.76, "VDD"))
        self.assertAlmostEqual(bench.pins(0.70, volts)[0], 1.08)

    def test_range_over_the_campaign_grid(self):
        values = [bench.full_overdrive(vdd, cm)[0] for vdd, cm in GRID]
        self.assertEqual((round(min(values), 4), round(max(values), 4)), (0.76, 1.1244))

    def test_pins_stay_inside_the_rails_and_the_first_step_is_never_limited(self):
        for vdd, cm in GRID:
            with self.subTest(vdd=vdd, cm=cm):
                high, low = bench.pins(cm, bench.full_overdrive(vdd, cm)[0])
                self.assertLessEqual(high, vdd + 1e-12)
                self.assertGreaterEqual(low, -1e-12)
                self.assertLess(bench.first_step(vdd), min(2 * cm, 2 * (vdd - cm)))

    def test_the_loaded_array_reaches_less_than_the_graded_value(self):
        self.assertEqual([round(g, 4) for g in bench.LOADED_GAINS], [0.8435, 0.7148])
        self.assertLess(max(bench.LOADED_GAINS), bench.GAIN)

    def test_each_trial_moves_the_last_toward_zero_by_the_dac_step(self):
        for n, level, following in bench.successive_trials():
            step = Fraction(1, 2**n) if level > 0 else -Fraction(1, 2**n)
            self.assertEqual(following, level - step)

    def test_full_scale_is_followed_by_the_same_sign(self):
        self.assertEqual(bench.largest_before_reversal(), Fraction(511, 1024))
        self.assertLess(bench.largest_before_reversal(), Fraction(1, 2))
        for code, sign in ((1023, 1), (0, -1)):
            first, second = bench.trial_levels(code)[:2]
            self.assertEqual(first, sign * Fraction(1023, 1024))
            self.assertEqual(second, sign * Fraction(511, 1024))


class TestR5(unittest.TestCase):
    def test_the_resistor_reverses_the_charge_only_verdict(self):
        for c_s, pin_mv, charge_mv in zip(bench.SOURCE_CAPS, (2.985, 2.833), (0.985, 0.833)):
            pin, charge = bench.peaks(*bench.PULSE, c_s)
            self.assertEqual((round(pin * 1e3, 3), round(charge * 1e3, 3)), (pin_mv, charge_mv))
            self.assertGreater(pin, bench.R5_LIMIT)
            self.assertLess(charge, bench.R5_LIMIT)

    def test_without_the_resistor_the_two_readings_agree(self):
        for c_s in bench.SOURCE_CAPS:
            pin, charge = bench.peaks(*bench.PULSE, c_s, r_s=0.0)
            self.assertEqual(pin, charge)

    def test_the_peak_is_of_the_sum_not_the_sum_of_the_peaks(self):
        # 20 uA falling linearly to zero in 1 ns: the same 10 fC, delivered early.
        times, currents = (0.0, 0.0, 1e-9), (0.0, 20e-6, 0.0)
        pin, charge = bench.peaks(times, currents, bench.SOURCE_CAPS[0])
        self.assertAlmostEqual(pin, 4.0e-3)  # all resistor, at the start
        self.assertAlmostEqual(charge, 10e-15 / bench.SOURCE_CAPS[0])  # at the end
        self.assertLess(pin, 20e-6 * bench.R_S + charge)

    def test_the_terms_keep_their_signs(self):
        # +10 uA for 1 ns, then -10 uA: just after the reversal the parts oppose.
        times, currents = (0.0, 0.0, 1e-9, 1e-9), (0.0, 10e-6, 10e-6, -10e-6)
        total, charge = bench.departures(times, currents, bench.SOURCE_CAPS[0])[-1]
        self.assertAlmostEqual(total, charge - 10e-6 * bench.R_S)
        self.assertLess(total, 0)
        self.assertGreater(charge, 0)


class TestR6(unittest.TestCase):
    RESIDUE = 50e-6

    def runs(self, c_s, step_without, step_with):
        start = -bench.full_overdrive(1.20, 0.60)[0]
        charge = self.RESIDUE * (c_s + bench.R9_LIMIT)
        return (bench.pin_after_step(start, step_with, c_s, residue_charge=charge),
                bench.pin_after_step(start, step_without, c_s))

    def test_the_pair_cancels_the_setting_error_and_keeps_the_residue(self):
        step = bench.full_overdrive(1.20, 0.60)[0] + 0.1e-3  # uncalibrated: aims at +0.1 mV
        for c_s in bench.SOURCE_CAPS:
            with_pulse, without = self.runs(c_s, step, step)
            self.assertLess(without, -8e-3)  # the setting error dwarfs the R8 limits
            self.assertAlmostEqual(with_pulse - without, self.RESIDUE, places=12)

    def test_calibrating_the_run_with_the_pulse_removes_the_residue(self):
        start, target = -bench.full_overdrive(1.20, 0.60)[0], 0.1e-3
        for c_s in bench.SOURCE_CAPS:
            span = (target - start) * (c_s + bench.R9_LIMIT)
            calibrated = span / c_s
            recalibrated = (span - self.RESIDUE * (c_s + bench.R9_LIMIT)) / c_s
            with_pulse, without = self.runs(c_s, calibrated, recalibrated)
            self.assertAlmostEqual(without, target, places=12)
            self.assertAlmostEqual(with_pulse - without, 0.0, places=12)
            with_pulse, without = self.runs(c_s, calibrated, calibrated)
            self.assertAlmostEqual(with_pulse - without, self.RESIDUE, places=12)

    def test_r8_takes_the_larger_sign_and_the_limit_of_its_source(self):
        self.assertEqual([round(limit * 1e6) for limit in bench.R8_LIMITS], [80, 70])
        total = bench.r8_sum((-30e-6, 45e-6), 20e-6, -10e-6)
        self.assertAlmostEqual(total, 75e-6)
        self.assertLess(total, bench.R8_LIMITS[0])
        self.assertGreater(total, bench.R8_LIMITS[1])
        self.assertAlmostEqual(bench.r8_sum((-45e-6, 30e-6), -20e-6, 10e-6), 75e-6)


class TestR9(unittest.TestCase):
    def test_a_planted_capacitance_is_recovered_from_the_pin_step(self):
        for c_s in bench.SOURCE_CAPS:
            for c_in in (60e-15, 100e-15, 140e-15):
                pin_step = 100e-3 * c_s / (c_s + c_in)
                found = bench.pin_capacitance(c_s, 100e-3, pin_step)
                self.assertAlmostEqual(found, c_in, places=20)

    def test_dividing_by_the_source_step_passes_a_pin_over_the_limit(self):
        c_s, c_in, source_step = bench.SOURCE_CAPS[0], 100.5e-15, 100e-3
        pin_step = source_step * c_s / (c_s + c_in)
        by_pin = bench.pin_capacitance(c_s, source_step, pin_step)
        by_source = by_pin * pin_step / source_step
        self.assertGreater(by_pin, bench.R9_LIMIT)
        self.assertLess(by_source, bench.R9_LIMIT)

    def test_a_same_direction_sweep_is_graded_inside_the_stated_range(self):
        self.assertEqual(bench.same_direction_spans(500), ((500, 550), [(450, 500)]))
        self.assertEqual(bench.same_direction_spans(600), ((550, 650), []))
        self.assertEqual(bench.same_direction_spans(700), ((650, 700), [(700, 750)]))

    def test_the_whole_sweep_can_hide_a_miss_inside_the_range(self):
        def charge(mv):  # 140 fF above 0.50 V and 40 fF below, in fF x mV
            return 140 * max(mv - 500, 0) + 40 * min(mv - 500, 0)

        def chord(low, high):
            return (charge(high) - charge(low)) / (high - low)

        graded, outside = bench.same_direction_spans(500)
        limit = bench.R9_LIMIT * 1e15
        self.assertEqual((chord(450, 550), chord(*graded), chord(*outside[0])), (90, 140, 40))
        self.assertLess(chord(450, 550), limit)
        self.assertGreater(chord(*graded), limit)


class TestR7(unittest.TestCase):
    def points(self, low, high, step=0.25):
        return [low + k * step for k in range(round((high - low) / step) + 1)]

    def test_each_probe_moves_from_its_own_pin_level(self):
        fo = bench.full_overdrive(1.20, 0.60)[0]
        for c_s in bench.SOURCE_CAPS:
            reference_step = bench.probe_step(-fo, 0, c_s)
            reused = bench.pin_after_step(fo, reference_step, c_s)
            self.assertAlmostEqual(reused, 2 * fo, delta=1e-12)
            # Include a residual pin error in each conditioned history.
            for start in (-fo, fo + 50e-6, -fo - 50e-6):
                with self.subTest(c_s=c_s, start=start):
                    target = 3e-6
                    step = bench.probe_step(start, target, c_s)
                    actual = bench.pin_after_step(start, step, c_s)
                    self.assertAlmostEqual(actual, target, delta=1e-12)

    def test_the_issue_example_gives_the_readings_the_comparator_quoted(self):
        (reference, (after_plus, after_minus)) = bench.R7_EXAMPLE
        self.assertEqual(bench.threshold_change(reference, after_plus), (3, 8))
        self.assertEqual(bench.threshold_change(reference, after_minus), (2, 10))
        self.assertEqual(bench.r7_bounds(reference, after_plus, after_minus), (3, 10))

    def test_the_comparators_worked_examples(self):
        self.assertEqual(bench.threshold_change((0, 10), (0, 10)), (0, 10))
        self.assertEqual(bench.threshold_change((0, 10), (20, 30)), (10, 30))
        self.assertEqual(bench.threshold_change((0, 10), (-30, -20)), (20, 40))

    def test_r7_requires_both_signs(self):
        with self.assertRaises(TypeError):
            bench.r7_bounds((0, 4), (7, 8))
        with self.assertRaises(TypeError):
            bench.r7_bounds((0, 4), after_minus=(-6, -2))

    def test_invalid_brackets_cannot_be_hidden_by_the_other_sign(self):
        for invalid in ((math.nan, math.nan), (math.nan, 4), (0, math.nan),
                        (-math.inf, 4), (0, math.inf), (4, 0), (4, 4)):
            for i in range(3):
                with self.subTest(invalid=invalid, history=i):
                    brackets = [(0, 4), (7, 8), (-6, -2)]
                    brackets[i] = invalid
                    with self.assertRaises(ValueError):
                        bench.r7_bounds(*brackets)

    def test_wide_brackets_give_only_diagnostic_bounds(self):
        self.assertEqual(bench.threshold_change((0, 4), (7, 12)), (3, 12))
        for i in range(3):
            with self.subTest(history=i):
                brackets = [(0, 4), (7, 8), (-6, -2)]
                brackets[i] = (7, 12)
                with self.assertRaises(ValueError):
                    bench.r7_bounds(*brackets)

    def test_width_limit_allows_endpoint_roundoff(self):
        # These decimal endpoints are 4 µV apart, just over 4 in binary64.
        bounds = bench.r7_bounds((0, 4), (7, 8), (-131.99, -127.99))
        self.assertEqual(bounds, (127.99, 135.99))
        with self.assertRaises(ValueError):
            bench.r7_bounds((0, 4), (7, 8), (-131.990001, -127.99))

    def test_the_bounds_hold_every_threshold_in_the_brackets_and_are_attained(self):
        for reference in ((0, 4), (-3, 1), (5, 9)):
            for conditioned in ((7, 8), (-6, -2), (-1, 3), (4, 8), (-2, 2)):
                with self.subTest(reference=reference, conditioned=conditioned):
                    low, up = bench.threshold_change(reference, conditioned)
                    magnitudes = [abs(t - r) for r in self.points(*reference)
                                  for t in self.points(*conditioned)]
                    self.assertLessEqual(low, min(magnitudes))
                    self.assertGreaterEqual(up, max(magnitudes))
                    self.assertAlmostEqual(low, min(magnitudes))
                    self.assertAlmostEqual(up, max(magnitudes))

    def test_the_uncertainty_is_at_most_the_two_bracket_widths(self):
        width = bench.BRACKET * 1e6
        for reference in ((0, 4), (-2, 2)):
            for conditioned in ((7, 11), (-6, -2), (-1, 3), (4, 8)):
                with self.subTest(reference=reference, conditioned=conditioned):
                    low, up = bench.threshold_change(reference, conditioned)
                    self.assertGreaterEqual(up - low, width)
                    self.assertLessEqual(up - low, 2 * width)
        self.assertEqual(bench.threshold_change((0, 4), (7, 11)), (3, 11))
        self.assertEqual(bench.threshold_change((0, 4), (-1, 3)), (0, 5))
        self.assertEqual(bench.threshold_change((0, 4), (7, 8)), (3, 8))

    def test_taking_the_larger_bound_of_each_sign_independently_is_sound(self):
        for after_plus in ((7, 8), (-1, 3), (0, 4)):
            for after_minus in ((-6, -2), (1, 5), (-3, 1)):
                with self.subTest(plus=after_plus, minus=after_minus):
                    low, up = bench.r7_bounds((0, 4), after_plus, after_minus)
                    larger = [max(abs(t - r), abs(u - r)) for r in self.points(0, 4)
                              for t in self.points(*after_plus)
                              for u in self.points(*after_minus)]
                    self.assertLessEqual(low, min(larger))
                    self.assertGreaterEqual(up, max(larger))

    def test_the_timeline_follows_the_fixture(self):
        t = bench.strobe_offsets()
        fixture = (bench.PERIOD, bench.HALF, bench.EDGE)
        self.assertEqual(fixture, (6.25e-9, 3.125e-9, 100e-12))
        ps = 1e-12
        self.assertEqual(t["s1"], -2 * bench.PERIOD)
        self.assertEqual(t["s2"], -bench.PERIOD)
        self.assertAlmostEqual(t["s1_end"], t["s1"] + bench.HALF, delta=ps)
        self.assertAlmostEqual(t["s2_end"], t["s2"] + bench.HALF, delta=ps)
        self.assertAlmostEqual(t["mid"], bench.EDGE / 2, delta=ps)
        self.assertAlmostEqual(t["r3"] - t["mid"], bench.R3_LIMIT, delta=ps)
        self.assertAlmostEqual(t["capture"], bench.HALF, delta=ps)
        self.assertAlmostEqual(t["capture"] - t["r3"], 1.075e-9, delta=ps)

    def test_illustrative_flip_crossings_depend_on_time_left_for_settling(self):
        t = bench.strobe_offsets()
        self.assertEqual(bench.crossing_overdrive(t["r3"]), 0.1e-3)
        # Both capture estimates extrapolate below R4's 10 µV fit range.
        at_capture = bench.crossing_overdrive(t["capture"])
        earlier = bench.crossing_overdrive(t["capture"] - 100e-12)
        self.assertAlmostEqual(2 * at_capture * 1e6, 2.71, places=2)
        self.assertAlmostEqual(2 * earlier * 1e6, 4.05, places=2)
        self.assertLess(earlier, 10e-6)

    def test_long_reset_scale_for_an_illustrative_exponential(self):
        self.assertAlmostEqual(bench.LONG_RESET / bench.HALF, 11)
        remaining = bench.residual_after(bench.LONG_RESET, bench.R4_LIMIT)
        self.assertLess(remaining, 1e-59)
        tau = bench.tau_leaving(0.01)
        self.assertGreater(tau, 29 * bench.R4_LIMIT)
        self.assertLess(tau, 31 * bench.R4_LIMIT)
        self.assertAlmostEqual(bench.residual_after(bench.LONG_RESET, tau), 0.01)
        self.assertLess(bench.residual_after(bench.HALF, bench.R4_LIMIT), 1e-5)


class TestNote(unittest.TestCase):
    def test_persistent_shift_enters_r8(self):
        bounds = bench.r7_bounds((0, 4), (30, 34), (0, 4))
        self.assertEqual(bounds, (26, 34))
        prose = " ".join(NOTE.split())
        self.assertIn("Only the disturbed-reset control gates R7", prose)
        self.assertIn(f"R7 contributes {bench.bracket_text(bounds)} µV to R8", prose)

    def test_capture_polarity_matches_the_latch_and_outputs(self):
        high, low = "≥ 90 %", "≤ 10 %"
        self.assertIn("| Decision | `lp` | `ln` | `dout` | `doutb` |", NOTE)
        for name, p, n in (("High", high, low), ("Low", low, high)):
            self.assertIn(f"| {name} | {p} | {n} | {p} | {n} |", NOTE)

    def test_tables_and_figures_match_the_script(self):
        for row in bench.overdrive_rows() + bench.r5_rows() + bench.r7_rows():
            self.assertIn(row, NOTE)
        prose = " ".join(NOTE.split())
        for figure in bench.prose_figures() + bench.r7_figures():
            self.assertIn(figure, prose)

    def test_the_requirement_still_says_what_the_note_reads(self):
        self.assertEqual((bench.R_S, bench.R5_LIMIT, bench.R9_LIMIT), (200.0, 2.4e-3, 100e-15))
        for text in (
            "Status: proposed",
            "rows hold from 0.50 to 0.70 V",
            "C_s = 10.15 pF and 12 pF; R_s = 200 ohm",
            "array settled and not switching from strobe edge to capture",
            "previous trial at full overdrive of the opposite sign",
            "each pin <= 2.4 mV",
            "`CLK` rise to decision, both source sizes, 0.1 mV and 100 mV overdrive",
            "A converter voltage limit, not a charge limit",
            "with and without a preceding strobe at full overdrive of the opposite sign",
            "2.0 ns after the next `CLK` rise",
            "after a full-overdrive decision of either sign",
            "| <= 80 / 70 µV |",
            ("| R9 | Input capacitance, each pin | <= 100 fF "
             "| Charge into the pin over the settled input range |"),
            ("| R7 | Reset memory, input-referred | see R8 | Change in the 50 % point "
             "after a full-overdrive decision of either sign, one period earlier "
             "| Incomplete reset in 3.125 ns |"),
            "Period 6.25 ns (160 MHz), high 3.125 ns, low 3.125 ns, edges 100 ps",
        ):
            self.assertIn(text, REQUIREMENT)


if __name__ == "__main__":
    unittest.main()
