#!/usr/bin/env python3
"""Generate the CDAC sizing probes and summarize their klt simulation reports."""

import argparse
import json
import math
from pathlib import Path

import make_testbench as mt

# Reference widths (VCM, VREFP, VREFN) and the short delay (stages, length in um).
# v1 to v3 drive the VCM gates straight from the logic, as the records of
# 20261229 did; "boost" is make_testbench's circuit with the VCM boosters.
SIZINGS = {
    "v1": ((300, 200, 80), (2, 0.2)),
    "v2": ((400, 300, 120), (2, 0.13)),
    "v3": ((200, 100, 40), (2, 0.2)),
    "boost": (mt.REF_WIDTHS, mt.DELAY["dly_short"]),
}
TRIALS = range(1, 6)
SAMPLES = {**mt.STROBE, "d": mt.TCLK + mt.PROBE_REFERENCE_OFFSET}
FIRST_EDGE = mt.T0 + mt.SAMPLE_CYCLES * mt.TCLK
EVENTS = (
    ("clamp", "v(g_pc)-v(vcmn)", mt.VON, "FALL"),
    ("in", "v(g_p)-v(in_p)", mt.VON, "FALL"),
    ("trial", "v(trial)-0.5*v(vddr)", 0, "RISE"),
    ("cm", "v(en_cm_t01)-0.5*v(vddr)", 0, "RISE"),
    ("ref", "v(en_hi_t01)-0.5*v(vddr)", 0, "RISE"),
)


def write_case(work, name, core, deck, request):
    work.mkdir(parents=True, exist_ok=True)
    (work / "core.spice").write_text(core)
    (work / f"{name}.spice").write_text(deck)
    (work / f"{name}.request.json").write_text(json.dumps(request, indent=1) + "\n")


def probe_deck(*, reltol=mt.RELTOL, rshunt=True):
    deck, edges, _ = mt.netlist("ref0", probe=True, reltol=reltol, rshunt=rshunt)
    for name, expr, _, _ in EVENTS:
        deck += f"Bprobe_{name} probe_{name} 0 V={expr}\n"
    return deck, edges


def generate(work, variant, processes, temperatures, supplies, historical):
    widths, delay = SIZINGS[variant]
    core = mt.core(ref_widths=widths, short_delay=delay, monitors=False,
                   boost=variant == "boost")
    deck, edges = probe_deck(reltol="1e-3" if historical else mt.RELTOL, rshunt=not historical)
    measures = []
    for name, _, level, direction in EVENTS:
        # The t01 VREFP gate is measured on trial 2. All other events are trial 1.
        start = FIRST_EDGE + (mt.TCLK if name == "ref" else 0)
        measures.append({"name": name, "spice": f".meas tran {name} WHEN "
                         f"v(probe_{name})={level} {direction}=1 TD={start:.9g}"})
    for trial in TRIALS:
        edge = edges[mt.SAMPLE_CYCLES + trial - 1]
        for name, dt in SAMPLES.items():
            measures.append(mt.at(f"{name}{trial}", "d", edge + dt))
    stop = FIRST_EDGE + len(TRIALS) * mt.TCLK + mt.TCQ
    request = mt.corner_request(f"{variant}.spice", processes, temperatures, supplies, stop, measures)
    write_case(work / variant, variant, core, deck, request)


def startup(work):
    """At the failed corner, check DC initialization and the first 2 ns of transient."""
    for bench in ("probe", "ref0"):
        probe = bench == "probe"
        core = mt.core(monitors=not probe)
        for rshunt in (False, True):
            name = f"{bench}-{'shunt' if rshunt else 'no-shunt'}"
            if probe:
                deck, _ = probe_deck(rshunt=rshunt)
            else:
                deck, _, _ = mt.netlist("ref0", rshunt=rshunt)
            measures = [mt.at(f"startup_{node}", node, 1.9e-9) for node in ("vdd", "top_p", "top_n")]
            request = mt.corner_request(f"{name}.spice", {"ss": "mos_ss"}, [27], [1.08],
                                        2e-9, measures)
            request["options"]["timeout_s"] = 300
            write_case(work / name, name, core, deck, request)


def summarize(corner):
    status = corner["status"]
    measurements = {m["name"]: m.get("value") for m in corner.get("measurements", [])}
    names = [f"{name}{trial}" for trial in TRIALS for name in SAMPLES]
    names += [event[0] for event in EVENTS]
    missing = [name for name in names if not isinstance(measurements.get(name), (int, float))
               or not math.isfinite(measurements[name])]
    if status != "pass" or missing:
        codes = dict.fromkeys(d["code"] for d in corner.get("diagnostics", []) if "code" in d)
        diagnostics = ", ".join(codes)
        outcome = "incomplete" if status == "pass" else status
        return f"{outcome}, {len(missing)} missing or nonfinite ({diagnostics or 'no diagnostics'})"
    gain = abs(measurements["d1"] / mt.vdiff(1023))
    if gain == 0:
        return "invalid sample-to-comparator gain"
    lsb = gain * mt.VREF / 512
    errors = []
    for name in mt.STROBE:
        residuals = [(measurements[f"{name}{trial}"] - measurements[f"d{trial}"]) / lsb
                     for trial in TRIALS]
        errors.append(f"{name}[" + " ".join(f"{value:+.2f}" for value in residuals) + "]")
    times = [f"{name}={(measurements[name] - FIRST_EDGE) * 1e9:.2f}" for name, *_ in EVENTS]
    return " ".join(errors + times)


def report(paths):
    for path in paths:
        result = json.loads(path.read_text())
        print(f"{path} {result['status']}")
        corners = result.get("corners", [])
        if not corners:
            print("  no corner results")
        for corner in corners:
            print(f"  {corner['corner_id']:18} {summarize(corner)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    gen = commands.add_parser("generate", help="write sizing-probe decks and klt requests")
    gen.add_argument("work", type=Path)
    gen.add_argument("--variant", choices=(*SIZINGS, "all"), default="v2")
    gen.add_argument("--corner", choices=mt.SS.MOS.values(), help="default: mos_tt and mos_ss")
    gen.add_argument("--vdd", type=float, choices=(1.08, 1.2, 1.32), help="default: 1.08 and 1.2 V")
    gen.add_argument("--temp", type=int, choices=(-40, 27, 125), help="default: -40 and 27 C")
    gen.add_argument("--grid", action="store_true",
                     help="all 45 points (five MOS corners, three temperatures and supplies)")
    gen.add_argument("--historical", action="store_true", help="use reltol=1e-3 and omit rshunt")
    op = commands.add_parser("startup", help="write short probe and ref0 comparisons with and without rshunt")
    op.add_argument("work", type=Path)
    grade = commands.add_parser("report", help="summarize sizing-probe klt report files")
    grade.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    if args.command == "generate":
        sections = ("mos_tt", "mos_ss") if args.corner is None else (args.corner,)
        processes = {k: v for k, v in mt.SS.MOS.items() if v in sections}
        temperatures = (-40, 27) if args.temp is None else (args.temp,)
        supplies = (1.08, 1.2) if args.vdd is None else (args.vdd,)
        if args.grid:
            processes, temperatures, supplies = mt.SS.MOS, (-40, 27, 125), (1.08, 1.2, 1.32)
        variants = SIZINGS if args.variant == "all" else (args.variant,)
        for variant in variants:
            generate(args.work, variant, processes, temperatures, supplies, args.historical)
    elif args.command == "startup":
        startup(args.work)
    else:
        report(args.paths)


if __name__ == "__main__":
    main()
