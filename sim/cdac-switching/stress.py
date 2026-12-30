#!/usr/bin/env python3
"""Terminal voltages at the pins of every array switch, and every first-trial
input-to-VCM handover gap (issue #16). Same netlists and grid as the benches.

    python3 stress.py generate <dir>          # netlists and requests
    (cd <dir> && klt sim --batch-set *.request.json --backend batch \\
        --wait-for-capacity 600 -o out)
    python3 stress.py grade <record-dir>      # <bench>.report.json.gz -> record text

`grade.py` bounds the logic-driven switches by assuming their gates stay between
ground and VDD. They do not, so this measures the pins instead.
"""

import gzip
import json
import math
import pathlib
import re
import sys

import make_testbench as mt

L = mt.L
BENCHES = ("ref0", "drive", "vcm50", "ref400")
GRID = 45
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


def measurements():
    meas = [{"name": f"{q}_{name}", "expr": mt.terminal_max(pins, q)}
            for name, pins in devices().items() for q in mt.SS.TERMINALS]
    edges = mt.netlist("ref0")[1]
    for c in range(1, len(mt.conversions())):
        td = edges[c * mt.CYCLES + mt.SAMPLE_CYCLES]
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
        request["measurements"] = measurements()
        (directory / f"{bench}.request.json").write_text(json.dumps(request, indent=1) + "\n")


def grade(directory):
    names = {m["name"] for m in measurements()}
    worst, gaps, runs, bad = {}, {}, [], []
    for bench in BENCHES:
        path = directory / f"{bench}.report.json.gz"
        if not path.exists():
            bad.append(f"{bench}: no report")
            continue
        with gzip.open(path, "rt") as handle:
            report = json.load(handle)
        good, jobs = 0, []
        for corner in report["corners"]:
            values = {m["name"]: m["value"] for m in corner.get("measurements", [])
                      if isinstance(m.get("value"), (int, float)) and math.isfinite(m["value"])}
            if corner["status"] != "pass" or names - set(values):
                bad.append(f"{bench} {corner['corner_id']}: status {corner['status']}, "
                           f"{len(names - set(values))} measurements missing")
                continue
            good += 1
            if corner.get("job_id") not in jobs:
                jobs.append(corner.get("job_id"))
            for name in devices():
                for q in mt.SS.TERMINALS:
                    key = (GROUPS[name.split("_")[0]], q)
                    value = values[f"{q}_{name}"]
                    if value > worst.get(key, (-1,))[0]:
                        worst[key] = (value, name, f"{bench} {corner['corner_id']}")
            for c in range(1, len(mt.conversions())):
                for s in mt.SIDES:
                    for el, _ in L.ELEMENTS:
                        gap = values[f"on_{s}_{el}_{c}"] - values[f"off_{s}_{el}_{c}"]
                        if gap < gaps.get(bench, (math.inf,))[0]:
                            gaps[bench] = (gap, f"{s} {el}, conv {c}", corner["corner_id"])
        if len(report["corners"]) != GRID:
            bad.append(f"{bench}: {len(report['corners'])} corners, expected {GRID}")
        runs.append(f"| {bench} | {good} / {GRID} | {', '.join(map(str, jobs))} |")
    text = ["| Bench | Points complete | Fleet job(s) |", "|---|---|---|", *runs, "",
            "Failed or incomplete: " + ("none." if not bad else ""), *[f"- {b}" for b in bad], "",
            f"## Terminal voltages (assumed limit {1.65} V)", "",
            "| Devices | Pair | Largest (V) | Device | At | Over limit |", "|---|---|---|---|---|---|"]
    for (group, q), (value, name, where) in sorted(worst.items()):
        text.append(f"| {group} | {q.upper()} | {value:.3f} | {name} | {where} | "
                    f"{'**yes**' if value > 1.65 else 'no'} |")
    text += ["", "## Input path off to VCM switch on, first trial edge", "",
             "All 21 plates per side (dummy included), conversions 1 to 3, 0.5 crossings.", "",
             "| Bench | Smallest gap (ps) | Plate | At |", "|---|---|---|---|"]
    text += [f"| {b} | {g * 1e12:.2f} | {who} | {at} |" for b, (g, who, at) in gaps.items()]
    return "\n".join(text) + "\n"


if __name__ == "__main__":
    if sys.argv[1] == "generate":
        generate(pathlib.Path(sys.argv[2]).resolve())
    else:
        print(grade(pathlib.Path(sys.argv[2]).resolve()), end="")
