#!/usr/bin/env python3
"""One-corner waveform probe of a full bench: locate flags, not a grid record.

    python3 locate.py deck <work> <bench> <mos> <temp> <vdd> [rref= rcm= cref= ccm=]
    python3 locate.py run <work>                    # one ngspice run, needs $PDK_ROOT
    python3 locate.py report <work> [<slow-report.json.gz>]    # flags and errors

`deck` freezes the circuit as it is now, so two circuits can be compared.
`report` lists every interval in which two paths of one bottom plate count as
conducting (the benches' 0.25 V criterion) with the path pair, the duration and
each path's terminal voltages where its overdrive is smallest-over-largest, and,
given a `slow` report, the settling error of every trial at this point.
"""

import array
import gzip
import itertools
import json
import os
import pathlib
import subprocess
import sys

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


def deck(work, bench, mos, temp, vdd, *source):
    pdk = "$PDK_ROOT/ihp-sg13cmos5l/libs.tech/ngspice"
    pdk = os.path.expandvars(pdk)
    text, _, end = mt.netlist(bench)
    given = dict(item.split("=") for item in source)
    text = with_source(text, **{k: float(v) for k, v in given.items()})
    title, rest = text.split("\n", 1)
    rest = rest.replace("Vdd vdd 0 dc 1.2", f"Vdd vdd 0 dc {vdd}")
    head = [f".lib {pdk}/models/cornerMOSlv.lib {mt.SS.MOS[mos]}",
            f".lib {pdk}/models/cornerCAP.lib cap_typ", f".temp {temp}", ".control"]
    head += [f"pre_osdi {pdk}/osdi/{m}.osdi" for m in mt.SS.OSDI] + [".endc"]
    control = [".control", "set num_threads=1", "save " + " ".join(f"v({n})" for n in vectors()),
               f"tran 200p {end:.9g} 0 200p", "write waves.raw", ".endc", ".end"]
    work.mkdir(parents=True, exist_ok=True)
    (work / "core.spice").write_text(mt.core())
    (work / "deck.spice").write_text("\n".join([title, *head, rest, *control]) + "\n")
    (work / "point.json").write_text(json.dumps(
        {"bench": bench, "corner": f"{mos}/{float(vdd):.3f}V/{int(temp)}C",
         "source": given}) + "\n")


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


def when(t):
    """Conversion, code and clock cycle of a time."""
    edges = mt.netlist("ref0")[1]
    k = sum(e <= t for e in edges) - 1
    if k < 0:
        return "before first edge"
    c, cycle = divmod(k, mt.CYCLES)
    what = ("sample" if cycle < mt.SAMPLE_CYCLES else
            f"trial {cycle - mt.SAMPLE_CYCLES + 1}" if cycle < mt.SAMPLE_CYCLES + L.N else
            "done" if cycle == mt.CYCLES - 2 else "idle")
    return f"conv {c} code {mt.conversions()[c]} {what} +{(t - edges[k]) * 1e9:.3f} ns"


def interpolate(time, values, t):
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


def errors(w, slow):
    """{(conversion, trial, strobe): LSB} against a slow corner's measurements."""
    edges = mt.netlist("ref0")[1]
    gain = abs(slow["c1_t0_s"] / mt.vdiff(mt.conversions()[1]))
    out = {}
    for c in range(1, len(mt.conversions())):
        for j in range(L.N):
            edge = edges[c * mt.CYCLES + mt.SAMPLE_CYCLES + j]
            for k, dt in mt.STROBE.items():
                got = interpolate(w["time"], w["d"], edge + dt)
                out[c, j, k] = (got - slow[f"c{c}_t{j}_s"]) / gain / (mt.VREF / 512)
    return out


def expected_pulses():
    """{drive net: rising edges} the settled logic makes over the whole stimulus."""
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
    level, count = {n: values[n] for n in nets}, dict.fromkeys(nets, 0)
    for k in range(len(words) - 1):
        trial_q, armed_q = L.next_flags(logic, sample[k], words[k], trial_q, armed_q)
        values = L.evaluate(logic, sample[k + 1], words[k + 1], trial_q, armed_q)
        for n in nets:
            count[n] += values[n] and not level[n]
            level[n] = values[n]
    return count


