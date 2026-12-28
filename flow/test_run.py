"""Tests of the gating and record publishing in ``flow/run.py``.

    python3 -m unittest discover -s flow

The LVS supply-swap test needs ``klt`` and is skipped without it.
"""

import copy
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import run

FLOW = Path(__file__).resolve().parent
RECORD = FLOW / "records" / "20261228-dbcd809"


def load(name):
    return json.loads((RECORD / name).read_text())


class TestGates(unittest.TestCase):
    def setUp(self):
        self.reports = [load(n) for n in
                        ("par.json", "lvs.json", "erc.json", "erc-control-notie.json")]

    def failures(self, index, edit):
        reports = copy.deepcopy(self.reports)
        edit(reports[index])
        return run.gate_failures(*reports)

    def test_recorded_reports_pass(self):
        self.assertEqual(run.gate_failures(*self.reports), [])

    def test_each_gate_and_the_control_can_fail(self):
        cases = {
            "gate 1": (0, lambda r: r["power"].update(pdn=False)),
            "gate 2": (1, lambda r: r["power_connectivity"].update(status="mismatch")),
            "gate 3:": (2, lambda r: r.update(erc_finding_count=1)),
            "gate 3 control": (3, lambda r: r.update(erc_findings=[])),
        }
        for name, (index, edit) in cases.items():
            with self.subTest(name):
                found = self.failures(index, edit)
                self.assertEqual(len(found), 1, found)
                self.assertTrue(found[0].startswith(name), found)


class TestPublish(unittest.TestCase):
    def test_interrupted_publish_leaves_nothing_and_can_be_retried(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "report.json"
            source.write_text("{}")
            record = Path(tmp) / "records" / "id"
            with mock.patch.object(run.shutil, "copy", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):
                    run.publish(record, [source], {})
            self.assertEqual(list(record.parent.iterdir()), [])
            run.publish(record, [source], {})
            self.assertEqual(sorted(p.name for p in record.iterdir()),
                             ["report.json", "summary.json"])
            with self.assertRaises(OSError):
                run.publish(record, [source], {"other": 1})
            self.assertEqual((record / "summary.json").read_text(), "{}\n")


@unittest.skipUnless(shutil.which("klt"), "klt not on PATH")
class TestLvsSupplyBinding(unittest.TestCase):
    def lvs(self, swap):
        with tempfile.TemporaryDirectory() as tmp:
            build = Path(tmp) / "build" / "par" / "route"
            build.mkdir(parents=True)
            shutil.copy(RECORD / "sar_ctrl.v", build)
            spice = (RECORD / "sar_ctrl.gate.spice").read_text()
            if swap:  # cell instances only; the top-level ports keep their names
                other = {"VDD": "VSS", "VSS": "VDD"}
                spice, count = re.subn(
                    r"(?m)^X.*$",
                    lambda m: re.sub(r"\b(VDD|VSS)\b", lambda n: other[n[0]], m[0]),
                    spice)
                self.assertGreater(count, 0)
            (build / "sar_ctrl.gate.spice").write_text(spice)
            request = Path(tmp) / "par" / "request-lvs.json"
            request.parent.mkdir()
            shutil.copy(FLOW / "par" / "request-lvs.json", request)
            done = subprocess.run(["klt", "lvs", str(request), "--format", "json"],
                                  stdout=subprocess.PIPE, text=True)
            return json.loads(done.stdout)

    def test_nominal_matches(self):
        report = self.lvs(swap=False)
        self.assertEqual(report["status"], "match")
        self.assertEqual(report["power_connectivity"]["status"], "match")

    def test_swapped_cell_supplies_are_caught(self):
        report = self.lvs(swap=True)
        self.assertNotEqual(report["power_connectivity"]["status"], "match")
        self.assertIn("power.unexpected_pin_net", json.dumps(report))


if __name__ == "__main__":
    unittest.main()
