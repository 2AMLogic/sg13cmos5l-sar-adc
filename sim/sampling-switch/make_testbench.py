#!/usr/bin/env python3
"""Generate the sampling-switch netlists and `klt sim` requests (issue #5).

    python3 sim/sampling-switch/make_testbench.py

Writes testbench/<bench>.spice and testbench/<bench>.request.json. The 45-point
grid is five MOS corners x -40/27/125 C x 1.08/1.20/1.32 V, run by `klt sim`.
Circuit, schedule and the reasons for each number: DR-0004 and README.md.
"""

import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "testbench"

# ---- design -----------------------------------------------------------------
W_MAIN = 40     # um, bootstrapped input NMOS (lumped over one side's elements)
W_TOP = 40      # um, top-plate clamp NMOS, bootstrapped by a second booster
W_TG_N, W_TG_P = 40, 80   # um, transmission gate compared against it
UNITS = 512     # units per side (DR-0003)
UNIT = "w=3.56u l=4.2u mmin=1 mmax=4 feed=double"
CBOOT_UNITS = 64          # bootstrap capacitor, ~1.08 pF
# ---- operating conditions ---------------------------------------------------
VREF = 1.0      # V, each side swings 0..VREF (spec/error-budget.md)
VCM = 0.5       # V, VREF/2: top-plate clamp and DAC mid level
RS = 50         # ohm per side, assumed source resistance
# ---- schedule (DR-0002: four 6.25 ns sample clocks) -------------------------
T = 100e-9      # conversion period, 10 MS/s
T0 = 10e-9      # sample window opens
TW = 25e-9      # top-plate clamp opens T0 + TW
TLAG = 0.3e-9   # input switch opens this much after the clamp
T_RD = 1e-9     # after T0 + TW: bottom plates to VCM (read-out)
T_MEAS = 7e-9   # after T0 + TW: sample read (about one bit cycle)
EDGE = 100e-12
# ---- tone -------------------------------------------------------------------
NREC, MBIN, NSKIP = 64, 31, 2
AMP_DIFF = VREF * 10 ** (-0.5 / 20)
FIN = MBIN / NREC / T

OSDI = ["psp103", "cap_cmomi"]
MOS = {"tt": "mos_tt", "ff": "mos_ff", "ss": "mos_ss", "fs": "mos_fs", "sf": "mos_sf"}


def pulse(name, node, rise_at, fall_at, period=T, v1=0, v2=1):
    width = fall_at - rise_at - EDGE
    return (f"{name} {node} 0 pulse({v1} {v2} {rise_at:.6g} {EDGE:.3g} {EDGE:.3g} "
            f"{width:.6g} {period:.6g})")


def supplies(ramp=0.0):
    """Vdd is what klt alters; vddr is the circuit supply (ramped for start-up)."""
    scale = f"*min(time/{ramp:.3g},1)" if ramp else ""
    return ["Vdd vdd 0 dc 1.2", f"Bvddr vddr 0 V=v(vdd){scale}"]


def clock(name, node, rise_at, fall_at, invert=False):
    """A supply-referred clock behind 200 ohm (stands for its buffer)."""
    a, b = (1, 0) if invert else (0, 1)
    return [pulse(f"V{name}", f"{node}_i", rise_at, fall_at, v1=a, v2=b),
            f"B{name} {node}_d 0 V=v(vddr)*v({node}_i)",
            f"R{name} {node}_d {node} 200"]


def clocks():
    """cktop / cktopb: clamp. ck / ckb: input switch, opens TLAG later."""
    return (clock("cktop", "cktop", T0, T0 + TW)
            + clock("cktopb", "cktopb", T0, T0 + TW, invert=True)
            + clock("ck", "ck", T0, T0 + TW + TLAG)
            + clock("ckb", "ckb", T0, T0 + TW + TLAG, invert=True))


def mos(name, d, g, s, b, kind, w):
    fingers = max(1, round(w / 5))
    return f"XM{name} {d} {g} {s} {b} sg13_lv_{kind}mos w={w}u l=0.13u ng={fingers}"


