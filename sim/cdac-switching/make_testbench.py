#!/usr/bin/env python3
"""Generate the reference-switch netlists and `klt sim` requests (issue #16).

    python3 sim/cdac-switching/make_testbench.py

Writes testbench/core.spice (both sides of the array with every switch, both
boosters, the clock sequence and the decode), one top netlist per bench and its
`klt sim` request. The grid is five MOS corners x -40/27/125 C x
1.08/1.20/1.32 V. Circuit and reasons: DR-0005 and README.md.
"""

import importlib.util
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "testbench"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


L = _load("cdac_switching_logic", HERE / "logic.py")
# The boosters, unit capacitor and operating point are DR-0004's.
SS = _load("sampling_switch_for_cdac", HERE.parent / "sampling-switch" / "make_testbench.py")

# The corner library declares the RF NQS model even for the non-RF devices.
OSDI = (*SS.OSDI, "psp103_nqs")

# ---- switches: total width per side in um, split in proportion to units ------
W_IN = SS.W_MAIN            # bootstrapped input NMOS (DR-0004, split per element)
W_CM = 200                  # NMOS to VCM, gate bootstrapped (one booster per element)
W_REFP = 300                # PMOS to VREFP
W_REFN = 120                # NMOS to VREFN
REF_WIDTHS = (W_CM, W_REFP, W_REFN)
CM_CBOOT_UNITS = 256        # VCM boost capacitor per side, split by element units
CM_BOOT_REF = 25            # um of VCM switch that gets DR-0004's full booster widths
CM_PROBED = ("t01", "t15", "b1")   # elements whose VCM booster devices are measured
W_PARK_N, W_PARK_P = 4, 8   # input transmission gate for DONE, IDLE and reset
W_TOPPARK = 2               # top plate to VCM for DONE, IDLE and reset
W_MIN = 0.15                # um, drawn-width floor
# delay cells: (inverter stages, channel length um)
DELAY = {"dly": (2, 0.25),        # clamp-to-input lag
         "dly_short": (2, 0.13)}   # input switch off to trial gate
# ---- operating conditions ---------------------------------------------------
VREF, VCM = SS.VREF, SS.VCM
RELTOL = "5e-4"
RS = 200                    # ohm per input side: DR-0004's drive limit
TCQ = 0.25e-9               # ASSUMED controller clock-to-output delay
EDGE = 100e-12
# ---- schedule (DR-0002: 16 clocks) -------------------------------------------
TCLK = 6.25e-9
CYCLES, SAMPLE_CYCLES = 16, 4
T0 = 8e-9                   # first clock edge of conversion 0
STROBE = {"a": 3.125e-9, "b": 3.5e-9}   # DR-0002 falling edge; error-budget 0.5 + 3 ns
PROBE_REFERENCE_OFFSET = 0.15e-9        # after the next clock edge, before the DAC update
SLOW = 2                    # clock stretch of the settled reference run
# Conversion 0 is start-up (not measured); then these codes, input at bin centre.
CODES = [1023, 512, 341]
VON = 0.25                  # V of gate overdrive above which a switch counts as conducting
SIDES = ("p", "n")
SENTINEL = 0.5e-9           # after the last IDLE cycle: a known edge on the trial monitors
TAIL = 2e-9                 # transient past the last IDLE cycle, holding that edge

# name: (VREFP and VREFN source ohm each, VCM source ohm, clock stretch)
BENCHES = {
    "slow": (0.001, 0.001, SLOW),
    "ref0": (0.001, 0.001, 1),
    "ref400": (400, 0.001, 1),
    "ref1000": (1000, 0.001, 1),       # control: has to fail
    "vcm50": (0.001, 50, 1),
    "drive": (10, 5, 1),               # original joint source condition
    "drive5": (5, 2.5, 1),             # stronger joint source condition
}


def vdiff(code):
    return (code - 512 + 0.5) / 512 * VREF


def conversions():
    return [512] + CODES


