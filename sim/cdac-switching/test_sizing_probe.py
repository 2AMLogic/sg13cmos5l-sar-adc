"""Sizing-request generation and grading checks without the PDK or klt."""

import json
from pathlib import Path
import tempfile
import unittest

import sizing_probe as probe


class Requests(unittest.TestCase):
    def test_historical_variants_preserve_the_chosen_bench(self):
        before = probe.mt.build()
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            variants = {"v1": (18.75, 12.5, 5, 0.2),
                        "v2": (25, 18.75, 7.5, 0.13),
                        "v3": (12.5, 6.25, 2.5, 0.2)}
            for variant, (cm, refp, refn, delay) in variants.items():
                probe.generate(work, variant, {"tt": "mos_tt", "ss": "mos_ss"},
                               [-40, 27], [1.08, 1.2], historical=True)
                case = work / variant
                deck = (case / f"{variant}.spice").read_text()
                core = (case / "core.spice").read_text()
                request = json.loads((case / f"{variant}.request.json").read_text())
                self.assertIn("reltol=1e-3", deck)
                self.assertNotIn("rshunt", deck)
                self.assertIn("Vsrc_p src_p 0 0.99902", deck)
                devices = {line.split()[0]: line for line in core.splitlines() if line.startswith("XM")}
                for switch, width in (("cm", cm), ("rp", refp), ("rn", refn)):
                    self.assertIn(f"w={width:g}u l=0.13u", devices[f"XM{switch}_p_t01"])
                short_cell = core.split(".subckt dly_short_x1")[1].split(".ends")[0]
                self.assertIn(f"w=1u l={delay:g}u", short_cell)
                self.assertNotIn("Bon_", core)
                self.assertEqual(request["corners"]["temperature_c"], [-40, 27])
                self.assertEqual(request["corners"]["supply_v"]["vdd"], [1.08, 1.2])
                by_name = {m["name"]: m["spice"] for m in request["measurements"]}
                self.assertTrue(by_name["a1"].endswith("AT=3.6125e-08"))
                self.assertTrue(by_name["d5"].endswith("AT=6.44e-08"))
                self.assertEqual(request["analysis"]["args"], "200p 6.45e-08 0 200p")
        self.assertEqual(probe.mt.build(), before)

    def test_startup_control_only_changes_rshunt(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            probe.startup(work)
            probe.generate(work, "v2", {"ss": "mos_ss"}, [27], [1.08], historical=False)
            for bench in ("probe", "ref0"):
                control, trial = f"{bench}-no-shunt", f"{bench}-shunt"
                without = (work / control / f"{control}.spice").read_text()
                with_shunt = (work / trial / f"{trial}.spice").read_text()
                self.assertIn("rshunt=1e12", with_shunt)
                self.assertEqual(with_shunt.replace(" rshunt=1e12", ""), without)
                self.assertEqual((work / control / "core.spice").read_text(),
                                 (work / trial / "core.spice").read_text())
                if bench == "ref0":
                    self.assertEqual(with_shunt, probe.mt.build()["ref0.spice"])
                else:
                    self.assertEqual(with_shunt, (work / "v2" / "v2.spice").read_text())


class Boost(unittest.TestCase):
    def test_every_vcm_gate_is_boosted_and_monitored(self):
        core = probe.mt.core()
        for side in probe.mt.SIDES:
            for element, units in probe.mt.L.ELEMENTS:
                tag = f"{side}_{element}"
                switch = next(line for line in core.splitlines() if line.startswith(f"XMcm_{tag} "))
                self.assertEqual(switch.split()[1:4], ["vcmn", f"g_{tag}v", f"bp_{tag}"])
                cap = next(line for line in core.splitlines() if line.startswith(f"Xcb_{tag}v "))
                self.assertTrue(cap.endswith(f"m={max(1, units // 2)}"), cap)
                monitor = next(line for line in core.splitlines() if line.startswith(f"Bon_cm_{tag} "))
                self.assertIn(f"v(g_{tag}v)", monitor)
        unboosted = probe.mt.core(boost=False)
        self.assertNotIn("Xcb_p_t01v", unboosted)
        self.assertIn("XMcm_p_t01 vcmn en_cm_t01 bp_p_t01 ", unboosted)

    def test_subset_keeps_ten_points(self):
        import subset
        request = subset.request("ref0")
        total = len(probe.mt.SS.MOS) * 3 * 3
        self.assertEqual(total - len(request["exclude"]), len(subset.POINTS))


class Report(unittest.TestCase):
    def test_errors_are_input_referred_and_failed_corners_are_not_graded(self):
        values = {event[0]: probe.FIRST_EDGE + 1e-9 for event in probe.EVENTS}
        gain = 0.8
        settled = -gain * probe.mt.vdiff(1023)
        for trial in probe.TRIALS:
            values.update({f"d{trial}": settled, f"a{trial}": settled + gain * probe.mt.VREF / 512,
                           f"b{trial}": settled})
        measurements = [{"name": name, "value": value} for name, value in values.items()]
        good = probe.summarize({"status": "pass", "measurements": measurements})
        self.assertIn("a[+1.00 +1.00 +1.00 +1.00 +1.00]", good)
        self.assertIn("trial=1.00", good)
        self.assertNotIn("a[", probe.summarize({"status": "error", "measurements": measurements}))
        measurements[-1]["value"] = float("nan")
        self.assertIn("incomplete, 1 missing or nonfinite",
                      probe.summarize({"status": "pass", "measurements": measurements}))


if __name__ == "__main__":
    unittest.main()
