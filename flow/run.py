#!/usr/bin/env python3
"""Synthesize, place, route and check ``sar_ctrl`` on ``sg13cmos5l_stdcell``.

    PDK_ROOT=<dir holding ihp-sg13cmos5l> python3 flow/run.py <record-id>

Builds in ``flow/build/`` (git-ignored) and copies the reports and routed
views into ``flow/records/<record-id>/``. Records are append-only: an existing
record directory is refused. Needs ``klt``, ``yosys`` and ``openroad``.

The exit status says only that every tool step ran. The verdicts are printed
and are in ``summary.json``; a failed gate is recorded, not hidden.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "flow" / "build"
ROUTE = BUILD / "par" / "route"
TOP = "sar_ctrl"
PDK = "ihp-sg13cmos5l"
LIB = "sg13cmos5l_stdcell"


def klt(args, report: Path, ok=(0,)) -> dict:
    """Run one ``klt`` command, keep its JSON report, return it parsed."""
    print("+ klt", " ".join(args), flush=True)
    done = subprocess.run(["klt", *args, "--format", "json"], cwd=ROOT,
                          stdout=subprocess.PIPE, text=True)
    report.write_text(done.stdout)
    if done.returncode not in ok:
        raise SystemExit(f"klt {args[0]} exited {done.returncode}; see {report}")
    return json.loads(done.stdout)


def main() -> int:
    if len(sys.argv) != 2 or "PDK_ROOT" not in os.environ:
        print(__doc__)
        return 2
    record = ROOT / "flow" / "records" / sys.argv[1]
    if record.exists():
        print(f"{record} exists; records are append-only")
        return 2
    lef = Path(os.environ["PDK_ROOT"]) / PDK / "libs.ref" / LIB / "lef" / f"{LIB}.lef"
    shutil.rmtree(BUILD, ignore_errors=True)
    BUILD.mkdir(parents=True)

    klt(["synthesize", "flow/synthesize-request.json", "--pdk", PDK], BUILD / "synthesize.json")
    par = klt(["place-and-route", "flow/par/request-par.json", "--pdk", PDK], BUILD / "par.json")
    sta = klt(["sta", "flow/par/request-sta.json", "--pdk", PDK], BUILD / "sta.json")
    gds = f"flow/build/par/route/{TOP}.gds"
    klt(["extract", gds, "--deck", "sg13cmos5l", "--pdk", PDK, "--abstract-cells", "sg13cmos5l_*",
         "--abstract-cell-lef", str(lef), "--def-net-names",
         "-o", f"flow/build/par/route/{TOP}.gate.spice"], BUILD / "extract.json")
    lvs = klt(["lvs", "flow/par/request-lvs.json"], BUILD / "lvs.json", ok=(0, 3))
    drc = klt(["drc", gds, "--deck", "sg13cmos5l"], BUILD / "drc.json", ok=(0, 3))

    def erc(spec: str, name: str) -> dict:
        # --findings-only skips the antenna half: exit 4 (antenna not graded)
        # is a clean connectivity read, exit 3 a finding.
        return klt(["erc", gds, spec, "--top", TOP, "--findings-only", "--compact"],
                   BUILD / name, ok=(0, 3, 4))

    supply = erc("flow/par/erc-spec.json", "erc.json")
    # Negative control: an n-well tap required to lie on a layer the design
    # never draws cannot exist, so a tie read that stays clean is vacuous.
    spec = json.loads((ROOT / "flow" / "par" / "erc-spec.json").read_text())
    for tie in spec["ties"]:
        if tie["name"] == "nwell_vdd":
            tie["tap_requires"] = ["31/0", "250/0"]
    (BUILD / "erc-spec-notie.json").write_text(json.dumps(spec))
    notie = erc("flow/build/erc-spec-notie.json", "erc-control-notie.json")

    power = par["power"]
    summary = {
        "record": sys.argv[1],
        "klt": par["provenance"]["klt_version"],
        "klt_commit": par["provenance"]["klt_git_commit"],
        "openroad": par["engine_version"],
        "pdk": par["provenance"]["pdk"]["version"],
        "gate1_pdn": {k: power[k] for k in ("pdn", "tapless", "tapcell_master")},
        "gate2_lvs": {"status": lvs["status"],
                      "power_connectivity": lvs["power_connectivity"]["status"]},
        "gate3_erc": {
            "erc_status": supply["erc_status"],
            "findings": supply["erc_finding_count"],
            "islands": {n["name"]: n["matched_islands"] for n in supply["nets"]},
            "negative_control_findings": notie["erc_finding_count"],
        },
        "drc_curated_deck": {"status": drc["status"], "violations": drc["violation_count"]},
        "sta": [{k: c[k] for k in ("corner", "worst_slack_ns", "worst_hold_slack_ns",
                                   "setup_violation_count", "hold_violation_count",
                                   "timing_status")} for c in sta["corners"]],
    }
    record.mkdir(parents=True)
    for name in ("synthesize.json", "par.json", "sta.json", "extract.json", "lvs.json",
                 "drc.json", "erc.json", "erc-control-notie.json"):
        shutil.copy(BUILD / name, record / name)
    for path in (BUILD / "synth" / f"{TOP}_synth.v", ROUTE / f"{TOP}.def", ROUTE / f"{TOP}.gds",
                 ROUTE / f"{TOP}.v", ROUTE / f"{TOP}_route.spef", ROUTE / f"{TOP}.gate.spice"):
        shutil.copy(path, record / path.name)
    (record / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