def trial_words(code):
    decided, words = 0, []
    for bit in range(9, -1, -1):
        trial = decided | 1 << bit
        words.append(trial)
        if code >> bit & 1:
            decided = trial
    return words, decided


def width(total, units):
    return max(W_MIN, round(total * units / L.UNITS, 3))


def mos(name, d, g, s, b, kind, w):
    fingers = max(1, round(w / 5))
    return f"XM{name} {d} {g} {s} {b} sg13_lv_{kind}mos w={w:g}u l=0.13u ng={fingers}"


# ---- logic gates as transistors ---------------------------------------------
def _cell(name, pins, devices):
    """devices: (tag, d, g, s, kind, w[, l])."""
    lines = [f".subckt {name} {' '.join(pins)} vdd"]
    for tag, d, g, s, kind, w, *length in devices:
        b = "0" if kind == "n" else "vdd"
        line = mos(tag, d, g, s, b, kind, w)
        if length:
            line = line.replace("l=0.13u", f"l={length[0]}u")
        lines.append(line)
    return lines + [f".ends {name}"]


def _inv(tag, i, o, wn, wp, *length):
    return [(f"n{tag}", o, i, "0", "n", wn, *length), (f"p{tag}", o, i, "vdd", "p", wp, *length)]


def cell(kind, size, short_delay):
    name = f"{kind}_x{size}"
    wn, wp = 1.0 * size, 2.0 * size
    if kind == "inv":
        return name, _cell(name, ["a", "y"], _inv("", "a", "y", wn, wp))
    if kind in ("dly", "dly_short"):
        stages, length = short_delay if kind == "dly_short" else DELAY[kind]
        nodes = ["a"] + [f"d{i}" for i in range(1, stages)] + ["y"]
        devices = [d for i in range(stages) for d in _inv(i, nodes[i], nodes[i + 1], 1.0, 2.0, length)]
        return name, _cell(name, ["a", "y"], devices)
    fan = int(kind[-1])
    pins = ["a", "b", "c"][:fan]
    devices = []
    if kind.startswith("nand"):
        nodes = ["y"] + [f"s{i}" for i in range(1, fan)] + ["0"]
        for i, p in enumerate(pins):
            devices += [(f"n{p}", nodes[i], p, nodes[i + 1], "n", wn * fan),
                        (f"p{p}", "y", p, "vdd", "p", wp)]
    else:
        nodes = ["vdd"] + [f"s{i}" for i in range(1, fan)] + ["y"]
        for i, p in enumerate(pins):
            devices += [(f"n{p}", "y", p, "0", "n", wn),
                        (f"p{p}", nodes[i + 1], p, nodes[i], "p", wp * fan)]
    return name, _cell(name, pins + ["y"], devices)


def dff_cell():
    """Positive-edge master/slave with asynchronous active-low reset."""
    def tg(tag, a, b, on, off):
        return [(f"n{tag}", a, on, b, "n", 1.0), (f"p{tag}", a, off, b, "p", 2.0)]

    devices = (_inv("ck", "clk", "ckb", 1.0, 2.0) + _inv("ck2", "ckb", "cki", 1.0, 2.0)
               + _inv("r", "rstn", "rst", 1.0, 2.0)
               + tg("1", "d", "m1", "ckb", "cki")
               # m2 = not(m1 and rstn)
               + [("na", "m2", "m1", "s1", "n", 2.0), ("nb", "s1", "rstn", "0", "n", 2.0),
                  ("pa", "m2", "m1", "vdd", "p", 2.0), ("pb", "m2", "rstn", "vdd", "p", 2.0)]
               + _inv("m3", "m2", "m3", 0.5, 1.0) + tg("2", "m3", "m1", "cki", "ckb")
               + tg("3", "m2", "s2", "cki", "ckb")
               # q = nor(s2, rst)
               + [("qa", "q", "s2", "0", "n", 1.0), ("qb", "q", "rst", "0", "n", 1.0),
                  ("qc", "q2", "rst", "vdd", "p", 4.0), ("qd", "q", "s2", "q2", "p", 4.0)]
               + _inv("fb", "q", "fb", 0.5, 1.0) + tg("4", "fb", "s2", "ckb", "cki"))
    return "dffr_x1", _cell("dffr_x1", ["d", "clk", "rstn", "q"], devices)


