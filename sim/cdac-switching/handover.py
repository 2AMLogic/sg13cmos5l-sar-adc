#!/usr/bin/env python3
"""Probe the flagged DONE entries at vcm50, ff, -40 C, 1.32 V (issue #16).

    python3 handover.py generate <work>       # with PDK_ROOT set
    python3 locate.py run <work>
    python3 handover.py grade <work>

The spans are lower bounds between saved samples. Each witness reports both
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


def grade(work):
    point, w = locate.load_run(work)
    if point["bench"] != "vcm50":
        raise ValueError(f"expected the vcm50 bench, got {point['bench']}")
    edges = mt.netlist(point["bench"])[1]
    found = locate.events(w)
    text = [(f"Point: {point['bench']}, {point['corner']}, "
             f"source overrides {point['source'] or 'none'}.")]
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
        text += ["", "| Plate | Flagged span | Witness time (ns) | Plate (V) | Path overdrives (V) |",
                 "|---|---|---|---|---|"]
        for pair, first, last in witnesses:
            i, readings = locate.peak_overlap(w, side, plate, pair, first, last)
            overdrives = ", ".join(f"{path} {data[0]:.3f}" for path, data in readings)
            span = locate.span(w["time"][last] - w["time"][first], first, last)
            text.append(f"| {side}_{plate} | {span} | {w['time'][i] * 1e9:.5f} | "
                        f"{w[f'bp_{side}_{plate}'][i]:+.3f} | {overdrives} |")
    return "\n".join(text) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "grade"))
    parser.add_argument("work", type=pathlib.Path)
    args = parser.parse_args()
    if args.command == "generate":
        locate.deck(args.work, "vcm50", "ff", "-40", "1.32")
    else:
        print(grade(args.work), end="")


if __name__ == "__main__":
    main()