def pulses(wave, vdd, start):
    """Rising crossings of VDD/2 after `start`."""
    high, count = None, 0
    for t, v in zip(*wave):
        now = v > vdd / 2
        if t >= start and now and high is False:
            count += 1
        high = now
    return count


def extra_pulses(w, vdd):
    """{drive net: simulated minus expected rising edges}, nonzero only."""
    # from just before the first clock edge, past the start-up transient
    start = mt.netlist("ref0")[1][0] - 1e-9
    out = {}
    for net, want in expected_pulses().items():
        got = pulses((w["time"], w[net]), vdd, start)
        if got != want:
            out[net] = got - want
    return out


def report(work, slow_path=None):
    point = json.loads((work / "point.json").read_text())
    w = read(work / "waves.raw")
    lines = [f"bench {point['bench']}, {point['corner']}, source overrides {point.get('source') or 'none'}, "
             f"{len(w['time'])} time points"]
    if slow_path:
        with gzip.open(slow_path, "rt") as handle:
            corners = {c["corner_id"]: c for c in json.load(handle)["corners"]}
        slow = {m["name"]: m["value"] for m in corners[point["corner"]]["measurements"]}
        errs = errors(w, slow)
        for k in mt.STROBE:
            c, j, _ = max((x for x in errs if x[2] == k), key=lambda x: abs(errs[x]))
            lines.append(f"worst error at strobe {k}: {errs[c, j, k]:+.3f} LSB, "
                         f"code {mt.conversions()[c]} trial {j + 1}")
        lines.append("code 341 trial 5 at strobe a / b: "
                     f"{errs[3, 4, 'a']:+.3f} / {errs[3, 4, 'b']:+.3f} LSB")
    extra = extra_pulses(w, float(point["corner"].split("/")[1].rstrip("V")))
    lines.append(f"element drives with an unexpected pulse count: {len(extra)}"
                 + "".join(f"\n    {net}: {n:+d}" for net, n in sorted(extra.items())))
    found = events(w)
    total = [sum(w[f"cnt_{s}_{n}"][i] > 1.5 for s, n in plates()) for i in range(len(w["time"]))]
    lines.append(f"largest number of plates flagged at once: {max(total)}")
    lines.append(f"{len(found)} intervals of double conduction")
    groups = {}
    for start, duration, s, name, pair, i, j in found:
        clock = when(start).rsplit(" +", 1)[0]
        groups.setdefault((clock, pair), []).append((start, duration, s, name, i, j))
    for (clock, pair), rows in sorted(groups.items(), key=lambda kv: kv[1][0][0]):
        longest = max(rows, key=lambda r: r[1])
        start, duration, s, name, i, j = longest
        lines.append(f"{clock}, {pair}: {len(rows)} intervals on "
                     f"{len({(r[2], r[3]) for r in rows})} plates; longest {s}_{name} "
                     f"{duration * 1e12:.0f} ps from {when(start).rsplit(' +', 1)[1]} ns")
        # terminals where the weaker of the two paths is strongest
        a, b = pair.split("+")
        k = max(range(i, j + 1), key=lambda n: min(overdrive(w, s, name, a, n)[0],
                                                   overdrive(w, s, name, b, n)[0]))
        parts = []
        for path in (a, b):
            value, gate, g, other, o = overdrive(w, s, name, path, k)
            parts.append(f"{path} {gate}={g:.3f} {other}={o:.3f} overdrive {value:.3f}")
        lines.append(f"    at peak: plate={w[f'bp_{s}_{name}'][k]:.3f} V; " + "; ".join(parts))
    return "\n".join(lines)


def main(argv):
    command, work = argv[0], pathlib.Path(argv[1]).resolve()
    if command == "deck":
        deck(work, *argv[2:])
    elif command == "run":
        with open(work / "log", "w") as log:
            subprocess.run(["ngspice", "-b", "deck.spice"], cwd=work, stdout=log,
                           stderr=subprocess.STDOUT, check=True)
    else:
        print(report(work, argv[2] if len(argv) > 2 else None))


if __name__ == "__main__":
    main(sys.argv[1:])