def logic_netlist(short_delay):
    logic = L.build()
    cells, lines = {}, []
    for out, kind, inputs, size in logic.gates:
        name, text = dff_cell() if kind == "dffr" else cell(kind, size, short_delay)
        cells[name] = text
        nets = ["vddr" if n == "1" else n for n in inputs]
        lines.append(f"X{out} {' '.join(nets)} {out} vddr {name}")
    return [line for name in sorted(cells) for line in cells[name]] + lines


# ---- array, switches, boosters ----------------------------------------------
def booster_pins(name, tag, i, o, c, cb):
    pins = [x.format(t=tag, i=i, o=o, c=c, cb=cb) for x in SS.BOOT[name][:4]]
    if tag in SIDES and name in ("n4", "n8"):
        pins[3] = f"n_{tag}"  # shared isolated p-well of this input booster and its switches
    return pins


def booster(tag, i, o, c, cb, with_main, scale=1, cap_units=SS.CBOOT_UNITS):
    """DR-0004's booster; `scale` multiplies its device widths (floor W_MIN)."""
    lines = []
    for name, spec in SS.BOOT.items():
        kind, w = spec[4:]
        if name == "ms" and not with_main:
            continue
        d, g, s, b = booster_pins(name, tag, i, o, c, cb)
        w = SS.W_TOP if name == "ms" else max(W_MIN, round(w * scale, 3))
        lines.append(mos(f"{name}_{tag}", d, g, s, b, kind, w))
    lines.append(f"Xcb_{tag} p_{tag} n_{tag} cap_cmomi {SS.UNIT} m={cap_units}")
    # Ground-referenced capacitors on the precharged node attenuate its boost.
    # Only the clamp and the two smallest VCM switches needed this load.
    if tag.endswith(("c", "_b1v", "_dumv")):
        fixed = 20 if tag.endswith("c") else 1
        lines.append(f"Xballast_{tag} p_{tag} 0 cap_cmomi {SS.UNIT} m={fixed}")
    return lines


def in_switch(s, name):
    """(d, g, s, b) of one element's share of the bootstrapped input switch."""
    return f"in_{s}", f"g_{s}", f"bp_{s}_{name}", f"n_{s}"


def clamp_switch(s):
    """(d, g, s, b) of the top-plate clamp, DR-0004's booster main switch."""
    pins = SS.BOOT["ms"][:4]
    return tuple(x.format(t=f"{s}c", i="vcmn", o=f"top_{s}", c="cktop", cb="cktopb") for x in pins)


def cm_switch(s, name, boost=True):
    """(d, g, s, b) of one element's VCM switch."""
    gate = f"g_{s}_{name}v" if boost else f"en_cm_{name}"
    return "vcmn", gate, f"bp_{s}_{name}", "0"


def cm_boot_nodes(s, name, spec):
    """(d, g, s, b) of one BOOT device in the VCM booster of one element."""
    return tuple(x.format(t=f"{s}_{name}v", i="vcmn", o=f"bp_{s}_{name}", c=f"en_cm_{name}",
                          cb=f"enb_cm_{name}") for x in spec[:4])


def release(name, pins):
    """B source: gate overdrive to whichever channel terminal is lower (NMOS)."""
    d, g, src, _ = pins
    return f"Bov_{name} ov_{name} 0 V=v({g})-min(v({d}),v({src}))"


def trial_monitor(end):
    """The trial gate against 50 % and 20 % of VDD, plus the sentinel edge."""
    at_s = end + SENTINEL
    return [f"Vsent sent 0 pwl(0 0 {at_s:.9g} 0 {at_s + EDGE:.9g} 1)",
            "Btrh trh 0 V=v(trial)+v(vddr)*v(sent)-0.5*v(vddr)",
            "Btrl trl 0 V=v(trial)+v(vddr)*v(sent)-0.2*v(vddr)"]


