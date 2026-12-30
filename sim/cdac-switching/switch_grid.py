#!/usr/bin/env python3
"""Characterize every CDAC switch, booster and element drive in the settling transient."""

import argparse
import math
from bisect import bisect_right
from collections import defaultdict
import hashlib
import json
import pathlib

import grade as gr
import locate
import make_testbench as mt
import stress


def pin_groups():
    """Read every MOS instance from the two analog sides, including every booster copy."""
    groups = {}
    for side in mt.SIDES:
        for line in mt.side(side):
            instance, *fields = line.split()
            if not instance.startswith("XM"):
                continue
            device = instance[2:]
            kind, tag = device.split("_", 1)
            if kind in stress.GROUPS:
                group = stress.GROUPS[kind]
            elif kind == "in":
                group = "input switch"
            elif kind == "ms":
                group = "top-plate clamp"
            elif kind in mt.SS.BOOT:
                if tag.endswith("v"):
                    group = "VCM booster"
                elif tag.endswith("c"):
                    group = "clamp booster"
                else:
                    group = "input booster"
            else:
                raise ValueError(f"unclassified switch or booster {instance}")
            groups[device] = (group, fields[:4])
    return groups


def request(bench):
    req = mt.request(bench)
    # klt adds every vector referenced by an expr, spice card or crossings series.
    req["options"]["save_vectors"] = ["v(vddr)"]
    if bench == "slow":
        return req
    measures = req["measurements"]
    measures.extend(stress.gap_measurements(bench))
    for device, (_, pins) in pin_groups().items():
        for quantity in mt.SS.TERMINALS:
            measures.append({"name": f"pin_{quantity}_{device}",
                             "expr": mt.terminal_max(pins, quantity)})
        if pins[3].startswith("n_"):
            d, _, source, body = pins
            for terminal in (source, d, "vddr"):
                name = f"junction_{device}_{terminal}"
                measures.append({"name": name, "expr": f"vecmax(v({body})-v({terminal}))"})
    for net in locate.expected_edges():
        measures.append(mt.at(f"initial_{net}", net, mt.T0 - 1e-9))
        measures.append({"name": net, "crossings": {"signal": f"v({net})",
                         "level": {"frac_of": "vdd", "fraction": 0.5}, "edge": "either",
                         "from": mt.T0 - 1e-9}})
    # Net signed source charge over the same intervals as q_refp/q_refn.
    _, edges, _ = mt.netlist(bench)
    for c in gr.CONVS:
        start = edges[c * mt.CYCLES + mt.SAMPLE_CYCLES]
        stop = edges[(c + 1) * mt.CYCLES - 1]
        measures.append({"name": f"q_vcm{c}", "spice":
                         f".meas tran q_vcm{c} INTEG i(vcm_s) FROM={start:.9g} TO={stop:.9g}"})
    measures.append({"name": "end_time", "expr": "vecmax(time)"})
    return req


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "core.spice").write_text(mt.core())
    for bench in mt.BENCHES:
        (directory / f"{bench}.spice").write_text(mt.netlist(bench)[0])
        (directory / f"{bench}.request.json").write_text(json.dumps(request(bench), indent=2) + "\n")


