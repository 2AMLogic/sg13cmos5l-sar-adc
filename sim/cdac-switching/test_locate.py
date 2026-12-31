"""The waveform probe against faulty inputs (issue #16). No PDK, no ngspice.

    python3 sim/cdac-switching/test_locate.py
"""

import gzip
import json
import pathlib
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import patch

import grade as gr
import handover
import locate
import stress
from test_grade import identified

mt, L = locate.mt, locate.L
VDD = 1.2


def drive_waves(bench, move=None):
    """{"time", net: values}: one 1 ns pulse per expected rise, 2 ns after its edge.
    `move` = (net, from edge, to time) relocates one pulse."""
    edges = mt.netlist(bench)[1]
    pulses = {n: [edges[k] + 2e-9 for k in rows] for n, rows in locate.expected_pulses().items()}
    if move:
        net, k, to = move
        pulses[net].remove(edges[k] + 2e-9)
        pulses[net].append(to)
    marks = sorted({0.0, edges[-1] + 20e-9}
                   | {t + d for ts in pulses.values() for t in ts for d in (-1e-12, 0, 1e-9, 1.001e-9)})
    w = {"time": marks}
    for net, ts in pulses.items():
        w[net] = [VDD if any(t <= x <= t + 1e-9 for t in ts) else 0.0 for x in marks]
    return w


class ExtraPulses(unittest.TestCase):
    def test_scheduled_pulses_pass(self):
        for bench in ("ref0", "slow"):
            self.assertEqual(locate.extra_pulses(drive_waves(bench), VDD, bench), {}, bench)

    def test_moved_pulse_is_both_missing_and_extra(self):
        edges = mt.netlist("ref0")[1]
        net = "en_hi_t01"
        k = min(k for k in locate.expected_pulses()[net] if k >= mt.CYCLES)
        w = drive_waves("ref0", (net, k, edges[2] + 2e-9))     # into conversion 0, sampling
        rows = locate.extra_pulses(w, VDD, "ref0")[net]
        self.assertEqual(sorted(n for _, n in rows), [-1, 1])


class Schedule(unittest.TestCase):
    def test_slow_bench_uses_its_own_clock(self):
        self.assertEqual(locate.when(183.7e-9, "slow"), "conv 0 code 512 done +0.700 ns")

    def test_no_extrapolation(self):
        with self.assertRaises(ValueError):
            locate.interpolate([0.0, 1e-9], [0.0, 1.0], 2e-9)
        with self.assertRaises(ValueError):
            locate.covered([0.0, 1e-9], 2e-9)

    def test_single_sample_is_unresolved(self):
        self.assertIn("unresolved", locate.span(0.0, 4, 4))
        self.assertIn("at least", locate.span(1e-10, 4, 6))


