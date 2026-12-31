#!/usr/bin/env python3
"""Grade the `klt sim` reports of the reference-switch benches into one record.

    python3 sim/cdac-switching/grade.py <record-dir> [--write]

<record-dir> holds <bench>.report.json.gz for the benches of make_testbench.py:
`slow` and `ref0` at least. A missing bench is named in the record.
With --write, writes <record-dir>/record.md (else prints it). A corner that did
not pass in `klt sim`, or lacks a finite measurement, is listed and left out of
every aggregate. A settled reference that does not sit at the intended plate
levels is listed too, and no settling error is reported against it.
"""

import gzip
import hashlib
import importlib.util
import json
import math
import pathlib
import re
import sys
from collections import defaultdict
from itertools import product

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "adc-model"))
import params as adc_params  # noqa: E402

_SPEC = importlib.util.spec_from_file_location(
    "cdac_switching_testbench_g", pathlib.Path(__file__).with_name("make_testbench.py"))
mt = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(mt)
L = mt.L

LSB = mt.VREF / 512                       # V differential
BANDS = (0.1, 0.25)                       # LSB; 0.1 is DR-0003's settling band
VMAX = 1.65
TRIGGER_SLACK = 3e-9
GRID = 45
FAST = [n for n in mt.BENCHES if n != "slow"]
# Settled reference against the ideal plate levels: half an LSB is the margin of
# a bin-centre input; the relative part allows gain change with signal size.
BASE_LSB, BASE_REL = 0.5, 0.01
CONVS = range(1, len(mt.conversions()))


def circuit_of(report, bench):
    """Hash of the circuit a report's `bench` deck included. Raises unless the
    report was made with that bench's own deck (source resistances and clock),
    so a file name alone never assigns a source condition."""
    closure = report.get("environment", {}).get("netlist_closure") or []
    if len(closure) != 2:
        raise ValueError(f"{bench}: report does not identify its deck and included circuit")
    deck, circuit = (entry.get("sha256") for entry in closure)
    if deck != hashlib.sha256(mt.netlist(bench)[0].encode()).hexdigest():
        raise ValueError(f"{bench}: report was not made with the {bench} deck (sha256 {deck})")
    if not circuit:
        raise ValueError(f"{bench}: report does not identify its included circuit")
    return circuit


def expected_points(grid):
    expected = product((p["name"] for p in grid["process"]),
                       grid["supply_v"]["vdd"], grid["temperature_c"])
    return {f"{p}/{v:.3f}V/{t}C": (p, v, t) for p, v, t in expected}


def pvt(corner):
    return (corner.get("process"), (corner.get("supply_v") or {}).get("vdd"),
            corner.get("temperature_c"))


def distinct_corners(corners, expected, bench, bad):
    by_point = defaultdict(list)
    for corner in corners:
        name = corner.get("corner_id")
        point = pvt(corner)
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


def read_reports(directory, bench):
    """A single klt report or separately run shards of the same deck and circuit."""
    with gzip.open(directory / f"{bench}.report.json.gz", "rt") as handle:
        reports = json.load(handle)
    if isinstance(reports, dict):
        reports = [reports]
    if not reports or len({circuit_of(report, bench) for report in reports}) != 1:
        raise ValueError(f"{bench}: expected reports for one circuit")
    return reports


def load(directory, bench):
    reports = read_reports(directory, bench)
    names = {m["name"] for m in mt.measurements(bench)}
    good, bad = {}, []
    corners = (c for r in reports for c in r["corners"])
    expected = expected_points(mt.request(bench)["corners"])
    for where, corner in distinct_corners(corners, expected, bench, bad):
        values, fault = corner_values(corner, names)
        if fault:
            bad.append(f"{bench} {where}: {fault}")
        else:
            good[where] = values
    return reports[0], good, bad


def corner_values(corner, names):
    """(finite measurements, why the corner is unusable or None)."""
    values = {m["name"]: m["value"] for m in corner.get("measurements", [])
              if isinstance(m.get("value"), (int, float)) and math.isfinite(m["value"])}
    missing = sorted(names - set(values))
    if corner["status"] != "pass" or missing:
        return values, (f"status {corner['status']}, {len(missing)} measurements missing "
                        f"or not finite ({', '.join(missing[:4])})")
    return values, None


def gain(slow):
    """Sample-to-comparator attenuation, from the full-scale code's MSB trial."""
    return abs(slow["c1_t0_s"] / mt.vdiff(mt.conversions()[1]))