def side(s, ref_widths=REF_WIDTHS, boost=True):
    """One side: input booster, clamp, and every element's bottom-plate switches."""
    w_cm, w_refp, w_refn = ref_widths
    top = f"top_{s}"
    lines = booster(s, f"in_{s}", "unused", "ck", "ckb", False)
    lines += booster(f"{s}c", "vcmn", top, "cktop", "cktopb", True)
    lines.append(mos(f"tpk_{s}", "vcmn", "park", top, "0", "n", W_TOPPARK))
    for name, units in L.ELEMENTS:
        bp, t = f"bp_{s}_{name}", f"{s}_{name}"
        lines += [f"Xc_{t} {bp} {top} cap_cmomi {SS.UNIT} m={units}",
                  mos(f"in_{t}", *in_switch(s, name), "n", width(W_IN, units)),
                  mos(f"pkn_{t}", f"in_{s}", f"en_in_{name}", bp, "0", "n", width(W_PARK_N, units)),
                  mos(f"pkp_{t}", f"in_{s}", f"enb_in_{name}", bp, "vddr", "p",
                      width(W_PARK_P, units)),
                  mos(f"cm_{t}", *cm_switch(s, name, boost), "n", width(w_cm, units))]
        if boost:
            lines += booster(f"{t}v", "vcmn", bp, f"en_cm_{name}", f"enb_cm_{name}", False,
                             width(w_cm, units) / CM_BOOT_REF,
                             max(1, round(CM_CBOOT_UNITS * units / L.UNITS)))
        if name == L.DUMMY[0]:
            continue
        # "hi" is P to VREFP and N to VREFN; "lo" is the reverse.
        to_p, to_n = ("hi", "lo") if s == "p" else ("lo", "hi")
        lines += [mos(f"rp_{t}", "vrefp", f"enb_{to_p}_{name}", bp, "vddr", "p",
                      width(w_refp, units)),
                  mos(f"rn_{t}", "vrefn", f"en_{to_n}_{name}", bp, "0", "n",
                      width(w_refn, units))]
    return lines


def on_nodes(s, name, boost=True):
    """B sources: which paths of one bottom plate conduct (0/1 each)."""
    bp, src, g = f"v(bp_{s}_{name})", f"v(in_{s})", f"v(g_{s})"

    def nmos(gate, other):
        return f"u({gate}-{other}-{VON})+u({gate}-{bp}-{VON})"

    def pmos(gate, other):
        return f"u({other}-{gate}-{VON})+u({bp}-{gate}-{VON})"

    paths = {"in": "+".join([nmos(g, src), nmos(f"v(en_in_{name})", src),
                             pmos(f"v(enb_in_{name})", src)]),
             "cm": nmos(f"v({cm_switch(s, name, boost)[1]})", "v(vcmn)")}
    if name != L.DUMMY[0]:
        to_p, to_n = ("hi", "lo") if s == "p" else ("lo", "hi")
        paths["rp"] = pmos(f"v(enb_{to_p}_{name})", "v(vrefp)")
        paths["rn"] = nmos(f"v(en_{to_n}_{name})", "v(vrefn)")
    lines = [f"Bon_{k}_{s}_{name} on_{k}_{s}_{name} 0 V=min(1,{v})" for k, v in paths.items()]
    total = "+".join(f"v(on_{k}_{s}_{name})" for k in paths)
    lines.append(f"Bcnt_{s}_{name} cnt_{s}_{name} 0 V={total}")
    return lines


