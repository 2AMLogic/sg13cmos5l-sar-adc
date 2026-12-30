#!/usr/bin/env python3
"""Probe the flagged DONE entries at vcm50, ff, -40 C, 1.32 V (issue #16).

    python3 handover.py generate <work>       # with PDK_ROOT set
    python3 locate.py run <work>
    python3 handover.py grade <work>

Each span is the elapsed time between the first and last flagged samples. Each witness reports both
path overdrives and the plate voltage from the same flagged sample.
"""

import argparse
import pathlib
from bisect import bisect_left

import locate

mt = locate.mt
PROBED = {512: ("p", "b4"), 341: ("p", "t06")}


def done_events(w, edges, found, conversion):
    """Clip the waveform events to the selected conversion's DONE clock."""
    done = conversion * mt.CYCLES + mt.CYCLES - 2
    start = bisect_left(w["time"], edges[done])
    stop = bisect_left(w["time"], edges[done + 1])
    for _, _, side, plate, pair, first, last in found:
        first, last = max(first, start), min(last, stop - 1)
        if first <= last:
            yield side, plate, pair, first, last


def refinement_times():
    """1 ps timepoints around each archived entry-to-DONE witness."""
    edges = mt.netlist("vcm50")[1]
    for c, code in enumerate(mt.conversions()):
        if code in PROBED:
            done = edges[(c + 1) * mt.CYCLES - 2]
            yield from (done + ps * 1e-12 for ps in range(300, 1101))


def enclosing_span(w, side, plate, pair, first, last):
    """Time between the nearest clear samples around a contiguous pair flag."""
    if not first or last + 1 >= len(w["time"]):
        return None
    a, b = (w[f"on_{path}_{side}_{plate}"] for path in pair.split("+"))
    if any(a[i] + b[i] > 1.5 for i in (first - 1, last + 1)):
        return None
    return w["time"][last + 1] - w["time"][first - 1]


def grade(work):
    point, w = locate.load_run(work)
    if point["bench"] != "vcm50":
        raise ValueError(f"expected the vcm50 bench, got {point['bench']}")
    edges = mt.netlist(point["bench"])[1]
    found = locate.events(w)
    text = [(f"Point: {point['bench']}, {point['corner']}, "
             f"source overrides {point['source'] or 'none'}.")]
    if point.get("circuit_sha256"):
        text += ["", f"Circuit SHA-256 `{point['circuit_sha256']}`. "
                 f"{len(w['time'])} saved timepoints through {w['time'][-1]*1e9:.3f} ns."]
    for conversion, code in enumerate(mt.conversions()[1:], 1):
        if code not in PROBED:
            continue
        done = conversion * mt.CYCLES + mt.CYCLES - 2
        if not locate.observed(w["time"], edges[done], edges[done + 1]):
            text += ["", f"## Entry to DONE after code {code} (conversion {conversion})", "",
                     (f"**Incomplete:** the saved waveform does not cover {edges[done] * 1e9:.2f} "
                      f"to {edges[done + 1] * 1e9:.2f} ns. No plates counted.")]
            continue
        events = list(done_events(w, edges, found, conversion))
        plates = {(side, plate) for side, plate, _, _, _ in events}
        text += ["", f"## Entry to DONE after code {code} (conversion {conversion})", "",
                 f"{len(plates)} unique plates flagged.", "",
                 "| Path pair | Plates flagged |", "|---|---|"]
        for pair in sorted({row[2] for row in events}):
            names = sorted({f"{s}_{p}" for s, p, paths, _, _ in events if paths == pair})
            text.append(f"| {pair} | {len(names)} ({', '.join(names)}) |")

        side, plate = PROBED[code]
        witnesses = [(pair, first, last) for s, p, pair, first, last in events
                     if (s, p) == (side, plate)]
        if not witnesses:
            text += ["", f"No flagged samples on {side}_{plate}."]
            continue
        text += ["", "| Plate | Flagged span | Witness time (ns) | Plate (V) | Path overdrives (V) | Enclosing clear samples apart (ps) |",
                 "|---|---|---|---|---|---|"]
        terminals = []
        for pair, first, last in witnesses:
            i, readings = locate.peak_overlap(w, side, plate, pair, first, last)
            overdrives = ", ".join(f"{path} {data[0]:.3f}" for path, data in readings)
            span = f"{(w['time'][last] - w['time'][first]) * 1e12:.2f} ps ({last - first + 1} samples)"
            if first == last:
                span = "one sample, duration unresolved"
            outer = enclosing_span(w, side, plate, pair, first, last)
            bound = "—" if outer is None else f"{outer * 1e12:.2f}"
            text.append(f"| {side}_{plate} | {span} | {w['time'][i] * 1e9:.5f} | "
                        f"{w[f'bp_{side}_{plate}'][i]:+.3f} | {overdrives} | {bound} |")
            for path, (_, gate, gv, other, ov) in readings:
                terminals.append(f"| {pair} | {path} | {gate} | {gv:+.5f} | {other} | {ov:+.5f} |")
        text += ["", "| Flag | Path | Gate | V | Other channel terminal | V |",
                 "|---|---|---|---:|---|---:|", *terminals]
    if locate.observed(w["time"], 0, mt.netlist(point["bench"])[2]):
        gate, source = w["enb_in_b4"], w["bp_p_b4"]
        i = max(range(len(gate)), key=lambda j: abs(gate[j] - source[j]))
        text += ["", f"Parking PMOS XMpkp_p_b4 peak |VGS| {abs(gate[i] - source[i]):.5f} V "
                 f"at {w['time'][i] * 1e9:.5f} ns. Gate {gate[i]:+.5f} V, source {source[i]:+.5f} V."]
    return "\n".join(text) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "grade"))
    parser.add_argument("work", type=pathlib.Path)
    parser.add_argument("--refine", action="store_true", help="1 ps breakpoints around the DONE witnesses")
    args = parser.parse_args()
    if args.command == "generate":
        locate.deck(args.work, "vcm50", "ff", "-40", "1.32",
                    breakpoints=list(refinement_times()) if args.refine else ())
    else:
        print(grade(args.work), end="")


if __name__ == "__main__":
    main()
