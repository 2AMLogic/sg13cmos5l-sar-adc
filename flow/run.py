#!/usr/bin/env python3
"""Synthesize, place, route and check ``sar_ctrl`` on ``sg13cmos5l_stdcell``.

    PDK_ROOT=<dir holding ihp-sg13cmos5l> python3 flow/run.py <record-id>

Builds in ``flow/build/`` (git-ignored) and copies the reports and routed
views into ``flow/records/<record-id>/``. Records are append-only: an existing
record directory is refused. The record is staged and then renamed into place,
so an interrupted run leaves no record under that ID and can be retried. One
run at a time holds ``flow/build``. Needs ``klt``, ``yosys`` and ``openroad``.

Exit status: 0 when the three power gates of ``flow/README.md`` and the ERC
negative control pass; 1 when any of them fails (the record is still written,
with the failures in ``summary.json``); 2 when the run is refused; other
non-zero values when a tool step fails. Timing and DRC are recorded but do not
set the status, so sensitivity runs with negative slack can be kept.
"""

from __future__ import annotations

import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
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


def gate_failures(par: dict, lvs: dict, supply: dict, notie: dict) -> list[str]:
    """Why the power gates of ``flow/README.md`` fail; empty when they pass."""
    bad = []
    power = par.get("power") or {}
    if power.get("pdn") is not True or not (power.get("tapcell_master")
                                            or power.get("tapless") is True):
        bad.append("gate 1: P&R reports no PDN with a tapcell master or tapless library")
    connectivity = (lvs.get("power_connectivity") or {}).get("status")
    if lvs.get("status") != "match" or connectivity != "match":
        bad.append(f"gate 2: LVS status {lvs.get('status')}, power_connectivity {connectivity}")
    islands = {n["name"]: n["matched_islands"] for n in supply.get("nets", [])}
    if (supply.get("erc_status") != "clean" or supply.get("erc_finding_count") != 0
            or islands.get("VDD") != 1 or islands.get("VSS") != 1):
        bad.append(f"gate 3: ERC {supply.get('erc_status')}, "
                   f"{supply.get('erc_finding_count')} findings, islands {islands}")
    if not any(f.get("rule") == "erc.missing_tie" and f.get("layer") == "nwell_vdd"
               for f in notie.get("erc_findings", [])):
        bad.append("gate 3 control: no erc.missing_tie on nwell_vdd, so the tie read is vacuous")
    return bad


def publish(record: Path, files: list[Path], summary: dict) -> None:
    """Stage a complete record beside ``record``, then rename it into place."""
    record.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=".staging-", dir=record.parent))
    try:
        for path in files:
            shutil.copy(path, stage / path.name)
        (stage / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        stage.chmod(0o755)
        if record.exists():
            raise FileExistsError(f"{record} exists; records are append-only")
        stage.rename(record)
    finally:
        shutil.rmtree(stage, ignore_errors=True)  # already gone once renamed


def main() -> int:
    if len(sys.argv) != 2 or "PDK_ROOT" not in os.environ:
        print(__doc__)
        return 2
    record = ROOT / "flow" / "records" / sys.argv[1]
    with open(ROOT / "flow" / "build.lock", "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("another flow run holds flow/build; try again when it ends")
            return 2
        return run(record)


def run(record: Path) -> int:
    """The whole flow; the caller holds the build lock."""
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
        "record": record.name,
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
    summary["gate_failures"] = gate_failures(par, lvs, supply, notie)
    reports = ("synthesize.json", "par.json", "sta.json", "extract.json", "lvs.json",
               "drc.json", "erc.json", "erc-control-notie.json")
    views = (BUILD / "synth" / f"{TOP}_synth.v", ROUTE / f"{TOP}.def", ROUTE / f"{TOP}.gds",
             ROUTE / f"{TOP}.v", ROUTE / f"{TOP}_route.spef", ROUTE / f"{TOP}.gate.spice")
    publish(record, [BUILD / name for name in reports] + list(views), summary)
    print(json.dumps(summary, indent=2))
    for failure in summary["gate_failures"]:
        print(f"FAIL {failure}")
    return 1 if summary["gate_failures"] else 0


if __name__ == "__main__":
    sys.exit(main())