# Device -> (drain, gate, source, bulk, type, width um). `{t}` is the instance tag,
# `{i}` the input node, `{o}` the sampled (bottom-plate) node.
BOOT = {
    "ms":  ("{i}", "g_{t}", "{o}", "0", "n", W_MAIN),   # main switch
    "n1":  ("n_{t}", "{cb}", "0", "0", "n", 10),         # grounds Cboot in hold
    "p2":  ("p_{t}", "g_{t}", "vddr", "p_{t}", "p", 10),  # precharges Cboot
    "p3":  ("g_{t}", "x_{t}", "p_{t}", "p_{t}", "p", 10),  # Cboot top to gate
    "n4":  ("n_{t}", "g_{t}", "{i}", "0", "n", 10),     # Cboot bottom to input
    "px":  ("x_{t}", "{c}", "vddr", "vddr", "p", 2),     # p3 off in hold
    "n7":  ("x_{t}", "{c}", "n_{t}", "0", "n", 2),       # starts the turn-on
    "n8":  ("x_{t}", "g_{t}", "n_{t}", "0", "n", 2),    # holds p3 on
    "n6":  ("g_{t}", "vddr", "y_{t}", "0", "n", 20),    # cascode, wide so n5 cannot outrun it
    "n5":  ("y_{t}", "{cb}", "0", "0", "n", 1.5),        # turns the gate off, slowly
}


def fmt(node, **k):
    return node.format(**k)


def boot(tag, i, o, c="ck", cb="ckb", w_main=W_MAIN):
    lines = []
    for name, (d, g, s, b, kind, w) in BOOT.items():
        d, g, s, b = (fmt(x, t=tag, i=i, o=o, c=c, cb=cb) for x in (d, g, s, b))
        w = w_main if name == "ms" else w
        lines.append(mos(f"{name}_{tag}", d, g, s, b, kind, w))
    lines.append(f"Xcb_{tag} p_{tag} n_{tag} cap_cmomi {UNIT} m={CBOOT_UNITS}")
    return lines


def tgate(tag, i, o):
    return [mos(f"tn_{tag}", i, "ck", o, "0", "n", W_TG_N),
            mos(f"tp_{tag}", i, "ckb", o, "vddr", "p", W_TG_P)]


def clamp(tag, top):
    """Top-plate switch: the same booster, with VCM as its input."""
    return boot(f"{tag}c", "vcm", top, "cktop", "cktopb", W_TOP)


SWITCH = {"boot": boot, "tg": tgate}


def side(tag, kind, src, rs, units, vprev):
    """One side of the array with its two switches and the ideal trial switches."""
    i, o, top = f"in_{tag}", f"bp_{tag}", f"top_{tag}"
    return ([f"Rs_{tag} {src} {i} {rs}"] + SWITCH[kind](tag, i, o)
            + clamp(tag, top)
            + [f"X{tag}_arr {o} {top} cap_cmomi {UNIT} m={units}",
               f"Sprev_{tag} {o} {vprev} rst 0 swid",
               f"Srst_{tag} {top} vcm rst 0 swid",
               f"Srd_{tag} {o} vcm rd 0 swid"])


def common():
    return ([f"Vcm vcm 0 {VCM}", ".model swid sw(vt=0.5 vh=0.1 ron=20 roff=1e12)",
             pulse("Vrd", "rd", T0 + TW + T_RD, 55e-9),
             pulse("Vrst", "rst", 60e-9, 98e-9)])


def meas_at(name, vec, t):
    return {"name": name, "spice": f".meas tran {name} FIND v({vec}) AT={t:.9g}"}


# ---- benches ----------------------------------------------------------------
def bench_ron():
    """DC input staircase; current into a sink 10 mV below the input."""
    levels = [round(0.1 * k, 1) for k in range(11)]
    pts = []
    for k, v in enumerate(levels):
        pts += [(k * T + (0 if k == 0 else 1e-9), v), ((k + 1) * T, v)]
    pwl = " ".join(f"{t:.6g} {v}" for t, v in pts)
    lines = supplies() + clocks()[:] + [f"Vin in 0 pwl({pwl})"]
    meas = []
    for kind in SWITCH:
        lines += [f"Vsense_{kind} sense_{kind} 0 0",
                  f"Bo_{kind} o_{kind} sense_{kind} V=v(in)-0.01"]
        lines += SWITCH[kind](kind, "in", f"o_{kind}")
        for k, v in enumerate(levels):
            t = k * T + T0 + TW - 1e-9
            name = f"i_{kind}_{int(v * 10):02d}"
            meas.append({"name": name, "spice":
                         f".meas tran {name} FIND i(Vsense_{kind}) AT={t:.9g}"})
    return lines, f"200p {len(levels) * T:.6g} 0 200p", meas


