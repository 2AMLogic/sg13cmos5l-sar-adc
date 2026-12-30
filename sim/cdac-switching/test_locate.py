"""The waveform probe against faulty inputs (issue #16). No PDK, no ngspice.

    python3 sim/cdac-switching/test_locate.py
"""

import json
import pathlib
import tempfile
import unittest

import locate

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
        import stress
        devices = stress.devices()
        self.assertEqual(len(devices), 2 * (3 * len(L.ELEMENTS) + 2 * len(L.DRIVEN) + 1))
        self.assertEqual(devices["pkp_p_b4"], ("in_p", "enb_in_b4", "bp_p_b4", "vddr"))


if __name__ == "__main__":
    unittest.main()
