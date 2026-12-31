#!/usr/bin/env python3
"""One-corner waveform probe of a full bench: locate flags, not a grid record.

    python3 locate.py deck <work> <bench> <mos> <temp> <vdd> [rref= rcm= cref= ccm=]
    python3 locate.py run <work>                    # one ngspice run, needs $PDK_ROOT
    python3 locate.py report <work> [<slow-report.json.gz>]    # flags and errors

`deck` freezes the circuit as it is now, so two circuits can be compared.
`deck` and `run` discard earlier waveforms, and `report` refuses a waveform that
is not the finished run of the deck in <work>. Schedules (`slow` has a 2x clock)
follow the bench. `report` lists every interval in which two paths of one bottom plate count as
conducting (the benches' 0.25 V criterion) with the path pair, the flagged span
(first to last flagged sample: a lower bound; one sample: unresolved) and
each path's terminal voltages where its overdrive is smallest-over-largest, and,
given a `slow` report, the settling error of every trial at this point.
"""

import array
import fcntl
import gzip
import hashlib
import itertools
import json
import os
import pathlib
import subprocess
import sys
from contextlib import contextmanager

import grade
import make_testbench as mt

L = mt.L


def plates():
    return [(s, n) for s in mt.SIDES for n, _ in L.ELEMENTS]


def path_pins(s, name):
    """{path: [(kind, gate, other)]}; the plate is the second channel terminal."""
    out = {"in": [("n", f"g_{s}", f"in_{s}"), ("n", f"en_in_{name}", f"in_{s}"),
                  ("p", f"enb_in_{name}", f"in_{s}")],
           "cm": [("n", mt.cm_switch(s, name)[1], "vcmn")]}
    if name != L.DUMMY[0]:
        to_p, to_n = ("hi", "lo") if s == "p" else ("lo", "hi")
        out["rp"] = [("p", f"enb_{to_p}_{name}", "vrefp")]
        out["rn"] = [("n", f"en_{to_n}_{name}", "vrefn")]
    return out


def vectors():
    nodes = {"d", "top_p", "top_n", "vcmn", "vrefp", "vrefn", "in_p", "in_n", "trial", "ck",
             "armed", "sample_en", "clk"}
    for s, name in plates():
        nodes.add(f"bp_{s}_{name}")
        nodes.add(f"cnt_{s}_{name}")
        for path, devices in path_pins(s, name).items():
            nodes.add(f"on_{path}_{s}_{name}")
            for _, gate, other in devices:
                nodes |= {gate, other}
        nodes |= {f"en_{x}_{name}" for x in path_pins(s, name) if x == "cm"}
    for name, _ in L.DRIVEN:
        nodes |= {f"{k}_{x}_{name}" for k in ("pre", "en", "fb") for x in ("hi", "lo", "cm")}
    return sorted(nodes)


def with_source(text, rref=None, rcm=None, cref=0.0, ccm=0.0):
    """Replace the bench's source resistances and add decoupling to ground at
    the VREFP, VREFN and VCM pins (farad; 0 adds none)."""
    lines = []
    for line in text.split("\n"):
        parts = line.split()
        name = parts[0] if parts else ""
        if name in ("Rrefp", "Rrefn", "Rcm"):
            value, cap = (rcm, ccm) if name == "Rcm" else (rref, cref)
            if value is not None:
                line = " ".join([*parts[:3], str(value)])
            lines.append(line)
            if float(cap):
                lines.append(f"C{name[1:]}dec {parts[2]} 0 {cap}")
        else:
            lines.append(line)
    return "\n".join(lines)


def deck(work, bench, mos, temp, vdd, *source, breakpoints=()):
    pdk = "$PDK_ROOT/ihp-sg13cmos5l/libs.tech/ngspice"
    pdk = os.path.expandvars(pdk)
    text, _, end = mt.netlist(bench)
    given = dict(item.split("=") for item in source)
    text = with_source(text, **{k: float(v) for k, v in given.items()})
    title, rest = text.split("\n", 1)
    rest = rest.replace("Vdd vdd 0 dc 1.2", f"Vdd vdd 0 dc {vdd}")
    head = [f".lib {pdk}/models/cornerMOSlv.lib {mt.SS.MOS[mos]}",
            f".lib {pdk}/models/cornerCAP.lib cap_typ", f".temp {temp}", ".control"]
    head += [f"pre_osdi {pdk}/osdi/{m}.osdi" for m in mt.OSDI] + [".endc"]
    control = [".control", "set num_threads=1", "save " + " ".join(f"v({n})" for n in vectors()),
               f"tran 200p {end:.9g} 0 200p", "write waves.raw", ".endc", ".end"]
    if breakpoints:
        # An unloaded PWL branch asks the transient solver to visit the window
        # boundaries. It has no electrical connection to the CDAC.
        pts = [(0.0, 0.0)] + [(t, (i % 2) * 1e-6) for i, t in enumerate(breakpoints, 1)]
        rest += f"Vrefine refine 0 pwl({mt.pwl(pts)})\nRrefine refine 0 1k\n"
    point = json.dumps({"bench": bench, "corner": f"{mos}/{float(vdd):.3f}V/{int(temp)}C",
                        "source": given, "end": end}) + "\n"
    work.mkdir(parents=True, exist_ok=True)
    with locked(work):
        discard(work)
        (work / "point.json").unlink(missing_ok=True)
        (work / "core.spice").write_text(mt.core())
        (work / "deck.spice").write_text("\n".join([title, *head, rest, *control]) + "\n")
        (work / "point.json").write_text(point)