def core(*, ref_widths=REF_WIDTHS, short_delay=DELAY["dly_short"], monitors=True, boost=True):
    lines = ["* core: generated by sim/cdac-switching/make_testbench.py; do not edit"]
    lines += logic_netlist(short_delay)
    for s in SIDES:
        lines += side(s, ref_widths, boost)
    if not monitors:
        return "\n".join(lines) + "\n"
    for s in SIDES:
        for name, _ in L.ELEMENTS:
            lines += on_nodes(s, name, boost)
    names = [(s, n) for s in SIDES for n, _ in L.ELEMENTS]
    lines.append("Bovl ovl 0 V=" + "+".join(f"u(v(cnt_{s}_{n})-1.5)" for s, n in names))
    # outside the trials: every plate has its input path and nothing else
    lines.append("Bpark notpark 0 V=" + "+".join(
        f"abs(v(cnt_{s}_{n})-v(on_in_{s}_{n}))+1-v(on_in_{s}_{n})" for s, n in names))
    return "\n".join(lines) + "\n"


# ---- stimulus ----------------------------------------------------------------
def pwl(points):
    return " ".join(f"{t:.9g} {v:.9g}" for t, v in points)


def digital(name, levels, times, edge=EDGE):
    """Supply-referred signal: levels[0] from t=0, levels[k] from times[k-1]."""
    pts, now = [(0.0, levels[0])], levels[0]
    for level, t in zip(levels[1:], times):
        if level != now:
            pts += [(t, now), (t + edge, level)]
            now = level
    if len(pts) == 1:
        pts.append((1e-9, now))
    return [f"V{name} {name}_i 0 pwl({pwl(pts)})", f"B{name} {name} 0 V=v(vddr)*v({name}_i)"]


def stimulus(stretch, *, probe=False):
    tclk = TCLK * stretch
    words = [0]                              # dac before the first edge
    sample = [0]
    held = 0
    for code in ((512,) if probe else conversions()):
        trials, result = trial_words(code)
        words += [held] * SAMPLE_CYCLES + trials + [result, result]
        sample += [1] * SAMPLE_CYCLES + [0] * (CYCLES - SAMPLE_CYCLES)
        held = result
    edges = [T0 + k * tclk for k in range(len(words) - 1)]
    after = [t + TCQ for t in edges]
    lines = digital("sample_en", sample, after)
    for i in range(L.N):
        lines += digital(f"dac{i}", [w >> i & 1 for w in words], after)
    clk_levels, clk_times = [0], []
    for t in edges:
        clk_levels += [1, 0]
        clk_times += [t, t + tclk / 2]
    lines += digital("clk", clk_levels, clk_times)
    lines += digital("rst_n", [0, 1], [5e-9])
    # The normal bench applies each new input in the preceding IDLE cycle.
    # The debug probe holds the historical near-full-scale input from t=0.
    probe_input = {"p": 0.99902, "n": 0.00098}
    for s, sign in (("p", 1), ("n", -1)):
        if probe:
            lines += [f"Vsrc_{s} src_{s} 0 {probe_input[s]}",
                      f"Rs_{s} src_{s} in_{s} {RS}"]
            continue
        diffs = [0.0] + [vdiff(c) for c in CODES]
        pts = [(0.0, VCM)]
        for c in range(1, len(diffs)):
            t = edges[c * CYCLES - 1] + TCQ
            pts += [(t, VCM + sign * diffs[c - 1] / 2), (t + 1e-9, VCM + sign * diffs[c] / 2)]
        lines += [f"Vsrc_{s} src_{s} 0 pwl({pwl(pts)})", f"Rs_{s} src_{s} in_{s} {RS}"]
    return lines, edges


def netlist(name, *, probe=False, reltol=RELTOL, rshunt=True):
    rref, rcm, stretch = BENCHES[name]
    # rshunt helps startup converge. 1 pA per volt, against pF nodes over < 1 us.
    shunt = " rshunt=1e12" if rshunt else ""
    lines = [f"* {name}: generated by sim/cdac-switching/make_testbench.py; do not edit",
             f".options klu{shunt} reltol={reltol} abstol=1e-12 vntol=1e-6 chgtol=1e-14",
             ".include core.spice",
             "Vdd vdd 0 dc 1.2", "Bvddr vddr 0 V=v(vdd)",
             f"Vrefp_s vrefp_src 0 {VREF}", f"Rrefp vrefp_src vrefp {rref}",
             "Vrefn_s vrefn_src 0 0", f"Rrefn vrefn_src vrefn {rref}",
             f"Vcm_s vcm_src 0 {VCM}", f"Rcm vcm_src vcmn {rcm}"]
    stim, edges = stimulus(stretch, probe=probe)
    end = edges[-1] + TCLK * stretch
    lines += stim
    if not probe:
        lines += trial_monitor(end)
        for s in SIDES:
            lines.append(release(f"c{s}", clamp_switch(s)))
            lines += [release(f"i{s}_{el}", in_switch(s, el)) for el, _ in L.ELEMENTS]
    lines.append("Bd d 0 V=v(top_p)-v(top_n)")
    return "\n".join(lines) + "\n", edges, end + TAIL


