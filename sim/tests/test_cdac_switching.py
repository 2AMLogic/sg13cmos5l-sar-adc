"""The reference-switch testbench files match their generator.

The decode itself is tested by sim/cdac-switching/test_decode.py (needs numpy).
"""

import importlib.util
import pathlib
import unittest

PATH = pathlib.Path(__file__).resolve().parents[1] / "cdac-switching" / "make_testbench.py"
_SPEC = importlib.util.spec_from_file_location("cdac_switching_testbench_t", PATH)
mt = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(mt)


class Files(unittest.TestCase):
    def test_testbench_files_are_current(self):
        for name, text in mt.build().items():
            self.assertEqual((mt.OUT / name).read_text(), text, name)


if __name__ == "__main__":
    unittest.main()