def drive_events(measurement, initial, intended, edges, end, vdd):
    """Assign observed crossings to windows of constant intended drive.

    The first crossing into a requested state can be late, even by a clock.
    Subsequent departures and returns in that window are extra edge pairs.
    Leave unmatched departures and missed requests visible.
    """
    series = measurement.get("crossings") or {}
    times, directions = series.get("times", []), series.get("edges", [])
    if (series.get("truncated") is not False or series.get("level") != vdd / 2
            or not len(directions) == len(times) == measurement.get("value")
            or any(not math.isfinite(t) or not mt.T0 - 1e-9 <= t <= end for t in times)
            or any(a >= b for a, b in zip(times, times[1:]))):
        raise ValueError("incomplete or invalid crossing series")
    # Parking drives are high during reset. The first expected edge can be
    # absent for a drive that stays off throughout the stimulus.
    expected_initial = next(iter(intended.values()), "rise") == "fall"
    high = initial > vdd / 2
    faults = [] if high == expected_initial else ["incorrect level before first clock"]
    windows = [(mt.T0 - 1e-9, expected_initial)] + [
        (edges[k], direction == "rise") for k, direction in intended.items()]
    extra, latency = [], []
    index = 0
    for j, (start, want) in enumerate(windows):
        stop = windows[j + 1][0] if j + 1 < len(windows) else math.inf
        acquired = high == want
        if j and acquired:
            faults.append(f"no transition into requested level at {start:.9g} s")
        away = None
        while index < len(times) and times[index] < stop:
            t, direction = times[index], directions[index]
            if direction != ("fall" if high else "rise"):
                raise ValueError("crossings disagree with initial level or preceding edge")
            high = not high
            index += 1
            if high != want:
                away = t
            elif not acquired:
                if j:
                    latency.append((t - start, start))
                acquired = True
            elif away is not None:
                extra.append((away, t))
                away = None
        if not acquired or away is not None:
            faults.append(f"did not hold requested level through window starting {start:.9g} s")
    return extra, latency, faults


def timing_intervals(values, timing):
    """All clamp releases and both path crossings must lie in that first trial."""
    gaps, invalid = stress.corner_gaps(values, timing)
    if invalid:
        raise ValueError(f"missing or late first-trial handover {invalid[0]}")
    release = {}
    for c, start, stop in timing:
        for side in mt.SIDES:
            clamp = values[f"tclamp_{side}{c}"]
            for el, _ in mt.L.ELEMENTS:
                opened = values[f"tinput_{side}_{el}_{c}"]
                if not (start <= clamp < stop and start <= opened < stop):
                    raise ValueError(f"invalid clamp/input release {side} {el}, conv {c}")
                release[f"{side} {el}, conv {c}"] = opened - clamp
    return gaps, release


def point_data(row, names, timing, wanted, edges, end):
    values, fault = gr.corner_values(row, names)
    if fault:
        raise ValueError(fault)
    if abs(values["end_time"] - end) > 1e-12:
        raise ValueError(f"transient stops at {values['end_time']:.9g} s, expected {end:.9g} s")
    gaps, release = timing_intervals(values, timing)
    at = {m["name"]: m for m in row["measurements"]}
    drives = {net: drive_events(at[net], values[f"initial_{net}"], schedule, edges,
                                end, row["supply_v"]["vdd"]) for net, schedule in wanted.items()}
    return values, gaps, release, drives


def following_strobes(start, stop, conversion, edges, errors):
    """First graded strobe at or after departure on each schedule, in this conversion."""
    found = {}
    if conversion in gr.CONVS:
        first = conversion * mt.CYCLES + mt.SAMPLE_CYCLES
        for label, residuals in errors.items():
            for trial in range(mt.L.N):
                strobe = edges[first + trial] + mt.STROBE[label]
                if strobe >= start:
                    found[label] = (abs(residuals[conversion, trial]), strobe <= stop)
                    break
    return found


