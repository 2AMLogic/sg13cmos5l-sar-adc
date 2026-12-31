#!/usr/bin/env python3
"""Compare the fleet replicate points with the archived local ones, measurement by measurement.

    python3 compare.py
"""
import gzip
import json
import pathlib

here = pathlib.Path(__file__).parent
old_dir = here.parent / "20261230-isolated-well-grid"
replicates = json.load(gzip.open(here / "replicates.report.json.gz"))
for bench, report in zip(("slow", "ref0", "drive5"), replicates, strict=True):
    old = json.load(gzip.open(old_dir / f"{bench}.report.json.gz"))
    rows = {c["corner_id"]: c for r in old for c in r["corners"]}
    for corner in report["corners"]:
        a = {m["name"]: m for m in rows[corner["corner_id"]]["measurements"]}
        b = {m["name"]: m for m in corner["measurements"]}
        if a.keys() != b.keys():
            raise ValueError(f"{bench}: measurement names differ")
        worst = {}

        def note(kind, x, y, name):
            worst[kind] = max(worst.get(kind, (0.0, name)), (abs(x - y), name))

        for name in a:
            x, y = a[name].get("value"), b[name].get("value")
            if x is None or y is None:
                if x != y:
                    raise ValueError(f"{bench} {name}: {x} != {y}")
                continue
            kind = ("edge time (s)" if name.startswith(("tinput_", "tclamp_"))
                    else "charge (C)" if name.startswith("q_")
                    else "crossing count" if "crossings" in a[name] else "voltage (V)")
            note(kind, x, y, name)
            series, other = a[name].get("crossings"), b[name].get("crossings")
            if series:
                if series["edges"] != other["edges"]:
                    raise ValueError(f"{bench} {name}: crossing directions differ")
                for t, u in zip(series["times"], other["times"], strict=True):
                    note("drive crossing time (s)", t, u, name)
        print(bench, corner["corner_id"], len(a), "measurements")
        for kind, (delta, name) in sorted(worst.items()):
            print(f"  largest {kind} difference {delta:.3g} ({name})")
