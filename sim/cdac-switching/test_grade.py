"""The grader and trial monitors against faulty inputs (issue #16). No PDK; the
waveform control needs ngspice and is skipped without it.

    python3 sim/cdac-switching/test_grade.py
"""

import gzip
import hashlib
import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
_SPEC = importlib.util.spec_from_file_location("cdac_switching_grade", HERE / "grade.py")
grade = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(grade)
mt, L = grade.mt, grade.L


def ideal_slow(gain=0.85):
    """Settled top-plate voltages of a circuit that drives the intended levels."""
    return {f"c{c}_t{j}_s": gain * (word - mt.conversions()[c] - 0.5) * grade.LSB
            for c in grade.CONVS
            for j, word in enumerate(mt.trial_words(mt.conversions()[c])[0])}


def identified(bench, circuit="c0"):
    """The environment block `klt sim` writes for a bench deck and its include."""
    deck = hashlib.sha256(mt.netlist(bench)[0].encode()).hexdigest()
    return {"netlist_closure": [{"sha256": deck}, {"sha256": circuit}]}


class FailedCorners(unittest.TestCase):
    def load(self, last_status="pass", last_value=1.0):
        names = [m["name"] for m in mt.measurements("ref0")]
        points = grade.expected_points(mt.request("ref0")["corners"])
        corners = [{"corner_id": name, "process": process, "supply_v": {"vdd": vdd},
                    "temperature_c": temp, "status": "pass",
                    "measurements": [{"name": n, "value": 1.0} for n in names]}
                   for name, (process, vdd, temp) in points.items()]
        corners[-1]["status"] = last_status
        corners[-1]["measurements"][0]["value"] = last_value
        with tempfile.TemporaryDirectory() as tmp:
            with gzip.open(pathlib.Path(tmp) / "ref0.report.json.gz", "wt") as handle:
                json.dump({"corners": corners, "environment": identified("ref0")}, handle)
            return grade.load(pathlib.Path(tmp), "ref0")

    def test_all_passing(self):
        _, good, bad = self.load()
        self.assertEqual((len(good), bad), (grade.GRID, []))

    def test_errored_corner_with_every_value_is_rejected(self):
        for kwargs in ({"last_status": "error"}, {"last_value": float("nan")},
                       {"last_value": float("inf")}, {"last_value": None}):
            _, good, bad = self.load(**kwargs)
            self.assertNotIn("sf/1.320V/125C", good, kwargs)
            self.assertEqual((len(good), len(bad)), (grade.GRID - 1, 1), kwargs)


class Identity(unittest.TestCase):
    def test_report_of_another_bench_is_refused(self):
        with self.assertRaisesRegex(ValueError, "not made with the drive deck"):
            grade.circuit_of({"environment": identified("ref0")}, "drive")
        with self.assertRaisesRegex(ValueError, "does not identify"):
            grade.circuit_of({"environment": {}}, "drive")
        self.assertEqual(grade.circuit_of({"environment": identified("drive")}, "drive"), "c0")

    def test_benches_of_different_circuits_are_not_combined(self):
        with tempfile.TemporaryDirectory() as tmp:
            for bench, circuit in (("slow", "c0"), ("ref0", "c1")):
                with gzip.open(pathlib.Path(tmp) / f"{bench}.report.json.gz", "wt") as handle:
                    json.dump({"corners": [], "environment": identified(bench, circuit)}, handle)
            with self.assertRaisesRegex(ValueError, "different circuits"):
                grade.render(pathlib.Path(tmp))


class SettlingAllocation(unittest.TestCase):
    def test_reservation_covers_the_worst_drive5_corner_at_the_strobe(self):
        records = pathlib.Path(__file__).with_name("records")
        points = {"slow": {}, "drive5": {}}
        circuits = set()
        for name in ("20261230-isolated-well-grid", "20261231-operating-grid-completion"):
            for bench, accumulated in points.items():
                report, samples, _ = grade.load(records / name, bench)
                circuits.add(grade.circuit_of(report, bench))
                self.assertTrue(accumulated.keys().isdisjoint(samples))
                accumulated.update(samples)
        self.assertEqual(len(circuits), 1)
        self.assertEqual(len(points["slow"]), grade.GRID)
        self.assertEqual(points["drive5"].keys(), points["slow"].keys())

        for corner, slow in points["slow"].items():
            with self.subTest(corner=corner):
                self.assertIsNone(grade.baseline_fault(slow))
                errors = grade.errors(points["drive5"][corner], slow, "a")
                measured = grade.rms(errors.values()) * grade.LSB
                self.assertLessEqual(measured, grade.adc_params.REFERENCE_SETTLING_ALLOWANCE)


