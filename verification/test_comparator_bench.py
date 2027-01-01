"""Tool-free checks of spec/comparator-requirement-interpretation.md (issue #32).

    python3 -m unittest discover -s verification
"""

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


class TestNote(unittest.TestCase):
    def test_tables_and_figures_match_the_script(self):
        for row in bench.overdrive_rows() + bench.r5_rows():
            self.assertIn(row, NOTE)
        prose = " ".join(NOTE.split())
        for figure in bench.prose_figures():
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
        ):
            self.assertIn(text, REQUIREMENT)


if __name__ == "__main__":
    unittest.main()
