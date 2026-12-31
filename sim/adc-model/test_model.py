"""python3 -m unittest discover -s sim/adc-model"""

import math
import unittest
from itertools import takewhile
from pathlib import Path

import budget
import model
import params as p
import run

GRID = model.ramp(per_code=4)


def codes(**kwargs):
    comp = model.Comparator(**kwargs)
    return [model.convert(v, comp) for v in GRID]


class Ideal(unittest.TestCase):
    def test_matches_quantizer(self):
        self.assertEqual(codes(), [(model.ideal_quantizer(v), []) for v in GRID])

    def test_fft_finds_a_planted_spur(self):
        n = 64
        x = [math.sin(2 * math.pi * 5 * i / n) + 0.01 * math.sin(2 * math.pi * 15 * i / n)
             for i in range(n)]
        m = model.spectrum_metrics(x, cycles=5)
        self.assertAlmostEqual(m["sfdr"], 40.0, places=6)
        self.assertAlmostEqual(m["sndr"], 40.0, places=6)


class Impairments(unittest.TestCase):
    def test_offset_shifts_with_its_sign(self):
        for offset in (8 * p.LSB, -8 * p.LSB):
            expected = [(model.ideal_quantizer(v + offset), []) for v in GRID]
            self.assertEqual(codes(offset=offset), expected)

    def test_seeded_noise_repeats(self):
        first = codes(noise=0.5e-3, seed=7)
        self.assertEqual(first, codes(noise=0.5e-3, seed=7))
        self.assertNotEqual(first, codes(noise=0.5e-3, seed=8))
        self.assertNotEqual(first, codes())

    def test_delay_inside_window_changes_nothing(self):
        self.assertEqual(codes(delay=p.T_WINDOW), codes())

    def test_late_decision_is_flagged_and_drops_the_bit(self):
        late = list(reversed(range(p.BITS)))
        self.assertEqual(model.convert(0.9, model.Comparator(delay=p.T_WINDOW * 1.01)),
                         (0, late))

    def test_small_overdrive_alone_can_be_late(self):
        comp = model.Comparator(delay=2.0e-9, tau=250e-12)
        _, late = model.convert(1e-9, comp)  # MSB overdrive of 1 nV
        self.assertEqual(late, [p.BITS - 1])


class Graders(unittest.TestCase):
    def test_every_recorded_claim(self):
        results = {name: run.run_case(**kw) for name, kw in run.CASES}
        for description, ok in run.checks(results):
            self.assertTrue(ok, description)

    def test_stuck_output_reports_no_metrics(self):
        stuck = [0] * p.RECORD
        self.assertTrue(math.isnan(model.spectrum_metrics(stuck)["sndr"]))
        self.assertTrue(math.isnan(model.linearity(stuck)["inl"]))

    def test_sfdr_uses_every_seed_at_each_point(self):
        # DR-0001's 25 MS/s behavioral example. The mean crosses the stretch limit.
        runs = run.sfdr_seed_example(25e6)
        self.assertEqual([round(value, 3) for value in runs], [72.581, 71.996, 71.730])
        self.assertGreater(sum(runs) / len(runs), 72.0)
        self.assertFalse(model.sfdr_passes(runs, 72.0))
        self.assertTrue(model.sfdr_passes(runs, 66.0))
        self.assertTrue(model.sfdr_passes([72.0] * 3, 72.0))
        self.assertFalse(model.sfdr_passes([72.0] * 2, 72.0))
        self.assertFalse(model.sfdr_passes([72.0] * 3 + [math.nan], 72.0))


class Budget(unittest.TestCase):
    def test_closes_and_checked_in_file_is_current(self):
        result = budget.compute()
        self.assertGreater(result["margin"], 0)
        self.assertGreaterEqual(result["max_comparator_noise"],
                                p.ALLOC_RANDOM[p.COMPARATOR_NOISE_KEY])
        self.assertEqual(budget.OUTPUT.read_text(), budget.render())

    def test_pin_limits_fit_the_converter_allocations_at_both_source_loads(self):
        fixtures = {10.15312e-12: (0.42e-3, 12.6e-3, 80e-6),
                    12e-12: (0.35e-3, 10.7e-3, 70e-6)}
        self.assertCountEqual(p.COMPARATOR_SOURCE_CAPS, fixtures.keys())
        allocations = (p.ALLOC_RANDOM[p.COMPARATOR_NOISE_KEY], p.COMPARATOR_OFFSET,
                       p.ALLOC_DETERMINISTIC[p.COMPARATOR_RESIDUAL_KEY])
        for source_cap, expected in fixtures.items():
            with self.subTest(source_cap=source_cap):
                # Signal charge stays fixed when wiring adds load to the same array.
                transfer = p.ARRAY_TRANSFER * p.C_TOP / (source_cap + p.C_IN_MAX)
                referral = budget.input_referral(source_cap)
                self.assertAlmostEqual(transfer * referral, 1.0, places=12)
                limits = budget.comparator_pin_limits(referral)
                for pin, published, allocation in zip(limits, expected, allocations, strict=True):
                    self.assertAlmostEqual(pin, published, places=12)
                    self.assertLessEqual(pin / transfer, allocation)
                noise, offset, residual = expected
                budget_row = (f"| {source_cap * 1e12:.2f} | {1 / transfer:.4f} | "
                              f"{noise * 1e3:.2f} | {offset * 1e3:.1f} | {residual * 1e6:.0f} |")
                self.assertIn(budget_row, budget.render().splitlines())

    def test_comparator_requirement_quotes_the_bounds_in_source_load_order(self):
        doc = (budget.OUTPUT.parent / "comparator-requirement.md").read_text()
        self.assertIn("Bound (10.15 pF / 12 pF where paired)", doc)
        for row, bound in (("R1", "0.42 / 0.35 mV"), ("R2", "12.6 / 10.7 mV"),
                           ("R8", "80 / 70 µV")):
            requirement = next(line for line in doc.splitlines() if line.startswith(f"| {row} |"))
            self.assertIn(f"<= {bound} |", requirement)