class Baseline(unittest.TestCase):
    def test_intended_levels_pass(self):
        self.assertIsNone(grade.baseline_fault(ideal_slow()))

    def test_probe_values_pass(self):
        """The one-corner probe record: full-scale input, code 512's first words."""
        for word, d in ((512, -0.84791), (768, -0.42312), (640, -0.63551)):
            want = word - 1023 - 0.5
            got = d / (0.84791 / mt.vdiff(1023)) / grade.LSB
            self.assertLess(abs(got - want), grade.BASE_LSB)

    def test_plates_stuck_at_vcm_are_rejected(self):
        slow = ideal_slow()
        stuck = {k: slow[f"{k.split('_')[0]}_t0_s"] for k in slow}
        self.assertEqual(grade.errors(
            {k.replace("_s", "_a"): v for k, v in stuck.items()}, stuck, "a")[(1, 0)], 0)
        self.assertIn("expected", grade.baseline_fault(stuck))


@unittest.skipUnless(shutil.which("ngspice"), "needs ngspice")
class TrialPulse(unittest.TestCase):
    def run_monitor(self, extra=()):
        _, edges, end = mt.netlist("ref0")
        pulses = [(edges[c * mt.CYCLES + mt.SAMPLE_CYCLES] + mt.TCQ + 2e-9,
                   edges[c * mt.CYCLES + mt.CYCLES - 2] + mt.TCQ)
                  for c in range(len(mt.conversions()))]
        pulses = sorted(pulses + list(extra))
        points = [(0.0, 0.0)]
        for a, b in pulses:
            points += [(a, 0.0), (a + mt.EDGE, 1.2), (b, 1.2), (b + mt.EDGE, 0.0)]
        meas = [m["spice"] for m in mt.measurements("ref0") if m["name"].startswith("trial_")]
        deck = ["trial monitor", "Vv vddr 0 1.2", f"Vt trial 0 pwl({mt.pwl(points)})",
                *mt.trial_monitor(end - mt.TAIL), f".tran 200p {end:.9g} 0 200p", *meas, ".end"]
        with tempfile.TemporaryDirectory() as tmp:
            (pathlib.Path(tmp) / "deck.spice").write_text("\n".join(deck) + "\n")
            log = subprocess.run(["ngspice", "-b", "deck.spice"], cwd=tmp, check=False,
                                 capture_output=True, text=True, timeout=120).stdout
        values = {k: float(v) for k, v in re.findall(r"^(trial_\w+)\s*=\s*(\S+)", log, re.M)}
        self.assertEqual(len(values), len(meas), log)
        fast = {m["name"]: 0.0 for m in mt.measurements("ref0")}
        fast.update(values)
        return grade.switching(fast)["trial_ok"]

    def test_scheduled_pulses_pass(self):
        self.assertTrue(self.run_monitor())

    def test_control_extra_pulse_in_the_trailing_idle_fails(self):
        self.assertFalse(self.run_monitor([(397e-9, 398e-9)]))

    def test_control_extra_pulse_in_an_earlier_conversion_fails(self):
        self.assertFalse(self.run_monitor([(110e-9, 111e-9)]))


class SwitchTerminals(unittest.TestCase):
    def test_stress_pairs_follow_the_instantiated_pins(self):
        line = next(x for x in mt.side("p") if x.startswith("XMin_p_t01 "))
        d, g, s, _ = line.split()[1:5]
        exprs = {m["name"]: m.get("expr") for m in mt.measurements("ref0")}
        self.assertEqual((d, g, s), ("in_p", "g_p", "bp_p_t01"))
        self.assertEqual(exprs["sw_vgs_p_t01"], f"vecmax(abs(v({g})-v({s})))")
        self.assertEqual(exprs["sw_vgd_p_t01"], f"vecmax(abs(v({g})-v({d})))")

    def test_release_watches_both_terminals_and_reports_the_last_plate(self):
        top = mt.netlist("ref0")[0]
        self.assertIn("Bov_ip_t01 ov_ip_t01 0 V=v(g_p)-min(v(in_p),v(bp_p_t01))", top)
        self.assertIn("Bov_cp ov_cp 0 V=v(g_pc)-min(v(vcmn),v(top_p))", top)
        fast = {m["name"]: 0.0 for m in mt.measurements("ref0")}
        fast["tinput_n_b4_2"] = 1e-9
        result = grade.switching(fast)
        self.assertEqual(result["limit"]["n"], (1e-9, "b4"))
        self.assertEqual(result["lag_max"], 1e-9)


if __name__ == "__main__":
    unittest.main()
