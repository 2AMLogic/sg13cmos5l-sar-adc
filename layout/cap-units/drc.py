"""Run the PDK's own DRC deck on every unit and abutment pair.

    python layout/cap-units/drc.py            # needs the `klayout` pip module

All cases are tiled, TILE um apart, into one layout so the deck runs once. Each
violation is attributed to the case cell the report names (markers are in that
cell's coordinates). Density and antenna
rules are not run (a lone unit cannot satisfy a density rule).
Writes layout/cap-units/drc_pdk.json, and only for a complete run. The PDK
runner exits normally when a rule-table worker dies (a missing shared include is
enough), so a report alone proves nothing: every selected table must log its
completion, and the under-spaced abutment pairs must still fail.
"""

import hashlib
import importlib.util
import json
import os
import pathlib
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
TILE = 40.0  # um, far beyond any spacing rule between these metals
PER_ROW = 6
MIN_GAP = 0.21  # um; closer (not merged) metal boxes must violate a spacing rule
MAXIMAL = "sg13cmos5l_maximal"


def selected_tables(deck_dir):
    """The rule tables `run_drc.py --no_density --mp=2` starts, by its own listing."""
    spec = importlib.util.spec_from_file_location("pdk_run_drc", deck_dir / "run_drc.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    groups = ("feol", "beol", "forbidden", "offgrid", "angle", "pin")
    tables = runner.get_list_of_tables(deck_dir, {f"no_{g}": "false" for g in groups})
    return [MAXIMAL] + sorted(set(tables))


def incomplete_tables(work, stem, topcell, tables):
    """Tables whose worker log is absent or does not end in the deck's completion line."""
    bad = []
    for table in tables:
        done = ("KLayout DRC run for maximum ruleSet completed in" if table == MAXIMAL
                else f"KLayout DRC run for tables '{table}' completed in")
        log = work / f"{stem}_{topcell}_{table}.log"
        if not log.is_file() or done not in log.read_text(errors="replace"):
            bad.append(table)
    return bad


def silent_controls(cases):
    """Under-spaced pairs that came out clean, or ['none'] if there is no such pair."""
    controls = [c for c in cases if c["gap_um"] is not None and 0 < c["gap_um"] < MIN_GAP]
    return [c["gds"] for c in controls if c["clean"]] if controls else ["none"]


def main():
    import klayout.db as db

    pdk = pathlib.Path(os.environ["PDK_ROOT"]) / "ihp-sg13cmos5l"
    deck_dir = pdk / "libs.tech/klayout/tech/drc"
    cases = json.loads((HERE / "gds/units.json").read_text())

    merged = db.Layout()
    merged.dbu = 0.001
    top = merged.create_cell("drc_tiles")
    for i, case in enumerate(cases):
        source = db.Layout()
        source.read(str(HERE / "gds" / case["gds"]))
        cell = merged.create_cell(pathlib.Path(case["gds"]).stem)
        cell.copy_tree(source.top_cell())
        at = db.DVector((i % PER_ROW) * TILE, (i // PER_ROW) * TILE)
        box = cell.dbbox()
        top.insert(db.DCellInstArray(cell.cell_index(), db.DTrans(at - db.DVector(box.left, box.bottom))))
    work = REPO / "sim/build/drc/all"
    work.mkdir(parents=True, exist_ok=True)
    for old in [*work.glob("*.lyrdb"), *work.glob("*.log")]:
        old.unlink()
    gds = work / "drc_tiles.gds"
    merged.write(str(gds))
    status = subprocess.run([sys.executable, str(deck_dir / "run_drc.py"), f"--path={gds}",
                    f"--run_dir={work}", "--no_density", "--mp=2"],
                   check=False, stdout=(work / "stdout.log").open("w"), stderr=subprocess.STDOUT).returncode

    tables = selected_tables(deck_dir)
    missing = incomplete_tables(work, gds.stem, top.name, tables)
    if status not in (0, 1) or missing:  # 1 is the runner's "violations found"
        sys.exit(f"incomplete DRC run (exit {status}), nothing written; unfinished tables: "
                 f"{missing}; see sim/build/drc/all/stdout.log")
    reports = sorted(work.glob("*.lyrdb"))
    if not reports:
        sys.exit("no DRC report was written; see sim/build/drc/all/stdout.log")
    found = {pathlib.Path(c["gds"]).stem: {} for c in cases}
    rules_run = set()
    for report in reports:
        root = ET.parse(report).getroot()
        rules_run.update(c.findtext("name") for c in root.iter("category") if c.findtext("name"))
        for item in root.iter("item"):
            rule = item.findtext("category").strip("'")
            cell = item.findtext("cell")
            if cell not in found:  # never drop a violation that cannot be attributed
                sys.exit(f"violation of {rule} outside a case cell: {cell}")
            found[cell][rule] = found[cell].get(rule, 0) + 1
    result = {
        "deck": "libs.tech/klayout/tech/drc/run_drc.py --no_density",
        "deck_sha256": hashlib.sha256((deck_dir / "ihp-sg13cmos5l.drc").read_bytes()).hexdigest(),
        "maximal_deck_sha256": hashlib.sha256(
            (deck_dir / "rule_decks/sg13cmos5l_maximal.drc").read_bytes()).hexdigest(),
        "pdk_commit": json.loads((REPO / "sim/toolchain.json").read_text())["pdk_version"],
        "tables_completed": tables,
        "rule_categories_reported": len(rules_run),
        "cases": [dict(gds=c["gds"], gap_um=c["gap_um"],
                       violations=found[pathlib.Path(c["gds"]).stem],
                       clean=not found[pathlib.Path(c["gds"]).stem])
                  for c in cases],
    }
    silent = silent_controls(result["cases"])
    if silent:
        sys.exit(f"spacing controls did not fail, nothing written: {silent}")
    (HERE / "drc_pdk.json").write_text(json.dumps(result, indent=1) + "\n")
    for case in result["cases"]:
        print(case["gds"], "clean" if case["clean"] else case["violations"])


if __name__ == "__main__":
    main()
