"""Write the two cells of the curated-deck DRC smoke (layout/README.md).

    uv run --no-project --with klayout python layout/smoke/make_cells.py

drc_smoke.gds      legal shapes on Activ (1/0) and Metal1 (8/0)
drc_smoke_bad.gds  negative control: a 0.05 um wide Metal1 wire
"""

from pathlib import Path

import klayout.db as kdb

HERE = Path(__file__).resolve().parent


def write(name, shapes):
    layout = kdb.Layout()
    layout.dbu = 0.001
    cell = layout.create_cell(name)
    for layer, box in shapes:
        cell.shapes(layout.layer(layer, 0)).insert(kdb.DBox(*box))
    options = kdb.SaveLayoutOptions()
    options.gds2_write_timestamps = False
    layout.write(str(HERE / f"{name}.gds"), options)


write("drc_smoke", [(1, (0.0, 0.0, 1.0, 1.0)), (8, (2.0, 0.0, 3.0, 1.0))])
write("drc_smoke_bad", [(8, (0.0, 0.0, 0.05, 1.0))])
