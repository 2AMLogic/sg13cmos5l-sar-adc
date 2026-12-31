"""Controls for the extended CDAC grid."""
import unittest

import input_probe
import switch_grid as grid

mt = grid.mt


class Drives(unittest.TestCase):
    edges = [mt.T0 + i * mt.TCLK for i in range(4)]

    def check(self, times, directions, intended, initial=0., **other):
        measurement = {"value": len(times), "crossings": dict(
            {"truncated": False, "level": 0.6, "times": times, "edges": directions}, **other)}
        return grid.drive_events(measurement, initial, intended, self.edges,
                                 self.edges[-1] + mt.TCLK, 1.2)

    def test_late_edge_is_not_an_extra_pulse(self):
        times = [self.edges[1] + 1e-9, self.edges[3] + 1e-9]
        extra, arrivals, faults = self.check(times, ["rise", "fall"], {0: "rise", 3: "fall"})
        self.assertEqual((extra, faults), ([], []))
        self.assertGreater(arrivals[0][0], mt.TCLK)

    def test_dip_on_high_and_extra_pulse_on_low(self):
        times = [e + dt for e, dt in ((self.edges[0], 1e-9), (self.edges[1], 1e-9),
                 (self.edges[1], 1.4e-9), (self.edges[2], 1e-9), (self.edges[2], 2e-9),
                 (self.edges[2], 2.2e-9))]
        extra, _, faults = self.check(times, ["rise", "fall"] * 3, {0: "rise", 2: "fall"})
        self.assertEqual((extra, faults), ([(times[1], times[2]), (times[4], times[5])], []))

    def test_missing_edge_or_unusable_series(self):
        _, _, faults = self.check([], [], {0: "rise"})
        self.assertTrue(faults)
        with self.assertRaises(ValueError):
            self.check([], [], {}, truncated=True)
        with self.assertRaises(ValueError):
            self.check(self.edges[:1], ["fall"], {0: "rise"})

    def test_post_strobe_excursion_grades_the_next_sample(self):
        edges = mt.netlist("drive")[1]
        first = edges[mt.CYCLES + mt.SAMPLE_CYCLES]
        errors = {s: {(1, j): j + 1 for j in range(mt.L.N)} for s in mt.STROBE}
        result = grid.following_strobes(first + 3.2e-9, first + 3.6e-9, 1, edges, errors)
        self.assertEqual(result, {"a": (2, False), "b": (1, True)})


class Pins(unittest.TestCase):
    def test_all_analog_mos_have_four_direct_measurements(self):
        req = {m["name"]: m for m in grid.request("drive")["measurements"]}
        pins = grid.pin_groups()
        for side in mt.SIDES:
            lines = [line.split() for line in mt.side(side) if line.startswith("XM")]
            for device, *fields in lines:
                self.assertEqual(pins[device[2:]][1], fields[:4])
                for q in mt.SS.TERMINALS:
                    self.assertEqual(req[f"pin_{q}_{device[2:]}"]["expr"],
                                     mt.terminal_max(fields[:4], q))
        self.assertIn("pin_vgd_n7_n_t07v", req)
        self.assertIn("pin_vds_p3_pc", req)
        self.assertIn("pin_vgs_pkp_p_b4", req)

    def test_switched_well_connections_match_both_sets_of_measurements(self):
        pins = grid.pin_groups()
        req = {m["name"]: m.get("expr") for m in mt.measurements("drive")}
        for side in mt.SIDES:
            body = f"n_{side}"
            expected = {f"in_{side}_{el}" for el, _ in mt.L.ELEMENTS} | {f"n4_{side}", f"n8_{side}"}
            self.assertEqual({dev for dev, (_, nodes) in pins.items() if nodes[3] == body}, expected)
            expr = f"vecmax(abs(v(g_{side})-v({body})))"
            for el, _ in mt.L.ELEMENTS:
                self.assertEqual(req[f"sw_vgb_{side}_{el}"], expr)
            for dev in ("n4", "n8"):
                self.assertEqual(req[f"vgb_{dev}_{side}"], expr)

    def test_sampling_probe_preserves_split_devices_and_clamp_load(self):
        tone, _ = input_probe.deck("tone")
        for side in mt.SIDES:
            for el, _ in mt.L.ELEMENTS:
                main = next(line for line in mt.side(side) if line.startswith(f"XMin_{side}_{el} "))
                self.assertIn(main.replace(f"bp_{side}_{el}", f"bp_{side}"), tone)
            anchor = next(line for line in mt.side(side) if line.startswith(f"Xballast_{side}c "))
            self.assertIn(anchor, tone)


class SamplingRetries(unittest.TestCase):
    def test_only_failed_points_on_the_same_deck_and_pvt_can_be_replaced(self):
        point = "ff/1.320V/-40C"
        expected = {point: ("ff", 1.32, -40)}
        row = dict(corner_id=point, process="ff", temperature_c=-40, supply_v={"vdd": 1.32})
        failed = dict(row, status="error", measurements=[])
        passed = dict(row, status="pass", measurements=[{"name": "x", "value": 0.3}])
        def report(corner, deck="a"):
            return {"environment": {"netlist_sha256": deck}, "corners": [corner]}
        def apply(*reports):
            return input_probe.recovered_corners(reports, "a", {"x"}, expected)
        rows, notes = apply(report(failed), report(passed))
        self.assertEqual(rows, [passed])
        self.assertIn("originally error", notes[0])
        for attempts in ((report(passed), report(passed)), (report(failed), report(passed, "b")),
                         (report(failed), report(dict(passed, process="tt"))),
                         (report(failed), report(passed), report(passed))):
            with self.assertRaises(ValueError):
                apply(*attempts)


if __name__ == "__main__":
    unittest.main()