def baseline_fault(slow):
    """Why the settled run is no reference, or None. Checks every trial's sign
    (the decision) and level against the ideal plate levels of the trial word."""
    g = gain(slow)
    if not g > 0:
        return "no sample-to-comparator gain"
    for c in CONVS:
        code = mt.conversions()[c]
        for j, word in enumerate(mt.trial_words(code)[0]):
            want = word - code - 0.5                 # LSB, top_p - top_n
            got = slow[f"c{c}_t{j}_s"] / g / LSB
            if (got > 0) != (want > 0) or abs(got - want) > BASE_LSB + BASE_REL * abs(want):
                return (f"code {code} trial {j + 1} settled at {got:+.2f} LSB, "
                        f"expected {want:+.2f} LSB")
    return None


def errors(fast, slow, strobe):
    """{(conversion, trial): input-referred error in LSB} at one strobe."""
    g = gain(slow)
    return {(c, j): (fast[f"c{c}_t{j}_{strobe}"] - slow[f"c{c}_t{j}_s"]) / g / LSB
            for c in CONVS for j in range(L.N)}


def wrong_decisions(fast, slow, strobe):
    """Trials whose top-plate sign at the strobe differs from the settled one."""
    return sum((fast[f"c{c}_t{j}_{strobe}"] > 0) != (slow[f"c{c}_t{j}_s"] > 0)
               for c in CONVS for j in range(L.N))


def rms(values):
    return math.sqrt(sum(v * v for v in values) / len(values))


def switching(fast):
    """Checks of one fast-bench corner that need no reference run."""
    edges = mt.netlist("ref0")[1]
    count = len(mt.conversions())
    # trial gate: rise after the first trial edge, fall after the DONE edge
    windows = []
    for c in range(count):
        for edge in (c * mt.CYCLES + mt.SAMPLE_CYCLES, c * mt.CYCLES + mt.CYCLES - 2):
            expected = edges[edge] + mt.TCQ
            windows.append((expected - 0.5e-9, expected + TRIGGER_SLACK))
    sentinel = edges[-1] + mt.TCLK + mt.SENTINEL
    windows.append((sentinel - 0.05e-9, sentinel + mt.EDGE + 0.05e-9))
    lags, limit = [], {}
    for s in mt.SIDES:
        for c in CONVS:
            # the side's input switch is off when its last plate has released
            off, el = max((fast[f"tinput_{s}_{el}_{c}"], el) for el, _ in L.ELEMENTS)
            lag = off - fast[f"tclamp_{s}{c}"]
            lags.append(lag)
            if lag > limit.get(s, (-math.inf,))[0]:
                limit[s] = (lag, el)
    gaps = [fast[f"on_cm_{s}_{e}"] - fast[f"off_in_{s}_{e}"]
            for s in mt.SIDES for e in ("t01", "t15", "b1")]
    park = [fast[k] for k in fast if k.startswith("park_")]
    return {
        "overlap": fast["overlap_max"],
        "park": max(park),
        "trial_ok": all(low < fast[f"trial_{t}{k}"] < high
                        for t in ("hi", "lo") for k, (low, high) in enumerate(windows, start=1)),
        "lag_min": min(lags), "lag_max": max(lags), "limit": limit,
        "gap_min": min(gaps),
    }


VCM_BOOSTER = re.compile(r"^[a-z0-9]+v(t\d\d|b\d+|dum)_")


def voltages(fast):
    """{quantity: (largest V, device)} over the array switches and boosters."""
    out = {}

    def note(q, value, device):
        if value > out.get(q, (-9, ""))[0]:
            out[q] = (value, device)

    for s in mt.SIDES:
        for el, _ in L.ELEMENTS:
            hi, lo = fast[f"vmax_{s}_{el}"], fast[f"vmin_{s}_{el}"]
            note("plate max", hi, f"{s} {el}")
            note("plate below ground", -lo, f"{s} {el}")
            for q in mt.SS.TERMINALS:
                suffix = " (terminal)" if q == "vgb" else ""
                note(f"input switch {q.upper()}{suffix}", fast[f"sw_{q}_{s}_{el}"], f"{s} {el}")
    for key, value in fast.items():
        quantity, _, device = key.partition("_")
        if quantity in mt.SS.TERMINALS:
            if device.startswith("cm"):
                group = "VCM switch"                    # boosted gate
            elif VCM_BOOSTER.match(device):
                group = "VCM booster"
            else:
                group = "booster"                       # input and clamp, DR-0004
            note(f"{group} {quantity.upper()}", value, device)
    return out


def worst(rows, pick=max):
    corner = pick(rows, key=rows.get)
    return rows[corner], corner


