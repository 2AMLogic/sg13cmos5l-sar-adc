#!/usr/bin/env python3
"""Locate the two-paths-on-one-plate flag of the `ref0` bench (issue #16).

    python3 sim/cdac-switching/overlap.py <work-dir>            # both variants' requests
    python3 sim/cdac-switching/overlap.py --grade <report.json> # table of what overlapped

The `ref0` stimulus and monitors, at the five points where the ten-point record
flagged overlap. For every bottom plate and pair of its paths, the time both
conduct (same 0.25 V overdrive criterion as the benches), and for every plate
the first and last such instant. Variants: `boost` (the circuit) and `noboost`
(VCM gates driven by the logic), the control.
"""

import gzip
import itertools
import json
import pathlib
import sys

import make_testbench as mt

L = mt.L
POINTS = [("ff", 125, 1.32), ("ss", 125, 1.08), ("ss", 125, 1.32),
          ("ss", -40, 1.08), ("ss", -40, 1.32)]
VARIANTS = {"boost": True, "noboost": False}


def paths(name):
    return ["in", "cm"] if name == L.DUMMY[0] else ["in", "cm", "rp", "rn"]


def plates():
    return [(s, name) for s in mt.SIDES for name, _ in L.ELEMENTS]


def netlist(boost):
    text, _, end = mt.netlist("ref0")
    title, rest = text.split("\n", 1)
    lines = [rest.replace(".include core.spice", f".include core_{'boost' if boost else 'noboost'}.spice")]
    meas = [{"name": "overlap_max", "expr": "vecmax(v(ovl))"}]
    for s, name in plates():
        p = f"{s}_{name}"
        lines += [f"Bany_{p} any_{p} 0 V=u(v(cnt_{p})-1.5)",
                  f"Btl_{p} tl_{p} 0 V=v(any_{p})*time*1e6",
                  f"Btf_{p} tf_{p} 0 V=v(any_{p})*({end:.9g}-time)*1e6"]
        meas += [{"name": f"last_{p}", "expr": f"vecmax(v(tl_{p}))"},
                 {"name": f"first_{p}", "expr": f"vecmax(v(tf_{p}))"}]
        for a, b in itertools.combinations(paths(name), 2):
            q = f"{a}_{b}_{p}"
            lines.append(f"Bp_{q} p_{q} 0 V=u(v(on_{a}_{p})+v(on_{b}_{p})-1.5)")
            meas.append({"name": f"dur_{q}", "spice":
                         f".meas tran dur_{q} INTEG v(p_{q}) FROM=0 TO={end:.9g}"})
    return "\n".join([title, *lines]), meas, end


def request(boost):
    variant = "boost" if boost else "noboost"
    _, meas, end = netlist(boost)
    procs = {p: mt.SS.MOS[p] for p in ("ss", "ff")}
    temps, supplies = [-40, 125], [1.08, 1.32]
    out = mt.corner_request(f"{variant}.spice", procs, temps, supplies, end, meas)
    out["exclude"] = [{"process": p, "temperature_c": t, "supply_v": {"vdd": v}}
                      for p in procs for t in temps for v in supplies
                      if (p, t, v) not in POINTS]
    out["batch"] = {"capacity_wait_s": 600, "max_units_per_job": len(POINTS)}
    return out


def grade(path):
    opener = gzip.open if str(path).endswith(".gz") else open
    with opener(path, "rt") as handle:
        report = json.load(handle)
    _, meas, end = netlist(True)
    names = {m["name"] for m in meas}
    lines = []
    for corner in report["corners"]:
        values = {m["name"]: m.get("value") for m in corner.get("measurements", [])}
        missing = [n for n in names if not isinstance(values.get(n), (int, float))]
        if corner["status"] != "pass" or missing:
            lines.append(f"{corner['corner_id']}: INVALID, status {corner['status']}, "
                         f"{len(missing)} measurements missing")
            continue
        found = []
        for s, name in plates():
            p = f"{s}_{name}"
            durs = {f"{a}+{b}": values[f"dur_{a}_{b}_{p}"]
                    for a, b in itertools.combinations(paths(name), 2)}
            durs = {k: v for k, v in durs.items() if v > 0}
            if values[f"last_{p}"] > 0 or durs:
                first = end - values[f"first_{p}"] / 1e6
                found.append(f"  {p}: " + ", ".join(f"{k} {v * 1e12:.1f} ps" for k, v in durs.items())
                             + f"; first {first * 1e9:.3f} ns ({where(first)}), "
                             f"last {values[f'last_{p}'] / 1e6 * 1e9:.3f} ns "
                             f"({where(values[f'last_{p}'] / 1e6)})")
        lines.append(f"{corner['corner_id']}: overlap_max {values['overlap_max']:g}, "
                     f"{len(found)} plates")
        lines += found
    return "\n".join(lines)


def where(t):
    """Conversion, clock cycle and code of a time."""
    edges = mt.netlist("ref0")[1]
    k = sum(e <= t for e in edges) - 1
    if k < 0:
        return "before first edge"
    c, cycle = divmod(k, mt.CYCLES)
    what = ("sample" if cycle < mt.SAMPLE_CYCLES else
            f"trial {cycle - mt.SAMPLE_CYCLES + 1}" if cycle < mt.SAMPLE_CYCLES + L.N else
            "done" if cycle == mt.CYCLES - 2 else "idle")
    return f"conv {c} code {mt.conversions()[c]} {what} +{(t - edges[k]) * 1e9:.3f} ns"


def main(argv):
    if argv[0] == "--grade":
        print(grade(argv[1]))
        return
    work = pathlib.Path(argv[0]).resolve()
    for variant, boost in VARIANTS.items():
        directory = work / variant
        directory.mkdir(parents=True, exist_ok=True)
        (directory / f"core_{variant}.spice").write_text(mt.core(boost=boost))
        (directory / f"{variant}.spice").write_text(netlist(boost)[0])
        (directory / f"{variant}.request.json").write_text(json.dumps(request(boost), indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
