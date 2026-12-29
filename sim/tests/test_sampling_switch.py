"""The sampling-switch testbench files match their generator, and the grader's
tone reduction returns known values."""

import json
import math
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parents[1] / "sampling-switch"
sys.path.insert(0, str(HERE))

import grade  # noqa: E402

mt = grade.mt


class SamplingSwitch(unittest.TestCase):
    def test_testbench_files_are_current(self):
        for name in mt.BENCHES:
            netlist, request = mt.build(name)
            self.assertEqual((mt.OUT / f"{name}.spice").read_text(), netlist, name)
            self.assertEqual(json.loads((mt.OUT / f"{name}.request.json").read_text()),
                             request, name)

    def test_every_grid_has_45_points(self):
        for name in mt.BENCHES:
            corners = mt.build(name)[1]["corners"]
            self.assertEqual(len(corners["process"]) * len(corners["temperature_c"])
                             * len(corners["supply_v"]["vdd"]), grade.GRID)

    def test_tone_reduction_finds_an_injected_third_harmonic(self):
        values = {}
        for k in range(mt.NREC):
            x = 2 * math.pi * mt.MBIN * k / mt.NREC
            values[f"s{k:02d}"] = 0.5 * math.sin(x) + 0.5e-3 * math.sin(3 * x)
        result = grade.tone_of(values)
        self.assertAlmostEqual(result["sfdr"], 60.0, places=6)
        self.assertAlmostEqual(result["thd"], -60.0, places=6)
        self.assertEqual(result["spur_bin"], grade.fold(3 * mt.MBIN))


if __name__ == "__main__":
    unittest.main()
