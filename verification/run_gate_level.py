#!/usr/bin/env python3
"""Run the pinned cocotb regression on a routed netlist (zero delay).

    PDK_ROOT=<dir> python3 verification/run_gate_level.py <routed sar_ctrl.v>

The controller source is swapped for the routed netlist and the PDK's cell
models; the testbench and tests are the pinned ones, unchanged. The testbench
overrides parameter ``N``, which a flat netlist does not have, so the netlist
module is renamed and wrapped in a generated ``sar_ctrl #(N)`` shim. No SDF is
annotated, so this checks the sequence, not timing. Exit 2: tools missing.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run as regression  # noqa: E402

SHIM = """
module sar_ctrl #(parameter integer N = 10) (
    input wire clk, input wire rst_n, input wire start, input wire ready, input wire cmp,
    output wire [9:0] dac, output wire [9:0] data,
    output wire valid, output wire busy, output wire sample_en
);
    sar_ctrl_netlist u (.clk(clk), .rst_n(rst_n), .start(start), .ready(ready), .cmp(cmp),
        .dac(dac), .data(data), .valid(valid), .busy(busy), .sample_en(sample_en));
endmodule
"""


def main() -> int:
    if len(sys.argv) != 2 or "PDK_ROOT" not in os.environ:
        print(__doc__)
        return 2
    missing = regression.missing_tools()
    if missing:
        print("\n".join(f"ERROR: {reason}" for reason in missing))
        return 2
    cells = Path(os.environ["PDK_ROOT"]) / "ihp-sg13cmos5l/libs.ref/sg13cmos5l_stdcell/verilog"
    rtl = regression.REPO_ROOT / "rtl" / "sar_ctrl.v"
    build = regression.DEFAULT_BUILD_DIR / "gate"
    build.mkdir(parents=True, exist_ok=True)
    netlist, renamed = re.subn(r"^module sar_ctrl\b", "module sar_ctrl_netlist",
                               Path(sys.argv[1]).read_text(), flags=re.M)
    if renamed != 1:
        print("ERROR: the netlist does not define module sar_ctrl exactly once")
        return 1
    gates = build / "sar_ctrl_gates.v"
    gates.write_text("`timescale 1ns / 1ps\n" + netlist + SHIM)
    sources = [cells / "sg13cmos5l_udp.v", cells / "sg13cmos5l_stdcell.v"]
    sources += [gates if s == rtl else s for s in regression.SOURCES]
    return regression.run_results(build, sources=sources)[0]


if __name__ == "__main__":
    sys.exit(main())