def at(name, vec, t):
    return {"name": name, "spice": f".meas tran {name} FIND v({vec}) AT={t:.9g}"}


def when(name, vec, level, kind, index):
    return {"name": name, "spice": f".meas tran {name} WHEN v({vec})={level} {kind}={index}"}


def terminal_max(pins, quantity):
    """Largest magnitude of one terminal pair of a device with pins (d, g, s, b)."""
    va, vb = ("0" if pins[k] == "0" else f"v({pins[k]})" for k in SS.TERMINALS[quantity])
    return f"vecmax(abs({va}-{vb}))"


def measurements(name):
    _, edges, end = netlist(name)
    stretch = BENCHES[name][2]
    meas = []
    for c, code in enumerate(conversions()):
        if c == 0:
            continue
        first = c * CYCLES
        for j in range(L.N):
            edge = edges[first + SAMPLE_CYCLES + j]
            if stretch > 1:
                meas.append(at(f"c{c}_t{j}_s", "d", edge + TCLK * stretch - 0.2e-9))
            else:
                meas += [at(f"c{c}_t{j}_{k}", "d", edge + dt) for k, dt in STROBE.items()]
    if stretch > 1:
        return meas
    # -- sampling state outside the trials ------------------------------------
    meas.append(at("park_reset", "notpark", 4e-9))
    for c in range(1, len(conversions())):
        first = c * CYCLES
        for tag, cyc, frac in (("sample", 1, 0.5), ("done", CYCLES - 2, 0.9), ("idle", CYCLES - 1, 0.9)):
            meas.append(at(f"park_{tag}{c}", "notpark", edges[first + cyc] + frac * TCLK))
    meas.append({"name": "overlap_max", "expr": "vecmax(v(ovl))"})
    # -- trial gate: exactly one high pulse per conversion ---------------------
    # A rise and a fall per conversion, then the sentinel. An extra crossing
    # anywhere before the sentinel moves a later one out of its window.
    for tag, vec in (("hi", "trh"), ("lo", "trl")):
        meas += [when(f"trial_{tag}{k}", vec, 0, "CROSS", k)
                 for k in range(1, 2 * len(conversions()) + 2)]
    # -- clock sequence and break-before-make separations ----------------------
    for c in range(1, len(conversions())):
        td = edges[c * CYCLES + SAMPLE_CYCLES]    # sample_en falls TCQ after this
        for s in SIDES:
            for name, vec in [(f"tclamp_{s}{c}", f"ov_c{s}")] + [
                    (f"tinput_{s}_{el}_{c}", f"ov_i{s}_{el}") for el, _ in L.ELEMENTS]:
                meas.append({"name": name, "spice":
                             f".meas tran {name} WHEN v({vec})={VON} FALL=1 TD={td:.9g}"})
    edge = edges[CYCLES + SAMPLE_CYCLES]          # conversion 1, first trial edge
    for el in ("t01", "t15", "b1"):
        for s in SIDES:
            meas += [{"name": f"off_in_{s}_{el}", "spice":
                      f".meas tran off_in_{s}_{el} WHEN v(on_in_{s}_{el})=0.5 FALL=1 TD={edge:.9g}"},
                     {"name": f"on_cm_{s}_{el}", "spice":
                      f".meas tran on_cm_{s}_{el} WHEN v(on_cm_{s}_{el})=0.5 RISE=1 TD={edge:.9g}"}]
    # -- reference charge per conversion --------------------------------------
    for c in range(1, len(conversions())):
        a, b = edges[c * CYCLES + SAMPLE_CYCLES], edges[c * CYCLES + CYCLES - 1]
        for which in ("p", "n"):
            meas.append({"name": f"q_ref{which}{c}", "spice":
                         f".meas tran q_ref{which}{c} INTEG i(vref{which}_s) FROM={a:.9g} TO={b:.9g}"})
    # -- device voltages --------------------------------------------------------
    for s in SIDES:
        for el, _ in L.ELEMENTS:
            bp = f"v(bp_{s}_{el})"
            meas += [{"name": f"vmax_{s}_{el}", "expr": f"vecmax({bp})"},
                     {"name": f"vmin_{s}_{el}", "expr": f"vecmin({bp})"}]
            meas += [{"name": f"sw_{q}_{s}_{el}", "expr": terminal_max(in_switch(s, el), q)}
                     for q in SS.TERMINALS]
        for el in CM_PROBED:
            for dev, spec in SS.BOOT.items():
                # "ms" is the VCM switch itself
                nodes = cm_switch(s, el) if dev == "ms" else cm_boot_nodes(s, el, spec)
                for q in SS.TERMINALS:
                    meas.append({"name": f"{q}_{dev}v{el}_{s}", "expr": terminal_max(nodes, q)})
        for el, _ in L.ELEMENTS:
            meas.append({"name": f"vgb_cm{el}_{s}", "expr": terminal_max(cm_switch(s, el), "vgb")})
        boosters = {"": (s, f"in_{s}", "unused", "ck", "ckb"),
                    "c": (f"{s}c", "vcmn", f"top_{s}", "cktop", "cktopb")}
        for which, (t, i, o, c, cb) in boosters.items():
            for dev, spec in SS.BOOT.items():
                if dev == "ms" and not which:
                    continue
                nodes = booster_pins(dev, t, i, o, c, cb)
                for q in SS.TERMINALS:
                    meas.append({"name": f"{q}_{dev}{which}_{s}", "expr": terminal_max(nodes, q)})
    return meas