@contextmanager
def locked(work, mode=fcntl.LOCK_EX):
    """Serialize deck changes and simulations, with shared access for readers."""
    fd = os.open(work, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, mode)
        yield fd
    finally:
        os.close(fd)


def discard(work):
    """Remove the output of an earlier run."""
    for name in ("waves.raw", "run.json", "log"):
        (work / name).unlink(missing_ok=True)


def stamp(work):
    """Hashes tying a waveform to the deck and circuit that made it."""
    return {name: hashlib.sha256((work / name).read_bytes()).hexdigest()
            for name in ("deck.spice", "core.spice", "point.json", "waves.raw")}


def run(work):
    with locked(work) as lock_fd:
        # The point file is written last, after both netlists.
        json.loads((work / "point.json").read_text())
        discard(work)
        with open(work / "log", "w") as log:
            # Keep the lock alive if this process exits while ngspice is still writing.
            subprocess.run(["ngspice", "-b", "deck.spice"], cwd=work, stdout=log,
                           stderr=subprocess.STDOUT, check=True, pass_fds=(lock_fd,))
        (work / "run.json").write_text(json.dumps(stamp(work)) + "\n")


def load_run(work):
    """(point, waveforms) of a finished, complete run of this work directory."""
    try:
        with locked(work, fcntl.LOCK_SH):
            done = json.loads((work / "run.json").read_text())
            if done != stamp(work):
                raise SystemExit(f"waveform in {work} does not belong to its deck; run it again")
            point = json.loads((work / "point.json").read_text())
            point["circuit_sha256"] = done["core.spice"]
            w = read(work / "waves.raw")
    except FileNotFoundError as error:
        raise SystemExit(f"no finished run in {work}: {error.filename} is missing")
    covered(w["time"], point["end"])
    return point, w


def covered(time, t):
    """Raise unless the waveform reaches `t`."""
    if not len(time) or time[-1] < t - 1e-12:
        raise ValueError(f"waveform ends at {time[-1] if len(time) else 0:.9g} s, needs {t:.9g} s")


def observed(time, start, end):
    """True if the saved samples span `start` to `end`."""
    return bool(len(time)) and time[0] <= start + 1e-12 and time[-1] >= end - 1e-12


def read(path):
    """Binary rawfile as {node: array of values} with 'time'."""
    with open(path, "rb") as handle:
        names, count, variables = [], 0, 0
        for raw in iter(handle.readline, b""):
            line = raw.decode().rstrip("\n")
            if line.startswith("No. Variables:"):
                variables = int(line.split(":")[1])
            elif line.startswith("No. Points:"):
                count = int(line.split(":")[1])
            elif line == "Variables:":
                names = [handle.readline().decode().split()[1] for _ in range(variables)]
            elif line == "Binary:":
                break
        data = array.array("d")
        data.fromfile(handle, variables * count)
    return {(n[2:-1] if n.startswith("v(") else n): data[i::variables]
            for i, n in enumerate(names)}


def cycle_name(k):
    """Conversion, code and clock cycle that edge `k` starts."""
    if k < 0:
        return "before first edge"
    c, cycle = divmod(k, mt.CYCLES)
    what = ("sample" if cycle < mt.SAMPLE_CYCLES else
            f"trial {cycle - mt.SAMPLE_CYCLES + 1}" if cycle < mt.SAMPLE_CYCLES + L.N else
            "done" if cycle == mt.CYCLES - 2 else "idle")
    return f"conv {c} code {mt.conversions()[c]} {what}"


def when(t, bench):
    """Conversion, code, clock cycle and offset of a time on a bench's schedule."""
    edges = mt.netlist(bench)[1]
    k = sum(e <= t for e in edges) - 1
    return cycle_name(k) if k < 0 else f"{cycle_name(k)} +{(t - edges[k]) * 1e9:.3f} ns"


