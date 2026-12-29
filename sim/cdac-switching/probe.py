#!/usr/bin/env python3
"""One-corner debug probe of the switching circuit (NOT a grid record).

    python3 sim/cdac-switching/probe.py <work-dir>   # needs ngspice and $PDK_ROOT

tt, 27 C, 1.2 V, ideal reference sources, the first conversion, whose
trial words are those of code 512 (a first decision, then groups returning to
VCM) with a full-scale differential input held from t = 0. The circuit is make_testbench's `core.spice` without the
checker sources (Bon_, Bcnt_, Bovl, Bpark), with a looser reltol, so that it
finishes on one core. The waveforms are written in stages, so a run that is cut
short still grades the trials it reached. Each trial's error at the strobe is
against the same node just before the next controller edge.
"""

import os
import pathlib
import re
import subprocess
import sys

import make_testbench as mt

VECTORS = ("v(d) v(clk) v(sample_en) v(trial) v(ck) v(cktop) v(dac8) v(g_p) v(in_p) v(g_pc) "
           "v(bp_p_t01) v(bp_n_t01) v(bp_p_t09) v(top_p) v(top_n) v(en_cm_t01) v(en_hi_t01)")
STOPS = [12, 32, 34, 36, 39, 42, 43, 46, 48, 52, 55, 58, 65, 75, 85, 96]     # ns
SAMPLE_END = 33.25e-9    # sample_en falls: edge 4 plus the controller delay


def deck(work):
    pdk = pathlib.Path(os.environ["PDK_ROOT"]) / "ihp-sg13cmos5l/libs.tech/ngspice"
    mt.CODES = [1023]
    text, edges, _ = mt.netlist("ref0")
    core = "\n".join(line for line in mt.core().splitlines()
                     if not re.match(r"B(on|cnt|ovl|park)", line))
    (work / "core.spice").write_text(core + "\n")
    title, rest = text.split("\n", 1)
    rest = rest.replace("reltol=5e-4", "reltol=2e-3")
    rest = "".join(line for line in rest.splitlines(True) if not line.startswith("Bov_"))
    rest = re.sub(r"Vsrc_p src_p 0 pwl\([^)]*\)", "Vsrc_p src_p 0 0.99902", rest)
    rest = re.sub(r"Vsrc_n src_n 0 pwl\([^)]*\)", "Vsrc_n src_n 0 0.00098", rest)
    control = ["set filetype=ascii", "set num_threads=1", f"stop when time > {STOPS[0]}n",
               f"tran 200p {STOPS[-1] + 4}n 0 200p"]
    for i, stop in enumerate(STOPS):
        control.append(f"write w{stop}.raw {VECTORS}")
        if i + 1 < len(STOPS):
            control += ["delete all", f"stop when time > {STOPS[i + 1]}n", "resume"]
    head = [f".lib {pdk}/models/cornerMOSlv.lib mos_tt",
            f".lib {pdk}/models/cornerCAP.lib cap_typ", ".temp 27", ".control",
            f"pre_osdi {pdk}/osdi/psp103.osdi", f"pre_osdi {pdk}/osdi/cap_cmomi.osdi", ".endc"]
    (work / "deck.spice").write_text("\n".join([title, *head, rest + ".control", *control,
                                                ".endc", ".end"]) + "\n")
    return edges


def read(path):
    """ASCII rawfile as a list of {name: value} points."""
    lines = path.read_text().split("\n")
    start = lines.index("Variables:") + 1
    stop = lines.index("Values:")
    names = [line.split()[1] for line in lines[start:stop]]
    numbers = []
    for line in lines[stop + 1:]:
        if line.strip():
            numbers.append(float(line.split()[-1]))
    n = len(names)
    return [dict(zip(names, numbers[i:i + n])) for i in range(0, len(numbers), n)]


def at(points, name, t):
    for a, b in zip(points, points[1:]):
        if a["time"] <= t <= b["time"]:
            f = (t - a["time"]) / ((b["time"] - a["time"]) or 1)
            return a[name] + f * (b[name] - a[name])
    return None


def first(points, after, condition):
    for point in points:
        if point["time"] > after and condition(point):
            return point["time"]
    return None


def report(points, edges):
    half = 0.6
    lines = []
    events = [
        ("sample_en falls", lambda p: p["v(sample_en)"] < half),
        ("clamp off (VGS < 0.25 V)", lambda p: p["v(g_pc)"] - 0.5 < 0.25),
        ("input switch off (VGS < 0.25 V)", lambda p: p["v(g_p)"] - p["v(in_p)"] < 0.25),
        ("trial gate rises", lambda p: p["v(trial)"] > half),
        ("VCM switch gate rises", lambda p: p["v(en_cm_t01)"] > half),
        ("VREF switch gate rises (trial 2)", lambda p: p["v(en_hi_t01)"] > half),
    ]
    for name, condition in events:
        t = first(points, SAMPLE_END - 0.2e-9, condition)
        lines.append(f"{name}: " + (f"{t * 1e9:.3f} ns" if t else "not reached"))
    gain = None
    for trial in range(1, mt.L.N + 1):
        edge = edges[mt.SAMPLE_CYCLES + trial - 1]
        settled_at = edge + mt.TCLK + 0.15e-9
        settled = at(points, "v(d)", settled_at)
        if settled is None:
            break
        gain = gain or abs(settled) / mt.vdiff(1023)
        errors = [(at(points, "v(d)", edge + s) - settled) / gain / (mt.VREF / 512)
                  for s in mt.STROBE.values()]
        lines.append(f"trial {trial}: settled d = {settled:+.5f} V, error at strobe a "
                     f"{errors[0]:+.3f} LSB, at b {errors[1]:+.3f} LSB")
    lines.append(("sample-to-comparator gain " + (f"{gain:.4f}" if gain else "not reached"))
                 + f"; simulated to {points[-1]['time'] * 1e9:.2f} ns")
    return "\n".join(lines)


def main(argv):
    work = pathlib.Path(argv[0]).resolve()
    work.mkdir(parents=True, exist_ok=True)
    edges = deck(work)
    if "--grade-only" not in argv:
        for old in work.glob("w*.raw"):
            old.unlink()
        with open(work / "log", "w") as log:
            subprocess.run(["ngspice", "-b", "deck.spice"], cwd=work, stdout=log,
                           stderr=subprocess.STDOUT, check=False)
    raws = sorted(work.glob("w*.raw"), key=lambda p: int(p.stem[1:]))
    print(report(read(raws[-1]), edges))


if __name__ == "__main__":
    main(sys.argv[1:])
