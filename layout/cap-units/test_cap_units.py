"""Checks that the DRC and extraction scripts refuse incomplete or stale results.

    sim/build/venv/bin/python -m unittest layout/cap-units/test_cap_units.py
"""

import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import drc  # noqa: E402
import extract  # noqa: E402


class DrcCompletenessTest(unittest.TestCase):
    def test_a_table_without_its_completion_line_is_incomplete(self):
        with tempfile.TemporaryDirectory() as name:
            work = pathlib.Path(name)
            (work / "g_t_metal1.log").write_text("KLayout DRC run for tables 'metal1' completed in 1 s")
            (work / "g_t_via1.log").write_text("ERROR: missing include")
            (work / f"g_t_{drc.MAXIMAL}.log").write_text(
                "KLayout DRC run for maximum ruleSet completed in 1 s")
            self.assertEqual(drc.incomplete_tables(work, "g", "t", [drc.MAXIMAL, "metal1", "via1", "pin"]),
                             ["via1", "pin"])

    def test_the_published_under_spaced_pairs_fail(self):
        cases = json.loads((HERE / "drc_pdk.json").read_text())["cases"]
        self.assertEqual(drc.silent_controls(cases), [])
        clean = [dict(c, clean=True) for c in cases]
        self.assertTrue(drc.silent_controls(clean))
        self.assertEqual(drc.silent_controls([]), ["none"])


class ExtractionResumeTest(unittest.TestCase):
    def test_published_rows_match_their_layout_and_solver(self):
        cases = json.loads((HERE / "gds/units.json").read_text())
        rows = json.loads((HERE / "extracted.json").read_text())["rows"]
        # The abutment pairs reuse the unit's top-cell name in their own GDS files.
        layouts = {c["top"]: HERE / "gds" / c["gds"] for c in cases if c["gap_um"] is None}
        expected = [(name, 0.07) for name in layouts]
        expected.extend((name, h) for name in extract.CONVERGENCE for h in (0.10, 0.05, 0.04))
        self.assertCountEqual([(row["name"], row["h_um"]) for row in rows], expected)
        for row in rows:
            with self.subTest(unit=row["name"], h_um=row["h_um"]):
                self.assertEqual(row["inputs_sha256"], extract.inputs_sha256(layouts[row["name"]]))

    def test_a_replaced_layout_is_not_served_from_the_saved_row(self):
        with tempfile.TemporaryDirectory() as name:
            gds = pathlib.Path(name) / "unit.gds"
            gds.write_bytes(b"first layout")
            old = extract.inputs_sha256(gds)
            saved = extract.reusable([{"name": "unit", "h_um": 0.07, "inputs_sha256": old},
                                      {"name": "unit", "h_um": 0.1}])  # no provenance
            self.assertIn(("unit", 0.07, old), saved)
            self.assertNotIn(("unit", 0.1, old), saved)
            gds.write_bytes(b"second layout")
            self.assertNotIn(("unit", 0.07, extract.inputs_sha256(gds)), saved)


if __name__ == "__main__":
    unittest.main()