# (label, source resistance ohm, units per side)
SETTLE_CASES = [("nom", RS, UNITS), ("clo", RS, 410), ("chi", RS, 614),
                ("r200", 200, 614), ("r250", 250, 614), ("r300", 300, 614),
                ("r400", 400, 614)]
# differential input held in the measured cycle, V
SETTLE_INPUTS = {"pfs": VREF, "nfs": -VREF}


def settle_cycles():
    """Cycle pairs per input: (plates previously at -input, then at +input).

    Both samples share every charge-injection term, so their difference is the
    settling residual alone. Cycle 0 is start-up and is not measured.
    """
    cycles = [(VREF, VREF)]                     # (input, previous) per cycle
    index = {}
    for name, vd in SETTLE_INPUTS.items():
        index[name] = (len(cycles), len(cycles) + 1)
        cycles += [(vd, -vd), (vd, vd)]
    return cycles, index


def steps(values):
    """PWL holding values[k] through cycle k, changing 58 ns into each cycle."""
    pts = [(0.0, values[0])]
    for k in range(1, len(values)):
        t = (k - 1) * T + 58e-9
        pts += [(t, values[k - 1]), (t + 1e-9, values[k])]
    return " ".join(f"{t:.9g} {v:.9g}" for t, v in pts)


def bench_settle(kind, *, front_end=side, cases=SETTLE_CASES):
    cycles, index = settle_cycles()
    lines = supplies() + clocks() + common()
    # The input for cycle k is already present; "previous" drives the reset
    # switches, which close 60..98 ns into cycle k-1.
    for s, sign in (("p", 1), ("n", -1)):
        lines += [f"Vsrc{s} src{s} 0 pwl({steps([VCM + sign * c[0] / 2 for c in cycles])})",
                  f"Vprv{s} prv{s} 0 pwl({steps([VCM + sign * c[1] / 2 for c in cycles])})"]
    meas = []
    for label, rs, units in cases:
        for s in ("p", "n"):
            lines += front_end(f"{label}{s}", kind, f"src{s}", rs, units, f"prv{s}")
        lines.append(f"Bd_{label} d_{label} 0 V=v(top_{label}p)-v(top_{label}n)")
        for name, (a, b) in index.items():
            for suffix, k in (("step", a), ("ref", b)):
                meas.append(meas_at(f"{label}_{name}_{suffix}", f"d_{label}",
                                    k * T + T0 + TW + T_MEAS))
    return lines, f"200p {len(cycles) * T:.6g} 0 200p", meas


def tone(k):
    """Differential input at the sampling instant of cycle k."""
    t = k * T + T0 + TW + TLAG / 2
    return AMP_DIFF * math.sin(2 * math.pi * FIN * t)


def bench_tone(kind, rs=RS, units=UNITS, *, front_end=side):
    total = NSKIP + NREC
    lines = supplies() + clocks() + common()
    for s, sign in (("p", 1), ("n", -1)):
        prev = [VCM] + [VCM + sign * tone(k - 1) / 2 for k in range(1, total)]
        lines += [f"Vsrc{s} src{s} 0 sin({VCM} {sign * AMP_DIFF / 2:.9g} {FIN:.9g})",
                  f"Vprv{s} prv{s} 0 pwl({steps(prev)})"]
        lines += front_end(s, kind, f"src{s}", rs, units, f"prv{s}")
    lines.append("Bd d 0 V=v(top_p)-v(top_n)")
    meas = [meas_at(f"s{k:02d}", "d", (NSKIP + k) * T + T0 + TW + T_MEAS)
            for k in range(NREC)]
    return lines, f"200p {total * T:.6g} 0 200p", meas


