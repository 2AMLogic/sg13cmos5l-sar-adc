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
    def test_capacitor_level_follows_the_trial_word(self):
        self.assertEqual(check_mcs_drive.mismatches(), [])


if __name__ == "__main__":
    unittest.main()
