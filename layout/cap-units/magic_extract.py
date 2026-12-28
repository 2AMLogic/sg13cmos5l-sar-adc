"""Magic parasitic extraction of the drawn units, as a second extractor.

    PDK_ROOT=... python3 layout/cap-units/magic_extract.py

Uses the PDK's magic technology file. Magic's model is 2.5-D and does not treat
via walls, so it is reported beside extract.py, not as a reference.
Writes layout/cap-units/extracted_magic.json.
"""

import json
import os
import pathlib
import re
import subprocess
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = """gds read {gds}
load {name}
select top cell
extract all
ext2spice cthresh 0
ext2spice rthresh infinite
ext2spice format ngspice
ext2spice -o out.spice
quit -noprompt
"""


def main():
    env = dict(os.environ, PDK="ihp-sg13cmos5l")
    rc = pathlib.Path(env["PDK_ROOT"]) / "ihp-sg13cmos5l/libs.tech/magic/ihp-sg13cmos5l.magicrc"
    rows = []
    for case in json.loads((HERE / "gds/units.json").read_text()):
        if case["gap_um"] is not None:
            continue
        with tempfile.TemporaryDirectory() as work:
            script = pathlib.Path(work) / "x.tcl"
            script.write_text(SCRIPT.format(gds=HERE / "gds" / case["gds"], name=case["top"]))
            subprocess.run(["magic", "-dnull", "-noconsole", "-rcfile", str(rc), str(script)],
                           cwd=work, env=env, stdin=subprocess.DEVNULL, capture_output=True,
                           check=True, timeout=120)
            text = (pathlib.Path(work) / "out.spice").read_text()
        caps = re.findall(r"^C\d+ (\S+) (\S+) ([\d.]+)f", text, re.M)
        plate = [float(c) for a, b, c in caps if "sub" not in (a.lower(), b.lower())]
        ground = [float(c) for a, b, c in caps if "sub" in (a.lower(), b.lower())]
        rows.append({"name": case["top"], "c_pm_ff": sum(plate), "c_sub_ff": ground,
                     "nets": len({n for a, b, _ in caps for n in (a, b)} - {"sub", "SUB"})})
        print(rows[-1])
    (HERE / "extracted_magic.json").write_text(json.dumps({"rows": rows}, indent=1) + "\n")


if __name__ == "__main__":
    main()