class FreshOutput(unittest.TestCase):
    def finished(self, work):
        for name in ("deck.spice", "core.spice", "waves.raw"):
            (work / name).write_text(name)
        (work / "point.json").write_text(json.dumps({"end": 1e-9}))
        (work / "run.json").write_text(json.dumps(locate.stamp(work)))

    def test_changed_deck_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = pathlib.Path(tmp)
            self.finished(work)
            (work / "deck.spice").write_text("another point")
            with self.assertRaisesRegex(SystemExit, "does not belong"):
                locate.load_run(work)

    def test_discard_removes_earlier_waveforms(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = pathlib.Path(tmp)
            self.finished(work)
            locate.discard(work)
            with self.assertRaisesRegex(SystemExit, "no finished run"):
                locate.load_run(work)


    def test_interrupted_generation_invalidates_old_point(self):
        write_text = pathlib.Path.write_text

        def interrupt(path, text):
            if path.name == "point.json":
                raise OSError("interrupted before publishing the new point")
            return write_text(path, text)

        with tempfile.TemporaryDirectory() as tmp:
            work = pathlib.Path(tmp)
            locate.deck(work, "vcm50", "ff", "-40", "1.32")
            with patch.object(pathlib.Path, "write_text", interrupt), self.assertRaisesRegex(OSError, "interrupted"):
                locate.deck(work, "drive", "ss", "27", "1.08")
            with patch.object(locate.subprocess, "run") as simulator, self.assertRaises(FileNotFoundError):
                locate.run(work)
            simulator.assert_not_called()

    def test_new_deck_waits_for_running_simulator(self):
        started, deck_waiting, release = Event(), Event(), Event()
        flock = locate.fcntl.flock

        def simulate(*args, cwd, **kwargs):
            started.set()
            if not release.wait(5):
                raise AssertionError("test did not release simulator")
            (cwd / "waves.raw").write_text("waveform from the first deck")

        def observe_lock(fd, mode):
            if started.is_set() and mode == locate.fcntl.LOCK_EX:
                deck_waiting.set()
            return flock(fd, mode)

        with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(2) as pool:
            work = pathlib.Path(tmp)
            locate.deck(work, "vcm50", "ff", "-40", "1.32")
            original = (work / "deck.spice").read_text()
            with patch.object(locate.subprocess, "run", side_effect=simulate), \
                 patch.object(locate.fcntl, "flock", side_effect=observe_lock):
                run = pool.submit(locate.run, work)
                try:
                    self.assertTrue(started.wait(5))
                    deck = pool.submit(locate.deck, work, "drive", "ss", "27", "1.08")
                    self.assertTrue(deck_waiting.wait(5))
                    self.assertEqual((work / "deck.spice").read_text(), original)
                finally:
                    release.set()
                run.result(5)
                deck.result(5)
                self.assertFalse((work / "waves.raw").exists())
                self.assertFalse((work / "run.json").exists())


class Overlap(unittest.TestCase):
    def test_reset_overlap_reports_absolute_time(self):
        w = {name: [0.0] for name in locate.vectors()}
        w = {name: [0.0, 0.0] for name in locate.vectors()}
        w.update(time=[0.0, 4e-9], on_in_p_b4=[0., 1.], on_cm_p_b4=[0., 1.], cnt_p_b4=[0., 2.])
        point = {"bench": "ref0", "corner": "tt/1.200V/27C", "source": {}, "end": 4e-9}
        with patch.object(locate, "load_run", return_value=(point, w)):
            report = locate.report(None)
        self.assertIn("before first edge, in+cm", report)
        self.assertIn("from 4.000 ns", report)

    def test_done_grade_uses_code_512_and_simultaneous_overdrives(self):
        edges = mt.netlist("vcm50")[1]
        done = [edges[c * mt.CYCLES + mt.CYCLES - 2] for c in range(4)]
        times = [0.0, done[1] + 1e-9, done[2] + 1e-9, done[3] + 1e-9, done[3] + 2e-9, edges[-1]]
        w = {name: [0.0] * len(times) for name in locate.vectors()}
        w.update(time=times, on_in_p_b4=[0., 1., 1., 0., 0., 0.], on_rn_p_b4=[0., 1., 1., 0., 0., 0.],
                 on_in_p_t06=[0., 0., 0., 1., 1., 0.], on_cm_p_t06=[0., 0., 0., 1., 1., 0.],
                 bp_p_t06=[0., 0., 0., .207, .207, 0.], g_p_t06v=[0., 0., 0., .472, .467, 0.],
                 g_p=[0., 0., 0., .871, 1.107, 0.], in_p=[0., 0., 0., .3, .3, 0.],
                 vcmn=[0., 0., 0., .5, .5, 0.])
        point = {"bench": "vcm50", "corner": "ff/1.320V/-40C", "source": {}}
        with patch.object(locate, "load_run", return_value=(point, w)):
            report = handover.grade(None)
        self.assertIn("code 512 (conversion 2)", report)
        self.assertIn("code 341 (conversion 3)", report)
        self.assertIn("| p_b4 | one sample, duration unresolved", report)
        self.assertIn("| +0.207 | in 0.664, cm 0.265 |", report)
        self.assertIn("| p_t06 | 1000.00 ps (2 samples)", report)
        self.assertIn("cm 0.265 | 105250.00 |", report)
        self.assertNotIn("code 1023", report)

    def test_unsaved_done_window_is_incomplete_not_zero(self):
        edges = mt.netlist("vcm50")[1]
        times = [405e-9, 410e-9]                # saved from after both DONE clocks
        self.assertGreater(times[0], edges[3 * mt.CYCLES + mt.CYCLES - 1])
        w = {name: [0.0] * len(times) for name in locate.vectors()}
        w["time"] = times
        point = {"bench": "vcm50", "corner": "ff/1.320V/-40C", "source": {}, "end": times[-1]}
        with patch.object(locate, "load_run", return_value=(point, w)):
            report = handover.grade(None)
            with self.assertRaisesRegex(ValueError, "needs the whole run"):
                locate.report(None)
        self.assertEqual(report.count("**Incomplete:**"), 2)
        self.assertNotIn("plates flagged.", report)


class SlowReference(unittest.TestCase):
    def reference(self, status="pass", flip=False, value=None, bench="slow", process="tt"):
        gain = 0.9
        values = {m["name"]: 1.0 for m in mt.measurements("slow")}
        values.update({f"c{c}_t{j}_s": gain * (word - mt.conversions()[c] - 0.5) * gr.LSB
                       for c in gr.CONVS
                       for j, word in enumerate(mt.trial_words(mt.conversions()[c])[0])})
        if flip:
            values["c3_t9_s"] = -values["c3_t9_s"]
        if value is not None:
            values["c3_t4_s"] = value
        corner = {"corner_id": "tt/1.200V/27C", "status": status, "process": process,
                  "temperature_c": 27, "supply_v": {"vdd": 1.2},
                  "measurements": [{"name": n, "value": v} for n, v in values.items()]}
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "slow.report.json.gz"
            with gzip.open(path, "wt") as stream:
                json.dump({"corners": [corner], "environment": identified(bench)}, stream)
            return locate.slow_reference(path, "tt/1.200V/27C")

    def test_grid_checks_apply_to_the_probe_reference(self):
        self.assertIn("c3_t4_s", self.reference())
        for kwargs, why in (({"status": "error"}, "status error"),
                            ({"value": float("nan")}, "not finite"),
                            ({"flip": True}, "code 341 trial 10"),
                            ({"process": "ff"}, "unexpected corner"),
                            ({"bench": "ref0"}, "not made with the slow deck")):
            with self.assertRaisesRegex(ValueError, why):
                self.reference(**kwargs)


class FanOut(unittest.TestCase):
    def test_every_unit_gate_meets_the_rule_unless_pinned(self):
        logic = L.build()
        load = L.loads(logic)
        short = {out for out, kind, _, size in logic.gates
                 if kind.startswith(("nand", "nor", "inv")) and size == 1
                 and load.get(out, 0) > L.FANOUT}
        self.assertEqual(short, L.PINNED_SIZE)

    def test_consumer_declared_before_its_driver_counts(self):
        logic = L.Logic()
        for i in range(6):
            logic.not_("late", f"y{i}")
        logic.not_("a", "late")
        logic.gates.insert(0, logic.gates.pop())        # and the other order
        for gates in (logic.gates, logic.gates[::-1]):
            logic.gates = list(gates)
            L.size_for_fanout(logic)
            self.assertEqual({g[0]: g[3] for g in logic.gates}["late"], 2)


class Stress(unittest.TestCase):
    def test_every_switch_is_measured_at_its_pins(self):
        devices = stress.devices()
        self.assertEqual(len(devices), 2 * (3 * len(L.ELEMENTS) + 2 * len(L.DRIVEN) + 1))
        self.assertEqual(devices["pkp_p_b4"], ("in_p", "enb_in_b4", "bp_p_b4", "vddr"))


    def test_duplicate_and_mislabeled_rows_do_not_fill_grid(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = pathlib.Path(tmp)
            case = {"corner_id": "tt/1.200V/27C", "status": "pass", "process": "tt",
                    "temperature_c": 27, "supply_v": {"vdd": 1.2}}
            mislabeled = dict(case, corner_id="ff/1.320V/-40C")
            with gzip.open(directory / "drive.report.json.gz", "wt") as stream:
                json.dump([{"corners": [case] * 23, "environment": identified("drive")},
                           {"corners": [case] * 22 + [mislabeled],
                            "environment": identified("drive")}], stream)
            graded = stress.grade(directory)
        self.assertIn("| drive | 0 / 45 | 0 / 45 |", graded)
        self.assertIn("drive tt/1.200V/27C: duplicate point (45 rows, all excluded)", graded)
        self.assertIn("drive ff/1.320V/-40C: unexpected corner", graded)
        self.assertIn("drive: 44 missing points", graded)

    def test_exchanged_or_mixed_reports_are_refused(self):
        for name, reports, why in (
                ("drive", [identified("vcm50")], "not made with the drive deck"),
                ("drive", [identified("drive"), identified("drive", "c1")], "different circuits")):
            with tempfile.TemporaryDirectory() as tmp:
                directory = pathlib.Path(tmp)
                with gzip.open(directory / f"{name}.report.json.gz", "wt") as stream:
                    json.dump([{"corners": [], "environment": e} for e in reports], stream)
                with self.assertRaisesRegex(ValueError, why):
                    stress.grade(directory)

    def test_crossings_from_the_next_conversion_do_not_fill_first_trial(self):
        windows = list(stress.first_trials("vcm50"))
        next_start = windows[1][1]
        off, on = next_start + 0.3e-9, next_start + 0.34e-9
        values = {"off_n_dum_1": off, "on_n_dum_1": on,
                  "off_n_dum_2": off, "on_n_dum_2": on}
        gaps, bad = stress.corner_gaps(values, windows)
        self.assertIn("n_dum_1", bad)
        self.assertNotIn("n dum, conv 1", gaps)
        self.assertAlmostEqual(gaps["n dum, conv 2"], 40e-12, places=18)


if __name__ == "__main__":
    unittest.main()