def interpolate(time, values, t):
    if not time[0] <= t <= time[-1]:
        raise ValueError(f"{t:.9g} s is outside the waveform ({time[0]:.9g} to {time[-1]:.9g} s)")
    low, high = 0, len(time) - 1
    while high - low > 1:
        mid = (low + high) // 2
        low, high = (mid, high) if time[mid] <= t else (low, mid)
    f = (t - time[low]) / ((time[high] - time[low]) or 1)
    return values[low] + f * (values[high] - values[low])


def overdrive(w, s, name, path, i):
    """(overdrive V, gate node, gate V, other node, other V) of a path's strongest device."""
    plate = w[f"bp_{s}_{name}"][i]
    best = None
    for kind, gate, other in path_pins(s, name)[path]:
        g, o = w[gate][i], w[other][i]
        value = g - min(o, plate) if kind == "n" else max(o, plate) - g
        if best is None or value > best[0]:
            best = (value, gate, g, other, o)
    return best


def events(w):
    """[(start, duration, s, name, pair, first index, last index)] of double conduction."""
    time, out = w["time"], []
    for s, name in plates():
        for a, b in itertools.combinations(path_pins(s, name), 2):
            x, y = w[f"on_{a}_{s}_{name}"], w[f"on_{b}_{s}_{name}"]
            start = None
            for i in range(len(time) + 1):
                both = i < len(time) and x[i] + y[i] > 1.5
                if both and start is None:
                    start = i
                elif not both and start is not None:
                    out.append((time[start], time[i - 1] - time[start], s, name, f"{a}+{b}",
                                start, i - 1))
                    start = None
    return sorted(out)


def errors(w, slow, bench):
    """{(conversion, trial, strobe): LSB} against a slow corner's measurements."""
    edges = mt.netlist(bench)[1]
    gain = abs(slow["c1_t0_s"] / mt.vdiff(mt.conversions()[1]))
    out = {}
    for c in range(1, len(mt.conversions())):
        for j in range(L.N):
            edge = edges[c * mt.CYCLES + mt.SAMPLE_CYCLES + j]
            for k, dt in mt.STROBE.items():
                got = interpolate(w["time"], w["d"], edge + dt)
                out[c, j, k] = (got - slow[f"c{c}_t{j}_s"]) / gain / (mt.VREF / 512)
    return out


def expected_edges():
    """Transitions of the settled element drives, keyed by clock-edge index."""
    logic = L.build()
    words, sample, held = [0], [0], 0
    for code in mt.conversions():
        trials, result = mt.trial_words(code)
        words += [held] * mt.SAMPLE_CYCLES + trials + [result, result]
        sample += [1] * mt.SAMPLE_CYCLES + [0] * (mt.CYCLES - mt.SAMPLE_CYCLES)
        held = result
    trial_q, armed_q = False, False
    nets = [f"en_{x}_{n}" for n, _ in L.ELEMENTS for x in ("hi", "lo", "cm", "in")
            if x in ("cm", "in") or n != L.DUMMY[0]]
    values = L.evaluate(logic, sample[0], words[0], trial_q, armed_q)
    level, count = {n: values[n] for n in nets}, {n: {} for n in nets}
    for k in range(len(words) - 1):
        trial_q, armed_q = L.next_flags(logic, sample[k], words[k], trial_q, armed_q)
        values = L.evaluate(logic, sample[k + 1], words[k + 1], trial_q, armed_q)
        for n in nets:
            if values[n] != level[n]:
                count[n][k] = "rise" if values[n] else "fall"
            level[n] = values[n]
    return count


def expected_pulses():
    return {net: {k: 1 for k, edge in rows.items() if edge == "rise"}
            for net, rows in expected_edges().items()}


def rising(wave, vdd, start):
    """Times of the rising crossings of VDD/2 after `start`."""
    high, out = None, []
    for t, v in zip(*wave):
        now = v > vdd / 2
        if t >= start and now and high is False:
            out.append(t)
        high = now
    return out


def extra_pulses(w, vdd, bench):
    """{drive net: [(clock cycle, simulated minus expected rising edges)]}.
    Counted per clock cycle, so a missing edge cannot cancel an extra one."""
    edges = mt.netlist(bench)[1]
    # from just before the first clock edge, past the start-up transient
    start = edges[0] - 1e-9
    out = {}
    for net, want in expected_pulses().items():
        got = dict.fromkeys(range(-1, len(edges)), 0)
        for t in rising((w["time"], w[net]), vdd, start):
            got[sum(e <= t for e in edges) - 1] += 1
        wrong = [(cycle_name(k), n - want.get(k, 0)) for k, n in got.items() if n != want.get(k, 0)]
        if wrong:
            out[net] = wrong
    return out


def span(duration, first, last):
    """A flagged interval's length, as far as the samples resolve it."""
    return "one sample, duration unresolved" if first == last else f"at least {duration * 1e12:.1f} ps"