# Highest input the README draft allows is VREF = VDD, so one case tracks VDD.
STRESS_INPUTS = {
    "lo": "Vsrc_lo src_lo 0 0",
    "ref": f"Vsrc_ref src_ref 0 {VREF}",
    "vdd": "Bsrc_vdd src_vdd 0 V=v(vddr)",
    "sin": f"Vsrc_sin src_sin 0 sin({VCM} {VCM} {FIN:.9g})",
}
TERMINALS = {"vgs": (1, 2), "vgd": (1, 0), "vds": (0, 2), "vgb": (1, 3)}
VOFF = 0.2      # V: with VGS and VGD both below this the channel is surely off


def bench_stress():
    """Ramped supply from 0 V with the clocks already running, then ten cycles."""
    lines = supplies(ramp=150e-9) + clocks() + common()
    lines.append(f"Vprv prv 0 {VCM}")
    meas = []
    for tag, source in STRESS_INPUTS.items():
        lines.append(source)
        lines += side(tag, "boot", f"src_{tag}", RS, UNITS, "prv")
        boosters = {"": (tag, f"in_{tag}", f"bp_{tag}", "ck", "ckb"),
                    "c": (f"{tag}c", "vcm", f"top_{tag}", "cktop", "cktopb")}
        for which, (t, i, o, c, cb) in boosters.items():
            for name, dev in BOOT.items():
                nodes = [fmt(x, t=t, i=i, o=o, c=c, cb=cb) for x in dev[:4]]
                for q, (a, b) in TERMINALS.items():
                    va, vb = (("0" if nodes[j] == "0" else f"v({nodes[j]})") for j in (a, b))
                    meas.append({"name": f"{q}_{name}{which}_{tag}",
                                 "expr": f"vecmax(abs({va}-{vb}))"})
                # VGB again, only while the channel is off and cannot screen
                # the gate from the bulk.
                d_, g_, s_, b_ = ("0" if n == "0" else f"v({n})" for n in nodes)
                sign = "" if dev[4] == "n" else "-"
                off = "*".join(f"(({sign}({g_}-{x})) lt {VOFF})" for x in (s_, d_))
                meas.append({"name": f"vgboff_{name}{which}_{tag}",
                             "expr": f"vecmax(abs({g_}-{b_})*{off})"})
    return lines, f"50p {10 * T:.6g} 0 50p", meas


BENCHES = {
    "ron": bench_ron,
    "settle_boot": lambda: bench_settle("boot"),
    "settle_tg": lambda: bench_settle("tg"),
    "tone_boot": lambda: bench_tone("boot"),
    "tone_boot_r200": lambda: bench_tone("boot", 200, 614),   # at the drive limit
    "tone_tg": lambda: bench_tone("tg"),
    "stress": bench_stress,
}


def request(name, args, meas):
    cap = {"lib": "libs.tech/ngspice/models/cornerCAP.lib", "section": "cap_typ"}
    return {
        "netlist": f"{name}.spice",
        "engine": "ngspice",
        "models": {"pdk": "ihp-sg13cmos5l",
                   "lib": "libs.tech/ngspice/models/cornerMOSlv.lib"},
        "corners": {
            "process": [{"name": k, "sections": [v, cap]} for k, v in MOS.items()],
            "temperature_c": [-40, 27, 125],
            "supply_v": {"vdd": [1.08, 1.2, 1.32]},
        },
        "analysis": {"kind": "tran", "args": args},
        "measurements": meas,
        "options": {
            "timeout_s": 600,
            "keep_artifacts": False,
            "osdi_preload": [f"$PDK_ROOT/ihp-sg13cmos5l/libs.tech/ngspice/osdi/{m}.osdi"
                             for m in OSDI],
            "ngspice_init": ["set num_threads=1", "set numdgt=10", "set measureprec=10"],
        },
        "batch": {"capacity_wait_s": 600},
    }


def build(name):
    lines, args, meas = BENCHES[name]()
    head = [f"* {name}: generated by sim/sampling-switch/make_testbench.py; do not edit",
            ".options reltol=1e-5 abstol=1e-13 vntol=1e-7 chgtol=1e-15"]
    return "\n".join(head + lines) + "\n", request(name, args, meas)


def main():
    OUT.mkdir(exist_ok=True)
    for name in BENCHES:
        netlist, req = build(name)
        (OUT / f"{name}.spice").write_text(netlist)
        (OUT / f"{name}.request.json").write_text(json.dumps(req, indent=1) + "\n")


if __name__ == "__main__":
    main()