def render(directory):
    data = {name: load(directory, name) for name in mt.BENCHES
            if name in ("slow", "ref0") or (directory / f"{name}.report.json.gz").exists()}
    circuits = {name: circuit_of(report, name) for name, (report, _, _) in data.items()}
    if len(set(circuits.values())) != 1:
        raise ValueError(f"reports include different circuits: {circuits}")
    benches = [name for name in FAST if name in data]
    absent = [name for name in mt.BENCHES if name not in data]
    text = [f"# CDAC switching record {directory.name}", ""]
    out = text.append
    out("Generated by `grade.py` from the `klt sim` reports beside this file. Schematic "
        "simulation of `make_testbench.py`'s netlists: transistor switches, boosters, clock "
        "sequence and decode. The controller outputs and clock are ideal. Each reference and "
        "VCM source uses the series resistance in the table. The model excludes layout "
        "parasitics, mismatch, noise and capacitor spread. Circuit: DR-0005.")
    out("")
    out("## Runs")
    out("")
    out("| Bench | VREFP and VREFN source (ohm each) | VCM source (ohm) | Points complete | Fleet job(s) |")
    out("|---|---|---|---|---|")
    for name, (report, good, _) in data.items():
        rref, rcm, _stretch = mt.BENCHES[name]
        env = report["environment"]
        remote = env.get("remote") or {}
        jobs = remote.get("job_id") or ", ".join(
            str(s.get("job_id")) for s in remote.get("fleet", remote.get("shards", [])))
        out(f"| {name} | {rref if rref >= 1 else 0} | {rcm if rcm >= 1 else 0} | "
            f"{len(good)} / {GRID} | {jobs or '—'} |")
    env = data["slow"][0]["environment"]
    if absent:
        out("")
        out(f"**Benches with no report: {', '.join(absent)}.** Nothing is concluded from them.")
    out("")
    out(f"Engine: {env['engine']} {env['engine_version']}.")
    failures = [line for _, _, bad in data.values() for line in bad]
    out("")
    out("Points that failed or lack a measurement" if failures else "No failed or missing points.")
    if failures:
        out("")
    text.extend(f"- {line}" for line in failures)

    faults = {c: baseline_fault(v) for c, v in data["slow"][1].items()}
    slow = {c: v for c, v in data["slow"][1].items() if not faults[c]}
    out("")
    out("All available settled references validated." if len(slow) == len(faults)
        else "Invalid settled references excluded from the settling results")
    if len(slow) != len(faults):
        out("")
    text.extend(f"- {c}: {why}" for c, why in faults.items() if why)
    out("")
    out("## Settling at the comparator strobe")
    out("")
    out(f"Conversions (codes {', '.join(map(str, mt.CODES))}; input at the bin centre), "
        f"10 trials each, 16 clocks of {mt.TCLK * 1e9:g} ns. Error = differential top-plate "
        "voltage at the strobe minus the same trial in the `slow` run (clock "
        f"{mt.TCLK * mt.SLOW * 1e9:g} ns, {mt.SLOW} times slower), divided by the "
        f"sample-to-comparator gain, in LSB ({LSB * 1e3:.3f} mV at VREF = {mt.VREF:.1f} V). "
        "It holds what is left of the sampling "
        f"and of every earlier switching step. The window starts at the clock edge and holds "
        f"the assumed {mt.TCQ * 1e9:.2f} ns controller delay and the decode. Strobe `a` = "
        f"{mt.STROBE['a'] * 1e9:.3f} ns (DR-0002, falling edge); `b` = "
        f"{mt.STROBE['b'] * 1e9:.1f} ns (later diagnostic strobe). "
        "`rms` is over all points, codes and trials. `wrong sign` counts trials whose "
        "top-plate sign at the strobe differs from the settled one.")
    out("")
    out("| Bench | Strobe | Worst error (LSB) | At | Worst at trial / code | rms (LSB) | rms (mV) "
        "| Worst corner rms (mV) | Points within 0.1 LSB | Within 0.25 LSB | Wrong sign | Worst rms corner |")
    out("|---|---|---|---|---|---|---|---|---|---|---|---|")
    outside = []
    for name in benches:
        fast = data[name][1]
        common = [c for c in fast if c in slow]
        for strobe in mt.STROBE:
            if not common:
                out(f"| {name} | {strobe} | no complete point | | | | | | | | | |")
                continue
            errs = {c: errors(fast[c], slow[c], strobe) for c in common}
            peak = {c: max(map(abs, e.values())) for c, e in errs.items()}
            value, corner = worst(peak)
            conv, trial = max(errs[corner], key=lambda k: abs(errs[corner][k]))
            total = rms([v for e in errs.values() for v in e.values()])
            corner_rms, rms_corner = worst({c: rms(e.values()) for c, e in errs.items()})
            within = [sum(p <= band for p in peak.values()) for band in BANDS]
            signs = {c: wrong_decisions(fast[c], slow[c], strobe) for c in common}
            wrong = sum(signs.values())
            outside.extend((name, strobe, c, peak[c], signs[c]) for c in common
                           if peak[c] > BANDS[0] or signs[c])
            out(f"| {name} | {strobe} | {value:.3f} | {corner} | {trial + 1} / {mt.conversions()[conv]} "
                f"| {total:.3f} | {total * LSB * 1e3:.3f} | {corner_rms * LSB * 1e3:.6f} "
                f"| {within[0]} / {len(peak)} | {within[1]} / {len(peak)} | {wrong} | {rms_corner} |")
    out("")
    shared = adc_params.ALLOC_DETERMINISTIC[adc_params.CDAC_KEY]
    out(f"The proposed shared allocation is {shared * 1e3:.3f} mV rms. "
        f"DR-0003 and DR-0005 reserve {adc_params.REFERENCE_SETTLING_ALLOWANCE * 1e3:.4f} mV rms for "
        f"settling and {adc_params.MISMATCH_ALLOWANCE * 1e3:.4f} mV rms for mismatch by linear addition. "
        "Compare the worst finite-source corner rms at strobe a with the settling reservation. "
        "Qualification at VREF = VDD remains open.")

    out("")
    if outside:
        out("### Points outside the 0.1 LSB or decision-sign requirement")
        out("")
        out("| Bench | Strobe | Corner | Peak magnitude (LSB) | Wrong signs |")
        out("|---|---|---|---:|---:|")
        for bench, strobe, corner, peak, wrong in outside:
            out(f"| {bench} | {strobe} | {corner} | {peak:.5f} | {wrong} |")
        out("")

    for bench in ("drive", "drive5"):
        if bench not in data:
            continue
        paired = sorted(slow.keys() & data["ref0"][1].keys() & data[bench][1].keys())
        if paired:
            out(f"### Paired finite-source increment ({bench})")
            out("")
            out("RMS of each finite-minus-ideal trial difference, input referred with that "
                "corner's validated slow gain.")
            out("")
            out("| Strobe | Matched corners | Trials | RMS (mV) |")
            out("|---|---|---|---|")
            for strobe in mt.STROBE:
                diffs = []
                for corner in paired:
                    finite, ideal = (data[b][1][corner] for b in (bench, "ref0"))
                    diffs.extend((finite[key] - ideal[key]) / gain(slow[corner]) for key in
                                 (f"c{c}_t{j}_{strobe}" for c in CONVS for j in range(L.N)))
                out(f"| {strobe} | {len(paired)} | {len(diffs)} | {rms(diffs) * 1e3:.3f} |")
            out("")

    out("### Worst error by trial (LSB, strobe `a` / `b`, over all points and codes)")
    out("")
    out("| Trial | " + " | ".join(benches) + " |")
    out("|---|" + "---|" * len(benches))
    for j in range(L.N):
        cells = []
        for name in benches:
            fast = data[name][1]
            common = [c for c in fast if c in slow]
            pair = [max((abs(v) for c in common for (_, t), v in
                         errors(fast[c], slow[c], s).items() if t == j), default=float("nan"))
                    for s in mt.STROBE]
            cells.append(" / ".join(f"{v:.3f}" for v in pair))
        out(f"| {j + 1} | " + " | ".join(cells) + " |")

    out("")
    out("### Regression trials across matched corners")
    out("")
    out("| Bench | Code | Trial | Strobe | Points | Worst error (LSB) | Corner | Wrong signs |")
    out("|---|---:|---:|---|---:|---:|---|---:|")
    for name in benches:
        fast = data[name][1]
        common = sorted(slow.keys() & fast.keys())
        if not common:
            continue
        for code, trial in ((512, 1), (341, 5)):
            conversion = mt.conversions().index(code, 1)
            for strobe in mt.STROBE:
                prefix = f"c{conversion}_t{trial - 1}_"
                residuals = {c: abs(errors(fast[c], slow[c], strobe)[conversion, trial - 1]) for c in common}
                value, corner = worst(residuals)
                wrong = sum((fast[c][prefix + strobe] > 0) != (slow[c][prefix + "s"] > 0) for c in common)
                out(f"| {name} | {code} | {trial} | {strobe} | {len(common)} | {value:.5f} | {corner} | {wrong} |")
    out("")

    out("### ref0 by point (worst error in LSB, strobe `a` / `b`)")
    out("")
    out("| Point | gain | a | b |")
    out("|---|---|---|---|")
    for corner, values in data["ref0"][1].items():
        if corner in slow:
            cells = [max(map(abs, errors(values, slow[corner], s).values())) for s in mt.STROBE]
            out(f"| {corner} | {gain(slow[corner]):.3f} | {cells[0]:.3f} | {cells[1]:.3f} |")

    # -- switching checks -------------------------------------------------
    out("")
    out("## Non-overlap, parked state, trial gate and clock sequence")
    out("")
    out(f"A path counts as conducting while its gate overdrive to either terminal exceeds "
        f"{mt.VON} V (assumed threshold). `overlap` = largest number of bottom plates with two "
        "paths conducting at once, over the whole transient. `parked` = plates that are not "
        "on the input alone at reset, mid sample window, DONE or IDLE (must be 0). `trial` = "
        "the gate made exactly the expected number of crossings at 20 % and 50 % of VDD. "
        "`lag` = input switch off minus clamp off, each off when the overdrive to both "
        "channel terminals is below that threshold; `limiting plate` = the last input "
        "device to release on each side, at its largest lag. `gap` = VCM switch on minus input path "
        "off for t01, t15 and b1 on both sides at the first graded trial. The extended "
        "switch-grid report measures every plate at all three graded first trials.")
    out("")
    out("| Bench | overlap (max) | parked violations (max) | trial gate glitch-free | lag min (ps) "
        "| lag max (ps) | limiting plate P / N | gap min (ps) |")
    out("|---|---|---|---|---|---|---|---|")
    for name in benches:
        rows = {c: switching(v) for c, v in data[name][1].items()}
        if not rows:
            out(f"| {name} | no complete point | | | | | | |")
            continue
        ok = sum(r["trial_ok"] for r in rows.values())
        plates = " / ".join(max(r["limit"][s] for r in rows.values())[1] for s in mt.SIDES)
        out(f"| {name} | {max(r['overlap'] for r in rows.values()):.0f} "
            f"| {max(r['park'] for r in rows.values()):.2f} | {ok} / {len(rows)} "
            f"| {min(r['lag_min'] for r in rows.values()) * 1e12:.0f} "
            f"| {max(r['lag_max'] for r in rows.values()) * 1e12:.0f} | {plates} "
            f"| {min(r['gap_min'] for r in rows.values()) * 1e12:.0f} |")
    rows = {c: switching(v) for c, v in data["ref0"][1].items()}
    if rows:
        low = worst({c: r["lag_min"] for c, r in rows.items()}, min)
        high = worst({c: r["lag_max"] for c, r in rows.items()})
        out("")
        out(f"ref0: smallest lag {low[0] * 1e12:.0f} ps at {low[1]}, largest "
            f"{high[0] * 1e12:.0f} ps at {high[1]} (DR-0004 benches assume 300 ps).")

    # -- charge and voltages ------------------------------------------------
    out("")
    out("## Reference charge per conversion (ref0, magnitude, pC)")
    out("")
    out("| Code | " + " | ".join(("VREFP max", "VREFN max")) + " |")
    out("|---|---|---|")
    for c in CONVS:
        cells = [max((abs(v[f"q_ref{w}{c}"]) for v in data["ref0"][1].values()),
                     default=float("nan")) * 1e12 for w in ("p", "n")]
        out(f"| {mt.conversions()[c]} | {cells[0]:.2f} | {cells[1]:.2f} |")

    out("")
    out("## Device voltages (all benches, all points)")
    out("")
    out(f"Limit {VMAX} V: VGS from the process specification; VGD, VDS and VGB assumed equal "
        "to it. This table uses the legacy monitor set. The extended switch-grid report "
        "includes the actual D, G, S and B pins of every switch and booster MOS, including "
        "the parking and reference switches.")
    out("")
    out("| Quantity | Largest (V) | Device | At | Over limit |")
    out("|---|---|---|---|---|")
    table = {}
    for name in benches:
        for corner, values in data[name][1].items():
            for q, (value, device) in voltages(values).items():
                if value > table.get(q, (-9,))[0]:
                    table[q] = (value, device, f"{name} {corner}")
    for q, (value, device, where) in table.items():
        limit = "n/a" if q.startswith("plate") else ("**yes**" if value > VMAX else "no")
        out(f"| {q} | {value:.3f} | {device} | {where} | {limit} |")
    out("")
    return "\n".join(text)


def main(argv):
    directory = pathlib.Path(argv[0]).resolve()
    text = render(directory)
    if "--write" in argv:
        with open(directory / "record.md", "x") as handle:   # records are append-only
            handle.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main(sys.argv[1:])
