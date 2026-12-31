#!/usr/bin/env python3
"""The five full benches at ten of the 45 points, one fleet job per bench.

    python3 sim/cdac-switching/subset.py <work-dir>

Not a substitute for the grid: `ss` and `ff` at the temperature and supply
extremes, the nominal point and `ss`, 27 C, 1.08 V. One job per bench launches
when the fleet cannot place the grid's shards. `grade.py` lists the shortfall.
"""

import json
import pathlib
import sys

import make_testbench as mt

POINTS = [(p, t, v) for p in ("ss", "ff") for t in (-40, 125) for v in (1.08, 1.32)]
POINTS += [("tt", 27, 1.2), ("ss", 27, 1.08)]
TIMEOUT_S = 3200                  # one unit; the fleet ends a job at 3600 s


def request(bench):
    """The grid's request for one bench, cut down to POINTS."""
    full = mt.request(bench)
    corners = full["corners"]
    # klt expands a full product, so ask for the product and exclude the rest.
    wanted = {(p, t, v) for p, t, v in POINTS}
    full["exclude"] = [
        {"process": p, "temperature_c": t, "supply_v": {"vdd": v}}
        for p in mt.SS.MOS for t in corners["temperature_c"]
        for v in corners["supply_v"]["vdd"] if (p, t, v) not in wanted]
    full["options"]["timeout_s"] = TIMEOUT_S
    full["batch"] = {"capacity_wait_s": 600, "max_units_per_job": len(POINTS)}
    return full


def main(argv):
    work = pathlib.Path(argv[0]).resolve()
    work.mkdir(parents=True, exist_ok=True)
    files = mt.build()
    (work / "core.spice").write_text(files["core.spice"])
    for bench in mt.BENCHES:
        (work / f"{bench}.spice").write_text(files[f"{bench}.spice"])
        (work / f"{bench}.request.json").write_text(json.dumps(request(bench), indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
