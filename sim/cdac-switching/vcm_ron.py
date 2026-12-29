#!/usr/bin/env python3
"""On-resistance of the VCM switch at the slow MOS corner (debug probe, not a grid record).

    python3 sim/cdac-switching/vcm_ron.py <work-dir>    # needs ngspice and $PDK_ROOT

One ngspice process, DC operating points only: the NMOS of make_testbench with
its source at VCM, its gate at VDD and 1 mV across it, `mos_ss`, over
temperature and supply. The 10 um result is scaled to one side's total width.
"""

import os
import pathlib
import re
import subprocess
import sys

import make_testbench as mt

W_PROBE, VDS = 10, 0.001
TEMPS, SUPPLIES = (-40, 27, 125), (1.08, 1.2, 1.32)


def deck():
    pdk = pathlib.Path(os.environ["PDK_ROOT"]) / "ihp-sg13cmos5l/libs.tech/ngspice"
    return "\n".join([
        "* vcm_ron",
        f".lib {pdk}/models/cornerMOSlv.lib mos_ss",
        ".control", f"pre_osdi {pdk}/osdi/psp103.osdi", ".endc",
        "Vg g 0 1.08", f"Vs s 0 {mt.VCM}", f"Vd d s {VDS}",
        mt.mos("1", "d", "g", "s", "0", "n", W_PROBE),
        ".control",
        f"foreach t {' '.join(map(str, TEMPS))}",
        "  set temp = $t",
        f"  foreach v {' '.join(map(str, SUPPLIES))}",
        "    alter vg = $v",
        "    op",
        f"    let r = -{VDS}/i(vd)",
        '    echo "point $t $v $&r"',
        "  end", "end", ".endc", ".end", ""])


def main(argv):
    work = pathlib.Path(argv[0]).resolve()
    work.mkdir(parents=True, exist_ok=True)
    (work / "vcm_ron.spice").write_text(deck())
    out = subprocess.run(["ngspice", "-b", "vcm_ron.spice"], cwd=work, capture_output=True,
                         text=True, check=True).stdout
    points = re.findall(r"^point (\S+) (\S+) (\S+)", out, re.M)
    if len(points) != len(TEMPS) * len(SUPPLIES):
        sys.exit(f"expected {len(TEMPS) * len(SUPPLIES)} points, got {len(points)}")
    print(f"mos_ss, source {mt.VCM} V, gate = VDD; {W_PROBE} um scaled to {mt.W_CM} um per side")
    print("| T (C) | VDD (V) | Ron, 10 um (ohm) | Ron, one side (ohm) |")
    print("|---|---|---|---|")
    for temp, vdd, r in points:
        print(f"| {temp} | {vdd} | {float(r):.0f} | {float(r) * W_PROBE / mt.W_CM:.0f} |")


if __name__ == "__main__":
    main(sys.argv[1:])
