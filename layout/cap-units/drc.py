"""Run the PDK's own DRC deck on every unit and abutment pair.

    python layout/cap-units/drc.py            # needs the `klayout` pip module

All cases are tiled, TILE um apart, into one layout so the deck runs once. Each
violation is attributed to the case cell the report names (markers are in that
cell's coordinates). Density and antenna
rules are not run (a lone unit cannot satisfy a density rule).
Writes layout/cap-units/drc_pdk.json.
"""

import hashlib
import json
import os
import pathlib
import subprocess
import sys
import xml.etree.ElementTree as ET

import klayout.db as db

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
TILE = 40.0  # um, far beyond any spacing rule between these metals
PER_ROW = 6


def main():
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
    for old in work.glob("*.lyrdb"):
        old.unlink()
    gds = work / "drc_tiles.gds"
    merged.write(str(gds))
    subprocess.run([sys.executable, str(deck_dir / "run_drc.py"), f"--path={gds}",
                    f"--run_dir={work}", "--no_density", "--mp=2"],
                   check=False, stdout=(work / "stdout.log").open("w"), stderr=subprocess.STDOUT)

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
        "rule_categories_reported": len(rules_run),
        "cases": [dict(gds=c["gds"], gap_um=c["gap_um"],
                       violations=found[pathlib.Path(c["gds"]).stem],
                       clean=not found[pathlib.Path(c["gds"]).stem])
                  for c in cases],
    }
    (HERE / "drc_pdk.json").write_text(json.dumps(result, indent=1) + "\n")
    for case in result["cases"]:
        print(case["gds"], "clean" if case["clean"] else case["violations"])


if __name__ == "__main__":
    main()
