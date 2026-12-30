#!/usr/bin/env python3
"""Direct pin voltages on parking/reference/VCM switches and first-trial
input-to-VCM gaps (issue #16). Same netlists and grid as the settling benches.

    python3 stress.py generate <dir>          # netlists and requests
    (cd <dir> && klt sim --batch-set *.request.json --backend batch \\
        --wait-for-capacity 600 -o out)
    python3 stress.py grade <record-dir>      # <bench>.report.json.gz -> record text

The settling reports already cover the bootstrapped input switches. This probe
adds the parking, reference and VCM switches, including the top-plate park.
Each archive can contain one klt report or an array of reports for that bench.
"""

import gzip
import json
import math
import pathlib
import re
import sys
from collections import defaultdict
from itertools import product

import grade as gr
import make_testbench as mt

L = mt.L
BENCHES = ("ref0", "drive", "vcm50", "ref400")
DEVICE = re.compile(r"^XM((pkn|pkp|rp|rn|cm)_([pn])_(t\d\d|b\d+|dum)|tpk_[pn]) "
                    r"(\S+) (\S+) (\S+) (\S+) sg13_lv_")
GROUPS = {"pkn": "parking NMOS", "pkp": "parking PMOS", "rp": "VREFP switch",
          "rn": "VREFN switch", "cm": "VCM switch", "tpk": "top-plate park"}


def devices():
    """{device: (d, g, s, b)} of the array switches, from the generated circuit."""
    out = {}
    for line in mt.core().splitlines():
        found = DEVICE.match(line)
        if found:
            out[found[1]] = found.groups()[4:]
    return out


def first_trials(bench):
    """(conversion, start, end) of each measured first trial."""
    edges = mt.netlist(bench)[1]
    for c in range(1, len(mt.conversions())):
        i = c * mt.CYCLES + mt.SAMPLE_CYCLES
        yield c, edges[i], edges[i + 1]


def measurements(bench):
    meas = [{"name": f"{q}_{name}", "expr": mt.terminal_max(pins, q)}
            for name, pins in devices().items() for q in mt.SS.TERMINALS]
    for c, td, _ in first_trials(bench):
        for s in mt.SIDES:
            for el, _ in L.ELEMENTS:
                for kind, path, edge in (("off", "in", "FALL"), ("on", "cm", "RISE")):
                    name = f"{kind}_{s}_{el}_{c}"
                    meas.append({"name": name, "spice": f".meas tran {name} WHEN "
                                 f"v(on_{path}_{s}_{el})=0.5 {edge}=1 TD={td:.9g}"})
    return meas


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "core.spice").write_text(mt.core())
    for bench in BENCHES:
        (directory / f"{bench}.spice").write_text(mt.netlist(bench)[0])
        request = mt.request(bench)
        request["measurements"] = measurements(bench)
        (directory / f"{bench}.request.json").write_text(json.dumps(request, indent=1) + "\n")


def expected_points(grid):
    expected = product((p["name"] for p in grid["process"]),
                       grid["supply_v"]["vdd"], grid["temperature_c"])
    return {f"{p}/{v:.3f}V/{t}C": (p, v, t) for p, v, t in expected}


def distinct_corners(corners, expected, bench, bad):
    by_point = defaultdict(list)
    for corner in corners:
        name = corner.get("corner_id")
        point = (corner.get("process"), (corner.get("supply_v") or {}).get("vdd"),
                 corner.get("temperature_c"))
        if name not in expected or point != expected[name]:
            bad.append(f"{bench} {name}: unexpected corner {point}")
            continue
        by_point[name].append(corner)
    missing = expected.keys() - by_point.keys()
    if missing:
        bad.append(f"{bench}: {len(missing)} missing points: " +
                   ", ".join(name for name in expected if name in missing))
    for name in expected:
        rows = by_point.get(name, ())
        if len(rows) > 1:
            bad.append(f"{bench} {name}: duplicate point ({len(rows)} rows, all excluded)")
        elif rows:
            yield name, rows[0]