def grade(directory, benches, slow_directory):
    groups = pin_groups()
    wanted = locate.expected_edges()
    digest = hashlib.sha256(mt.core().encode()).hexdigest()
    expected = gr.expected_points(mt.request("drive")["corners"])
    slow_report, slow, bad = gr.load(slow_directory, "slow")
    if gr.circuit_of(slow_report, "slow") != digest:
        raise ValueError("slow reference uses a different circuit")
    for where in list(slow):
        fault = gr.baseline_fault(slow[where])
        if fault:
            bad.append(f"slow {where}: {fault}")
            del slow[where]
    out = ["# CDAC switch and drive measurements", "",
           f"Circuit SHA-256 `{digest}`. Fast clocks {mt.TCLK * 1e9:g} ns, "
           f"slow clock {mt.TCLK * mt.SLOW * 1e9:g} ns. "
           f"{len(slow)}/{len(expected)} validated slow references.", ""]
    for bench in benches:
        if bench == "slow":
            continue
        if not (directory / f"{bench}.report.json.gz").exists():
            bad.append(f"{bench}: all {len(expected)} points missing")
            continue
        reports = gr.read_reports(directory, bench)
        if gr.circuit_of(reports[0], bench) != digest:
            raise ValueError(f"{bench}: report uses a different circuit from the generated array")
        names = {m["name"] for m in request(bench)["measurements"]}
        _, edges, end = mt.netlist(bench)
        timing = list(stress.first_trials(bench))
        peaks, pulses, missing_edges = {}, defaultdict(list), []
        gaps, release = [], []
        junction = defaultdict(list)
        charge = defaultdict(list)
        incomplete, violations = [], []
        valid, overlap, parked, gates = 0, 0, 0, 0
        longest = None
        late = defaultdict(list)
        # (strobe, net) errors are inclusive of preceding switching and settling.
        for where, row in gr.distinct_corners((c for r in reports for c in r["corners"]),
                                              expected, bench, incomplete):
            try:
                values, point_gaps, lags, events = point_data(row, names, timing, wanted, edges, end)
            except ValueError as error:
                incomplete.append(f"{bench} {where}: {error}")
                continue
            valid += 1
            switching = gr.switching(values)
            overlap = max(overlap, switching["overlap"])
            parked = max(parked, switching["park"])
            gates += switching["trial_ok"]
            gaps.extend((v, plate, where) for plate, v in point_gaps.items())
            release.extend((v, plate, where) for plate, v in lags.items())
            peak = max(v for k, v in values.items() if k.startswith("pin_"))
            if (peak > gr.VMAX or switching["overlap"] or switching["park"] or not switching["trial_ok"]
                    or min(point_gaps.values()) <= 0 or min(lags.values()) <= 0):
                violations.append((where, peak, switching, min(point_gaps.values()), min(lags.values())))
            for source in ("refp", "refn", "vcm"):
                charge[source].extend((abs(values[f"q_{source}{c}"]), where, c) for c in gr.CONVS)
            for device, (group, pins) in groups.items():
                for q in mt.SS.TERMINALS:
                    value = values[f"pin_{q}_{device}"]
                    if value > peaks.get((group, q), (-1,))[0]:
                        peaks[group, q] = (value, device, where)
                if pins[3].startswith("n_"):
                    for terminal in (pins[0], pins[2], "vddr"):
                        kind = "VDD isolation tub" if terminal == "vddr" else "channel terminal"
                        junction[kind].append((values[f"junction_{device}_{terminal}"], device, terminal, where))
            errs = {s: gr.errors(values, slow[where], s) for s in mt.STROBE} if where in slow else {}
            for net, (extra, arrivals, faults) in events.items():
                missing_edges.extend(f"{where} {net}: {f}" for f in faults)
                for delay, start in arrivals:
                    cycle = locate.cycle_name(bisect_right(edges, start) - 1)
                    if delay >= mt.TCLK:
                        late[net].append((delay, where, cycle))
                    if longest is None or delay > longest[0]:
                        longest = (delay, net, where, cycle)
                for a, b in extra:
                    k = bisect_right(edges, a) - 1
                    strobes = following_strobes(a, b, k // mt.CYCLES, edges, errs)
                    pulses[net].append((b - a, where, k, strobes))
        out += [f"## {bench}", "", f"Complete points {valid}/{len(expected)}. "
                f"Every complete point covers {len(groups)} MOS devices, {len(wanted)} drive nets "
                f"and {len(timing) * len(locate.plates())} first-trial handovers.", ""]
        bad.extend(incomplete)
        if not valid:
            continue
        out += ["| Group | Pair | Peak (V) | Device | Corner | Over 1.65 V |",
                "|---|---|---:|---|---|---|"]
        for (group, q), (value, device, where) in sorted(peaks.items()):
            out.append(f"| {group} | {q.upper()} | {value:.5f} | XM{device} | {where} | "
                       f"{'yes' if value > gr.VMAX else 'no'} |")
        out += ["", "| Timing | Extreme | ps | Plate | Corner |", "|---|---|---:|---|---|"]
        for label, rows in (("input off to VCM on", gaps), ("clamp off to input off", release)):
            for pick in (min, max):
                if rows:
                    v, plate, where = pick(rows)
                    out.append(f"| {label} | {pick.__name__} | {v * 1e12:.2f} | {plate} | {where} |")
        out += ["", f"Most plates with simultaneous paths {overlap:g}. Largest parking monitor "
                f"{parked:g}. Correct trial gates {gates}/{valid}.", "",
                "| Source | Largest magnitude of net charge, first trial to IDLE (pC) | Corner | Code |",
                "|---|---:|---|---:|"]
        for source, label in (("refp", "VREFP"), ("refn", "VREFN"), ("vcm", "VCM")):
            q, where, c = max(charge[source])
            out.append(f"| {label} | {q * 1e12:.3f} | {where} | {mt.conversions()[c]} |")
        if violations:
            out += ["", "Points outside a switch-voltage, conduction or timing requirement.", "",
                    "| Corner | Peak pair (V) | Overlap | Parking | Trial gate correct | "
                    "Minimum gap (ps) | Minimum clamp separation (ps) |", "|---|---:|---:|---:|---|---:|---:|"]
            for where, peak, state, gap, lag in violations:
                out.append(f"| {where} | {peak:.5f} | {state['overlap']:g} | {state['park']:g} | "
                           f"{state['trial_ok']} | {gap*1e12:.2f} | {lag*1e12:.2f} |")
        for kind, rows in sorted(junction.items()):
            v, dev, pin, where = max(rows)
            out += ["", f"Largest signed switched p-well minus {kind} potential "
                    f"{v:+.5f} V (XM{dev}, {pin}, {where})."]
        if longest:
            delay, net, where, cycle = longest
            out += ["", f"Latest first crossing into an intended level {delay * 1e9:.3f} ns after "
                    f"its clock edge ({net}, {where}, {cycle})."]
        if late:
            out += ["", "| Drive | Intended edges delayed ≥ 1 clock | Latest (ns) | Corner and cycle |",
                    "|---|---:|---:|---|"]
            for net, rows in sorted(late.items()):
                delay, where, cycle = max(rows)
                out.append(f"| {net} | {len(rows)} | {delay*1e9:.3f} | {where}, {cycle} |")
        out += ["", "Extra excursions cross half the corner supply away from a requested level "
                "and return before the next requested change. Width is between interpolated crossings. "
                "For each strobe schedule, the residual is the total absolute input-referred error at "
                "the first graded strobe in that conversion at or after the departure. The counts "
                "give excursions still active at that strobe. Startup has no graded strobe.", "",
                "| Drive | Corners | Excursions | Longest (ps) | Corner and cycle | "
                "Active at a / b | Worst a / b residual (LSB) |", "|---|---:|---:|---:|---|---:|---|"]
        for net, rows in sorted(pulses.items()):
            duration, where, k, _ = max(rows, key=lambda r: r[0])
            worst = [max((e[s][0] for _, _, _, e in rows if s in e), default=None) for s in mt.STROBE]
            active = [sum(e[s][1] for _, _, _, e in rows if s in e) for s in mt.STROBE]
            errors = " / ".join("—" if x is None else f"{x:.4f}" for x in worst)
            out.append(f"| {net} | {len({r[1] for r in rows})} | {len(rows)} | {duration*1e12:.2f} | "
                       f"{where}, {locate.cycle_name(k)} | {active[0]} / {active[1]} | {errors} |")
        out += ["", f"{len(missing_edges)} unmatched intended levels or edge departures."]
        out.extend(f"- {x}" for x in missing_edges)
        out.append("")
    out += ["## Failed, invalid or missing points", "", *(["- " + b for b in bad] or ["None."])]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["generate", "grade"])
    parser.add_argument("directory", type=pathlib.Path)
    parser.add_argument("--benches", nargs="+", choices=gr.FAST, default=["ref0", "drive", "drive5"])
    parser.add_argument("--slow-directory", type=pathlib.Path)
    args = parser.parse_args()
    if args.command == "generate":
        generate(args.directory)
    else:
        print(grade(args.directory, args.benches, args.slow_directory or args.directory), end="")