class TargetSpec(unittest.TestCase):
    root = Path(__file__).resolve().parents[2]
    spec = root / "spec" / "target-spec.md"
    target_header = "| Parameter | Target | Stretch | Status |"
    conditions_header = "| Row | Supply | Temperature | Corners | Load | Netlist |"

    @staticmethod
    def table(path, header):
        lines = path.read_text().splitlines()
        return list(takewhile(lambda line: line.startswith("|"), lines[lines.index(header):]))

    def test_readme_mirrors_target_table(self):
        self.assertEqual(self.table(self.root / "README.md", self.target_header),
                         self.table(self.spec, self.target_header))

    def test_stretch_is_graded_at_every_pvt_point(self):
        text = self.spec.read_text()
        rate = next(l for l in text.splitlines() if l.startswith("| Sampling rate |"))
        self.assertIn("25 MS/s at every PVT point", rate)
        dynamic = next(l for l in text.splitlines() if l.startswith("| Stretch ("))
        self.assertIn("| those of the test-conditions table |", dynamic)

    def test_jitter_grades_use_phase_independent_error_in_both_columns(self):
        spec = self.spec.read_text()
        for fs, vref, sigma_t in ((p.FS, p.VREF, p.CLOCK_JITTER), (25e6, 1.08, 5e-12)):
            with self.subTest(fs=fs):
                peak = vref * 10 ** (p.TONE_DBFS / 20)
                fin = fs * p.CYCLES / p.RECORD
                shift = 2 * math.pi * fin * sigma_t
                phases = [2 * math.pi * p.CYCLES * n / p.RECORD for n in range(p.RECORD)]
                # Average equally likely early/late samples at every phase of the sine.
                power = sum((peak * (math.sin(t + dt) - math.sin(t))) ** 2
                            for t in phases for dt in (-shift, shift)) / (2 * p.RECORD)
                predicted = budget.jitter_rms(peak / math.sqrt(2), fin, sigma_t)
                self.assertAlmostEqual(math.sqrt(power), predicted, delta=1e-10)
                self.assertIn(f"{predicted * 1e3:.3f} mV rms", spec)

    def test_periodic_jitter_witness_exceeds_the_random_clock_estimate(self):
        fin = p.FS * p.CYCLES / p.RECORD
        samples = []
        for n in range(p.RECORD):
            phase = 2 * math.pi * n / p.RECORD
            dt = math.sqrt(2) * p.CLOCK_JITTER * math.cos(phase)
            samples.append(p.AMPLITUDE * math.sin(p.CYCLES * phase + 2 * math.pi * fin * dt))
        # Parseval with the same DC and fundamental exclusions as the spec FFT.
        spectrum = model.fft(samples)
        for k in (0, p.CYCLES, p.RECORD - p.CYCLES):
            spectrum[k] = 0
        residual = math.sqrt(sum(abs(x) ** 2 for x in spectrum)) / p.RECORD
        self.assertAlmostEqual(residual * 1e3, 0.26175, places=5)
        self.assertGreater(residual, budget.compute()["jitter"])

    def test_tone_common_mode_window_matches_the_swing(self):
        # Pins inside the references: |diff| <= VREF - 2*|common mode - VMID|.
        windows = [math.floor((v - v * 10 ** (p.TONE_DBFS / 20)) / 2 * 1e4) / 10
                   for v in (1.08, 1.20, 1.32)]  # rounded down, in mV
        quoted = " / ".join(f"{w:.1f}" for w in windows)
        self.assertIn(f"{quoted} mV", self.spec.read_text())

    def test_comparator_pin_common_mode_range_follows_the_tolerances(self):
        # First decision: top = VCM + a*(VCM - Vin_cm), every bottom plate on VCM.
        text = self.spec.read_text()
        a, tol, seen = p.ARRAY_TRANSFER, 0.050, []
        for vdd in (1.08, 1.20, 1.32):
            vmid = vdd / 2
            pins = [vcm + a * (vcm - (vcm + e))
                    for vcm in (vmid - tol, vmid + tol) for e in (-tol, tol)]
            seen += pins
            self.assertIn(f"| {vdd:.2f} V | {min(pins):.3f} V | {max(pins):.3f} V |", text)
        quoted = f"{min(seen):.3f} to {max(seen):.3f} V"
        self.assertIn(f"The range is {quoted}", text)
        # The gap stays visible while the requirement covers less than the range.
        self.assertTrue(min(seen) < 0.50 and max(seen) > 0.70)
        row = next(l for l in text.splitlines() if l.startswith("| Comparator requirement | Noise"))
        self.assertIn("Not qualified over the full pin common-mode range", row)

    def test_each_target_has_one_set_of_test_conditions(self):
        targets = self.table(self.spec, self.target_header)[2:]
        conditions = self.table(self.spec, self.conditions_header)[2:]
        self.assertTrue(targets)
        self.assertCountEqual([row.split("|", 2)[1].strip() for row in targets],
                              [row.split("|", 2)[1].strip() for row in conditions])


if __name__ == "__main__":
    unittest.main()
