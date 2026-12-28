"""Draw MoM unit capacitors with the PDK's own PCells.

Run with the KLayout application (not the pip module), from the repo root:

    klayout -b -r layout/cap-units/make_units.py \
        -rd pdk=$PDK_ROOT/ihp-sg13cmos5l -rd out=layout/cap-units/gds

`out` receives one GDS per unit, one per abutment pair (for the spacing search)
and `units.json` listing them.
"""

import json
import os
import sys

import pya

tech = os.path.join(pdk, "libs.tech", "klayout")  # noqa: F821  (-rd variable)
sys.path += [os.path.join(tech, "python"),
             os.path.join(tech, "python", "pycell4klayout-api", "source", "python")]
import sg13cmos5l_pycell_lib  # noqa: E402,F401  registers SG13_dev

METALS = ((8, 0), (10, 0), (30, 0), (50, 0))
# name: (device, l um, w um, mmin, mmax, feed or None)
UNITS = {}
for size, (l, w) in {"min": (2.0, 2.0), "mid": (4.2, 3.56), "big": (8.4, 8.9)}.items():
    UNITS[f"cmomi_{size}_m14_double"] = ("cap_cmomi", l, w, 1, 4, "double")
for mmin, mmax in ((2, 4), (1, 3), (3, 4)):
    UNITS[f"cmomi_mid_m{mmin}{mmax}_double"] = ("cap_cmomi", 4.2, 3.56, mmin, mmax, "double")
UNITS["cmomi_mid_m14_same"] = ("cap_cmomi", 4.2, 3.56, 1, 4, "same")
for size, side in {"min": 2.0, "mid": 3.6, "big": 8.6}.items():
    UNITS[f"cmomf_{size}_m14"] = ("cap_cmomf", side, side, 1, 4, None)
for mmin, mmax in ((2, 4), (1, 3), (3, 4)):
    UNITS[f"cmomf_mid_m{mmin}{mmax}"] = ("cap_cmomf", 3.6, 3.6, mmin, mmax, None)

# Gaps tried between the metal bounding boxes of two identical neighbours.
GAPS = (0.0, 0.10, 0.175, 0.18, 0.205, 0.21, 0.25)
PAIRS = ("cmomi_mid_m14_double", "cmomf_mid_m14")


def draw(name, gap=None):
    device, l, w, mmin, mmax, feed = UNITS[name]
    layout = pya.Layout()
    layout.dbu = 0.001
    params = {"l": f"{l}u", "w": f"{w}u", "mmin": mmin, "mmax": mmax}
    if feed:
        params["feed"] = feed
    # Set before the first create_cell: without it the PCell cannot resolve its
    # technology and returns an empty variant.
    layout.technology_name = "sg13cmos5l"
    pcell = layout.create_cell(device, "SG13_dev", params)
    if pcell is None or pcell.bbox().empty():
        raise RuntimeError(f"{name}: PCell call failed")
    top = layout.create_cell(name)
    top.insert(pya.CellInstArray(pcell.cell_index(), pya.Trans()))
    top.flatten(True)
    box = pya.Box()
    for layer in METALS:
        box += top.bbox_per_layer(layout.layer(*layer))
    if box.empty():
        raise RuntimeError(f"{name}: PCell drew no metal")
    if gap is not None:
        single = layout.create_cell("unit")
        single.copy_tree(top)
        top.clear()
        step = box.width() + round(gap / layout.dbu)
        for i in (0, 1):
            top.insert(pya.CellInstArray(single.cell_index(), pya.Trans(pya.Vector(i * step, 0))))
    options = pya.SaveLayoutOptions()
    options.write_context_info = False
    options.gds2_write_timestamps = False
    path = name if gap is None else f"pair_{name}_{int(round(gap * 1000)):03d}nm"
    options.add_cell(top.cell_index())
    layout.write(os.path.join(out, path + ".gds"), options)  # noqa: F821
    return {"gds": path + ".gds", "top": name, "device": device, "l_um": l, "w_um": w,
            "mmin": mmin, "mmax": mmax, "feed": feed, "gap_um": gap,
            "metal_bbox_um": [box.width() * layout.dbu, box.height() * layout.dbu]}


def warm_up():
    """The first PCell call of a KLayout 0.30 batch session raises inside
    pycell4klayout-api and yields an empty cell; spend it on a discarded one."""
    layout = pya.Layout()
    layout.technology_name = "sg13cmos5l"
    layout.create_cell("cap_cmomi", "SG13_dev", {})


warm_up()
os.makedirs(out, exist_ok=True)  # noqa: F821
cells = [draw(n) for n in UNITS] + [draw(n, g) for n in PAIRS for g in GAPS]
with open(os.path.join(out, "units.json"), "w") as f:  # noqa: F821
    json.dump(cells, f, indent=1)
    f.write("\n")
