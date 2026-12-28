"""Tool-free checks: the vendored files still match ``reuse.lock.json``, and the
switch-drive mapping of DR-0002 still holds."""

import hashlib
import json
import unittest
from pathlib import Path

import check_mcs_drive

ROOT = Path(__file__).resolve().parents[1]


class TestPin(unittest.TestCase):
    def test_vendored_files_are_byte_identical_to_the_pin(self):
        lock = json.loads((ROOT / "reuse.lock.json").read_text())
        files = [f for entry in lock["imports"] for f in entry["files"]]
        self.assertTrue(files)
        for entry in files:
            with self.subTest(entry["local"]):
                digest = hashlib.sha256((ROOT / entry["local"]).read_bytes()).hexdigest()
                self.assertEqual(digest, entry["sha256"])
                self.assertEqual(entry["sha256"], entry["upstream_sha256"])


class TestMcsDrive(unittest.TestCase):
    def test_every_code_is_recovered_from_the_capacitor_voltages(self):
        self.assertEqual(check_mcs_drive.mismatches(), [])

    def test_swapped_references_are_caught(self):
        drive = dict(check_mcs_drive.DRIVE)
        drive[0], drive[1] = drive[1], drive[0]
        got = {converted for _, converted in check_mcs_drive.mismatches(drive)}
        self.assertEqual(got, {0, 1023})


if __name__ == "__main__":
    unittest.main()
