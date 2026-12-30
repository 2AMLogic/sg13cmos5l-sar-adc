"""Print sampled terminal maxima from the three archived pre-change control runs."""
import gzip
import json
from pathlib import Path

root = Path(__file__).resolve().parent
original = "e5708ec43b27d36be11b9775e64addcc69aa1b65fd2a2f7ec06a5ffbf9888af4"
for path in sorted(root.glob("*.report.json.gz")):
    with gzip.open(path, "rt") as handle:
        reports = json.load(handle)
    for report in reports:
        assert report["environment"]["netlist_closure"][1]["sha256"] == original
        for row in report["corners"]:
            assert row["status"] == "pass"
            values = {m["name"]: m["value"] for m in row["measurements"]}
            print(path.name.split(".")[0], row["corner_id"],
                  *(f"{values[key]:.5f}" for key in ("pin_vgb_in_p_t01", "pin_vgb_n8_p",
                                                       "pin_vgs_pkp_p_b4", "overlap_max")))