def corner_gaps(values, windows):
    """Pairs are usable only if both crossings fall in their own trial."""
    gaps, bad = {}, []
    for c, start, end in windows:
        for side in mt.SIDES:
            for plate, _ in L.ELEMENTS:
                suffix = f"{side}_{plate}_{c}"
                off, on = values.get(f"off_{suffix}"), values.get(f"on_{suffix}")
                if all(t is not None and start <= t < end for t in (off, on)):
                    gaps[f"{side} {plate}, conv {c}"] = on - off
                else:
                    bad.append(suffix)
    return gaps, bad


def grade(directory):
    pins = {f"{q}_{name}": (GROUPS[name.split("_")[0]], q, name)
            for name in devices() for q in mt.SS.TERMINALS}
    worst, gaps, runs, bad = {}, {}, [], []
    circuits = {}
    for bench in BENCHES:
        expected = expected_points(mt.request(bench)["corners"])
        windows = list(first_trials(bench))
        path = directory / f"{bench}.report.json.gz"
        corners = []
        if path.exists():
            with gzip.open(path, "rt") as handle:
                reports = json.load(handle)
            if isinstance(reports, dict):
                reports = [reports]
            for report in reports:
                # every shard of every bench: its own deck, and one circuit
                circuits.setdefault(gr.circuit_of(report, bench), bench)
            if len(circuits) > 1:
                raise ValueError("reports include different circuits: " + ", ".join(
                    f"{sha} (first in {name})" for sha, name in circuits.items()))
            corners = [corner for report in reports for corner in report["corners"]]
        good_pins, good_gaps = 0, 0
        jobs = set()
        for where, corner in distinct_corners(corners, expected, bench, bad):
            values = {m["name"]: m["value"] for m in corner.get("measurements", [])
                      if isinstance(m.get("value"), (int, float)) and math.isfinite(m["value"])}
            if corner["status"] != "pass":
                bad.append(f"{bench} {where}: status {corner['status']}")
                continue
            if corner.get("job_id"):
                jobs.add(corner["job_id"])
            missing_pins = pins.keys() - values.keys()
            if missing_pins:
                bad.append(f"{bench} {where}: {len(missing_pins)} pin measurements missing")
            else:
                good_pins += 1
                for name, (group, quantity, device) in pins.items():
                    key = (group, quantity)
                    value = values[name]
                    if value > worst.get(key, (-1,))[0]:
                        worst[key] = (value, device, f"{bench} {where}")
            point_gaps, invalid = corner_gaps(values, windows)
            if invalid:
                bad.append(f"{bench} {where}: {len(invalid)} plate handovers missing or outside "
                           f"their first-trial windows (first: {invalid[0]})")
            else:
                good_gaps += 1
                plate = min(point_gaps, key=point_gaps.get)
                if point_gaps[plate] < gaps.get(bench, (math.inf,))[0]:
                    gaps[bench] = (point_gaps[plate], plate, where)
        runs.append(f"| {bench} | {good_pins} / {len(expected)} | {good_gaps} / {len(expected)} | "
                    f"{', '.join(sorted(jobs)) or '—'} |")
    text = ["| Bench | Pin points complete | Gap points complete | Fleet job(s) |",
            "|---|---|---|---|", *runs, "",
            "## Incomplete or failed points", "",
            *([f"- {b}" for b in bad] or ["None."]), "",
            "## Terminal voltages (assumed limit 1.65 V)", "",
            "| Devices | Pair | Largest measured (V) | Device | At | Over limit |", "|---|---|---|---|---|---|"]
    for (group, q), (value, name, where) in sorted(worst.items()):
        text.append(f"| {group} | {q.upper()} | {value:.3f} | {name} | {where} | "
                    f"{'**yes**' if value > 1.65 else 'no'} |")
    text += ["", "## Input path off to VCM switch on, first trial edge", "",
             ("All 21 plates per side (dummy included), conversions 1 to 3, 0.5 crossings. The minima "
              "use corners with a valid pair for every plate and conversion."), "",
             "| Bench | Smallest measured gap (ps) | Plate | At |", "|---|---|---|---|"]
    text += [f"| {b} | {g * 1e12:.2f} | {who} | {at} |" for b, (g, who, at) in gaps.items()]
    return "\n".join(text) + "\n"


if __name__ == "__main__":
    if sys.argv[1] == "generate":
        generate(pathlib.Path(sys.argv[2]).resolve())
    else:
        print(grade(pathlib.Path(sys.argv[2]).resolve()), end="")
