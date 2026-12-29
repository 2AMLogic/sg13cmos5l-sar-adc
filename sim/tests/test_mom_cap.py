"""The recorded MoM sweep agrees with the expressions in the PDK's model files."""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "mom-cap"))
import tables  # noqa: E402


class MomCapRecordTest(unittest.TestCase):
    def test_record_matches_model_file_formulas(self):
        _, values = tables.recorded()
        for key, *geometry in tables.tb.cases():
            expect, substrate = tables.formula(*geometry)
            self.assertAlmostEqual(values[f"cpm_{key}"] / expect, 1.0, delta=1e-5, msg=key)
            if geometry[0] == "cap_cmomi":
                self.assertAlmostEqual(values[f"cms_{key}"] / substrate, 1.0, delta=1e-5, msg=key)


if __name__ == "__main__":
    unittest.main()
