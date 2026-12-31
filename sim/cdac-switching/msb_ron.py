#!/usr/bin/env python3
"""Switch part of the MSB path resistance (debug probe, not a grid record).

    python3 sim/cdac-switching/msb_ron.py <work-dir>    # needs ngspice and $PDK_ROOT

DC operating points only, `mos_ss`, 1.08 V: the switches of the eight
thermometer elements that make up the MSB weight (256 units of one side), each
with 1 mV across it. The VCM gate is given `GATE_VCM`, the largest boosted
level seen in the `ref0` waveform probe at ss, -40 C, 1.08 V.
"""

import os
import pathlib
import re
import subprocess
import sys

import make_testbench as mt

VDD, DV, GATE_VCM = 1.08, 0.001, 1.40
TEMPS = (-40, 27, 125)
# path: (MOS kind, total width per side, gate V, channel V, bulk)
PATHS = {"VCM": ("n", mt.W_CM, GATE_VCM, mt.VCM, "0"),
         "VREFP": ("p", mt.W_REFP, 0.0, mt.VREF - DV, "vdd"),
         "VREFN": ("n", mt.W_REFN, VDD, 0.0, "0")}


def deck():
    pdk = pathlib.Path(os.environ["PDK_ROOT"]) / "ihp-sg13cmos5l/libs.tech/ngspice"
    lines = ["* msb_ron", f".lib {pdk}/models/cornerMOSlv.lib mos_ss",
             ".control", f"pre_osdi {pdk}/osdi/psp103.osdi", f"pre_osdi {pdk}/osdi/psp103_nqs.osdi",
             ".endc", f"Vdd vdd 0 {VDD}"]
    for name, (kind, total, gate, level, bulk) in PATHS.items():
        lines += [f"Vg{name} g{name} 0 {gate}", f"Vs{name} s{name} 0 {level}",
                  f"Vd{name} d{name} s{name} {DV}"]
        lines += [mt.mos(f"{name}{e}", f"d{name}", f"g{name}", f"s{name}", bulk, kind,
                         mt.width(total, units)) for e, units in mt.L.THERM[:8]]
    lines += [".control", f"foreach t {' '.join(map(str, TEMPS))}", "  set temp = $t", "  op"]
    for name in PATHS:
        lines += [f"  let r = abs({DV}/i(vd{name}))", f'  echo "point $t {name} $&r"']
    return "\n".join([*lines, "end", ".endc", ".end", ""])


def main(argv):
    work = pathlib.Path(argv[0]).resolve()
    work.mkdir(parents=True, exist_ok=True)
    (work / "msb_ron.spice").write_text(deck())
    out = subprocess.run(["ngspice", "-b", "msb_ron.spice"], cwd=work, capture_output=True,
                         text=True, check=True).stdout
    points = re.findall(r"^point (\S+) (\S+) (\S+)", out, re.M)
    if len(points) != len(TEMPS) * len(PATHS):
        sys.exit(f"expected {len(TEMPS) * len(PATHS)} points, got {len(points)}")
    print(f"mos_ss, {VDD} V, 256 units of one side; VCM gate {GATE_VCM} V")
    print("| T (C) | path | Ron (ohm) |")
    print("|---|---|---|")
    for temp, name, r in points:
        print(f"| {temp} | {name} | {float(r):.1f} |")


if __name__ == "__main__":
    main(sys.argv[1:])