def corner_request(netlist, processes, temperatures, supplies, stop, measures):
    cap = {"lib": "libs.tech/ngspice/models/cornerCAP.lib", "section": "cap_typ"}
    return {
        "netlist": netlist,
        "engine": "ngspice",
        "models": {"pdk": "ihp-sg13cmos5l",
                   "lib": "libs.tech/ngspice/models/cornerMOSlv.lib"},
        "corners": {
            "process": [{"name": k, "sections": [v, cap]} for k, v in processes.items()],
            "temperature_c": list(temperatures),
            "supply_v": {"vdd": list(supplies)},
        },
        "analysis": {"kind": "tran", "args": f"200p {stop:.9g} 0 200p"},
        "measurements": measures,
        "options": {
            "timeout_s": 1800,
            "keep_artifacts": False,
            "osdi_preload": [f"$PDK_ROOT/ihp-sg13cmos5l/libs.tech/ngspice/osdi/{m}.osdi"
                             for m in OSDI],
            "ngspice_init": ["set num_threads=1", "set numdgt=10", "set measureprec=10"],
        },
    }


def request(name):
    _, _, end = netlist(name)
    request = corner_request(f"{name}.spice", SS.MOS, [-40, 27, 125], [1.08, 1.2, 1.32],
                             end, measurements(name))
    request["batch"] = {"capacity_wait_s": 600, "max_units_per_job": 16}
    return request


def build():
    """{file name: text} of everything checked in under testbench/."""
    files = {"core.spice": core()}
    for name in BENCHES:
        files[f"{name}.spice"] = netlist(name)[0]
        files[f"{name}.request.json"] = json.dumps(request(name), indent=1) + "\n"
    return files


def main():
    OUT.mkdir(exist_ok=True)
    for name, text in build().items():
        (OUT / name).write_text(text)


if __name__ == "__main__":
    main()