def peak_overlap(w, side, plate, pair, first, last):
    """Sample with the highest weaker-path overdrive and both readings there."""
    a, b = pair.split("+")
    index = max(range(first, last + 1), key=lambda i: min(
        overdrive(w, side, plate, a, i)[0], overdrive(w, side, plate, b, i)[0]))
    return index, [(path, overdrive(w, side, plate, path, index)) for path in (a, b)]


def slow_reference(path, corner_id, circuit=None):
    """The settled measurements at one corner, under the grid grader's checks."""
    with gzip.open(path, "rt") as handle:
        reports = json.load(handle)
    if isinstance(reports, dict):
        reports = [reports]
    circuits = {grade.circuit_of(r, "slow") for r in reports}
    if len(circuits) != 1 or (circuit is not None and circuit not in circuits):
        raise ValueError("slow reference and waveform must use the same circuit")
    rows = [c for r in reports for c in r["corners"] if c.get("corner_id") == corner_id]
    if len(rows) != 1:
        raise ValueError(f"slow reference holds {len(rows)} rows for {corner_id}, needs one")
    expected = grade.expected_points(mt.request("slow")["corners"])
    if expected.get(corner_id) != grade.pvt(rows[0]):
        raise ValueError(f"invalid slow reference at {corner_id}: unexpected corner {grade.pvt(rows[0])}")
    names = {m["name"] for m in mt.measurements("slow")}
    values, fault = grade.corner_values(rows[0], names)
    fault = fault or grade.baseline_fault(values)
    if fault:
        raise ValueError(f"invalid slow reference at {corner_id}: {fault}")
    return values


def report(work, slow_path=None):
    point, w = load_run(work)
    bench = point["bench"]
    # flags and pulse counts are claims about the whole run
    if not observed(w["time"], 0.0, point["end"]):
        raise ValueError(f"waveform starts at {w['time'][0]:.9g} s, needs the whole run")
    lines = [(f"bench {point['bench']}, {point['corner']}, source overrides {point.get('source') or 'none'}, "
              f"{len(w['time'])} time points")]
    if slow_path:
        slow = slow_reference(slow_path, point["corner"], point["circuit_sha256"])
        errs = errors(w, slow, bench)
        for k in mt.STROBE:
            c, j, _ = max((x for x in errs if x[2] == k), key=lambda x: abs(errs[x]))
            lines.append(f"worst error at strobe {k}: {errs[c, j, k]:+.3f} LSB, "
                         f"code {mt.conversions()[c]} trial {j + 1}")
        lines.append("code 341 trial 5 at strobe a / b: "
                     f"{errs[3, 4, 'a']:+.3f} / {errs[3, 4, 'b']:+.3f} LSB")
    extra = extra_pulses(w, float(point["corner"].split("/")[1].rstrip("V")), bench)
    lines.append(f"element drives with an unexpected pulse count: {len(extra)}"
                 + "".join(f"\n    {net}: " + ", ".join(f"{n:+d} in {c}" for c, n in rows)
                           for net, rows in sorted(extra.items())))
    found = events(w)
    total = [sum(w[f"cnt_{s}_{n}"][i] > 1.5 for s, n in plates()) for i in range(len(w["time"]))]
    lines.append(f"largest number of plates flagged at once: {max(total)}")
    lines.append(f"{len(found)} intervals of double conduction")
    groups = {}
    for start, duration, s, name, pair, i, j in found:
        clock = when(start, bench).rsplit(" +", 1)[0]
        groups.setdefault((clock, pair), []).append((start, duration, s, name, i, j))
    for (clock, pair), rows in sorted(groups.items(), key=lambda kv: kv[1][0][0]):
        start, duration, s, name, i, j = max(rows, key=lambda r: r[1])
        _, _, offset = when(start, bench).partition(" +")
        timing = offset or f"{start * 1e9:.3f} ns"
        lines.append(f"{clock}, {pair}: {len(rows)} intervals on "
                     f"{len({(r[2], r[3]) for r in rows})} plates; longest {s}_{name} "
                     f"{span(duration, i, j)} from {timing}")
        k, readings = peak_overlap(w, s, name, pair, i, j)
        parts = [f"{path} {gate}={g:.3f} {other}={o:.3f} overdrive {value:.3f}"
                 for path, (value, gate, g, other, o) in readings]
        lines.append(f"    at peak: plate={w[f'bp_{s}_{name}'][k]:.3f} V; " + "; ".join(parts))
    return "\n".join(lines)


def main(argv):
    command, work = argv[0], pathlib.Path(argv[1]).resolve()
    if command == "deck":
        deck(work, *argv[2:])
    elif command == "run":
        run(work)
    else:
        print(report(work, argv[2] if len(argv) > 2 else None))


if __name__ == "__main__":
    main(sys.argv[1:])
