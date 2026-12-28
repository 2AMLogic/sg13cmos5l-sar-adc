"""Electrostatic extraction of the drawn unit capacitors (finite differences).

    python layout/cap-units/extract.py            # needs klayout, numpy, scipy, pyamg
    python layout/cap-units/extract.py --self-test

Metals and vias are read from the GDS and extruded on the stack below; Laplace's
equation is solved on a graded tensor grid with each net held at 0 or 1 V.

Assumptions (none is measured on this process):
  * heights and thicknesses: PDK klayout/tech/d25/sg13cmos5l_beol.lyd25;
  * one dielectric, EPS_R = 4.1, everywhere (the PDK states no permittivity);
    every capacitance scales in proportion to it;
  * the substrate is an ideal ground plane at z = 0;
  * no TopMetal1, fill or neighbouring device; side and top walls carry no flux.

Writes layout/cap-units/extracted.json. Every row is solved afresh by default.
`--resume` (to finish an interrupted run) reuses a saved row only if its
`inputs_sha256`, over the GDS and this source file, still matches.
"""

import argparse
import hashlib
import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
EPS0 = 8.8541878128e-3  # fF/um
EPS_R = 4.1
METALS = {8: (1.04, 1.46), 10: (2.00, 2.49), 30: (3.03, 3.52), 50: (4.06, 4.55)}
VIAS = {19: (1.46, 2.00), 29: (2.49, 3.03), 49: (3.52, 4.06)}
MARGIN = 3.0  # um of dielectric beyond the metal on each side
Z_TOP = 10.0
CONVERGENCE = ("cmomi_mid_m14_double", "cmomf_mid_m14")


def read_boxes(path):
    """Return ([(x0, x1, y0, y1, z0, z1, layer)], {"PLUS": box, "MINUS": box}) in um."""
    import klayout.db as db

    layout = db.Layout()
    layout.read(str(path))
    top, dbu = layout.top_cell(), layout.dbu
    boxes, pins = [], []
    for layer, (z0, z1) in {**METALS, **VIAS}.items():
        index = layout.find_layer(layer, 0)
        if index is None:
            continue
        region = db.Region(top.begin_shapes_rec(index)).merged()
        for piece in region.decompose_trapezoids_to_region().each():
            if not piece.is_box():
                raise ValueError(f"{path}: non-rectangular metal on layer {layer}")
            b = piece.bbox()
            boxes.append((b.left * dbu, b.right * dbu, b.bottom * dbu, b.top * dbu, z0, z1, layer))
    for layer, (z0, z1) in METALS.items():
        index = layout.find_layer(layer, 2)
        if index is None:
            continue
        for shape in top.shapes(index).each():
            if not shape.is_text():
                b = shape.bbox()
                pins.append((layer, b.center().x * dbu, b.center().y * dbu, z0, z1))
    if len(pins) != 2:
        raise ValueError(f"{path}: expected 2 pins, found {len(pins)}")
    # PLUS is the pin on the higher metal ("same" feed), else the left one.
    pins.sort(key=lambda p: (-p[0], p[1]))
    named = {name: (x, y, (z0 + z1) / 2) for name, (_, x, y, z0, z1) in zip(("PLUS", "MINUS"), pins)}
    return boxes, named


def axis(edges, lo, hi, step, outer_lo, outer_hi):
    """Grid coordinates: every edge, <= step inside [lo, hi], geometric outside."""
    points = sorted({round(v, 6) for v in edges} | {lo, hi})
    out = []
    for a, b in zip(points, points[1:]):
        n = max(1, int(np.ceil((b - a) / step - 1e-9)))
        out.extend(a + (b - a) * i / n for i in range(n))
    out.append(points[-1])
    for end, sign in ((outer_lo, -1), (outer_hi, 1)):
        x, d = (out[0] if sign < 0 else out[-1]), step
        while (end - x) * sign > 1e-9:
            d = min(d * 1.4, 0.6)
            x = end if (end - x) * sign <= d * 1.3 else x + sign * d
            out.append(x)
        out.sort()
    return np.array(out)


def label_nodes(boxes, x, y, z):
    """Node array holding the net number (1..n) of each conductor node, else 0."""
    parent = list(range(len(boxes)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, a in enumerate(boxes):
        for j in range(i):
            b = boxes[j]
            gaps = [max(a[k] - b[k + 1], b[k] - a[k + 1]) for k in (0, 2, 4)]
            # Share volume or a face: all gaps <= 0 and at most one is exactly 0.
            if max(gaps) <= 1e-6 and sum(g > -1e-6 for g in gaps) <= 1:
                parent[find(i)] = find(j)
    nets = {r: n + 1 for n, r in enumerate(sorted({find(i) for i in range(len(boxes))}))}
    nodes = np.zeros((len(x), len(y), len(z)), dtype=np.int16)
    for i, box in enumerate(boxes):
        window = tuple(
            slice(np.searchsorted(c, box[2 * k] - 1e-6), np.searchsorted(c, box[2 * k + 1] + 1e-6))
            for k, c in enumerate((x, y, z)))
        nodes[window] = nets[find(i)]
    return nodes, len(nets)


def solve(nodes, x, y, z, drive):
    """Capacitance matrix in fF among nets `drive`; z = z[0] is the ground plane.

    Returns C with C[i, j] = charge on net i per volt on net j (Maxwell form).
    """
    import pyamg
    import scipy.sparse as sp

    nodes = nodes.copy()
    nodes[:, :, 0] = -1  # substrate
    shape = nodes.shape
    steps = [np.diff(c) for c in (x, y, z)]
    duals = [np.concatenate(([d[0] / 2], (d[:-1] + d[1:]) / 2, [d[-1] / 2])) for d in steps]
    index = np.arange(nodes.size).reshape(shape)
    rows, cols, vals = [], [], []
    for k in range(3):
        area = np.multiply.outer(*[duals[m] for m in range(3) if m != k])
        area = np.expand_dims(area, k)
        inv = steps[k].reshape([-1 if m == k else 1 for m in range(3)])
        g = (EPS0 * EPS_R * area / inv).ravel()
        a = [slice(None)] * 3
        b = [slice(None)] * 3
        a[k], b[k] = slice(0, -1), slice(1, None)
        rows.append(index[tuple(a)].ravel())
        cols.append(index[tuple(b)].ravel())
        vals.append(g)
    i, j, g = (np.concatenate(v) for v in (rows, cols, vals))
    w = sp.coo_matrix((-g, (i, j)), shape=(nodes.size,) * 2)
    w = (w + w.T).tocsr()
    lap = sp.diags(-np.asarray(w.sum(axis=1)).ravel()) + w
    lap = lap.tocsr()
    flat = nodes.ravel()
    free = np.flatnonzero(flat == 0)
    fixed = np.flatnonzero(flat != 0)
    top = lap[free]
    a_ff = top[:, free].tocsr()
    a_fc = top[:, fixed]
    amg = pyamg.smoothed_aggregation_solver(a_ff, max_coarse=500)
    result = np.zeros((len(drive), len(drive)))
    for col, net in enumerate(drive):
        v = (flat == net).astype(float)
        residuals = []
        v[free] = amg.solve(-a_fc @ v[fixed], tol=1e-10, accel="cg", residuals=residuals)
        if residuals[-1] > 1e-6 * residuals[0]:
            raise RuntimeError("field solve did not converge")
        charge = lap @ v
        for row, other in enumerate(drive):
            result[row, col] = charge[flat == other].sum()
    return result


def extract(path, h):
    boxes, pins = read_boxes(path)
    lo = [min(b[k] for b in boxes) for k in (0, 2)]
    hi = [max(b[k + 1] for b in boxes) for k in (0, 2)]
    x, y = (axis([b[2 * k + e] for b in boxes for e in (0, 1)], lo[k] - 0.3, hi[k] + 0.3, h,
                 lo[k] - MARGIN, hi[k] + MARGIN) for k in (0, 1))
    zlo, zhi = min(b[4] for b in boxes), max(b[5] for b in boxes)
    z = axis([b[e] for b in boxes for e in (4, 5)], zlo - 0.2, zhi + 0.2, 1.6 * h, 0.0, Z_TOP)
    nodes, count = label_nodes(boxes, x, y, z)
    nets = {}
    for name, point in pins.items():
        at = tuple(int(np.argmin(abs(c - v))) for c, v in zip((x, y, z), point))
        nets[name] = int(nodes[at])
    if 0 in nets.values() or nets["PLUS"] == nets["MINUS"] or count != 2:
        raise ValueError(f"{path}: expected two separate nets, got {count}, pins {nets}")
    c = solve(nodes, x, y, z, [nets["PLUS"], nets["MINUS"]])
    c_pm = -(c[0, 1] + c[1, 0]) / 2
    return {"c_pm_ff": c_pm, "c_plus_sub_ff": c[0, 0] - c_pm, "c_minus_sub_ff": c[1, 1] - c_pm,
            "h_um": h, "unknowns": int((nodes == 0).sum())}


def inputs_sha256(gds):
    """Digest of everything a row depends on: the layout and this solver."""
    parts = [hashlib.sha256(p.read_bytes()).digest() for p in (gds, pathlib.Path(__file__))]
    return hashlib.sha256(b"".join(parts)).hexdigest()


def reusable(rows):
    """Saved rows indexed by what must match for one to stand in for a solve."""
    return {(r["name"], r["h_um"], r.get("inputs_sha256")): r for r in rows}


def self_test():
    """Two full-width plates over ground: exact parallel-plate answers."""
    x = y = np.linspace(0, 2, 11)
    z = np.linspace(0, 3, 31)
    nodes = np.zeros((11, 11, 31), dtype=np.int16)
    nodes[:, :, 10] = 1  # z = 1
    nodes[:, :, 15] = 2  # z = 1.5
    c = solve(nodes, x, y, z, [1, 2])
    plate = EPS0 * EPS_R * 4.0
    np.testing.assert_allclose(-c[0, 1], plate / 0.5, rtol=1e-6)
    np.testing.assert_allclose(c[0, 0] + c[0, 1], plate / 1.0, rtol=1e-6)
    print("self-test passed: parallel plates match eps*A/d")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--resume", action="store_true",
                        help="reuse saved rows whose inputs are unchanged")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    cases = json.loads((HERE / "gds/units.json").read_text())
    target = HERE / "extracted.json"
    out = {"eps_r_assumed": EPS_R, "method": "finite-difference Laplace, see extract.py", "rows": []}
    saved = {}
    if args.resume and target.exists():
        saved = reusable(json.loads(target.read_text())["rows"])
    units = sorted((c for c in cases if c["gap_um"] is None), key=lambda c: c["top"] not in CONVERGENCE)
    for case in units:
        name, gds = case["top"], HERE / "gds" / case["gds"]
        digest = inputs_sha256(gds)
        # Grid study on the two candidates; one coarser grid elsewhere, whose
        # bias the study measures (same gap resolution, 3 intervals).
        steps = (0.10, 0.07, 0.05, 0.04) if name in CONVERGENCE else (0.07,)
        for h in steps:
            row = saved.get((name, h, digest))
            if row is None:
                row = dict(name=name, **extract(gds, h), inputs_sha256=digest)
                print(name, h, f"Cpm={row['c_pm_ff']:.3f} Cp={row['c_plus_sub_ff']:.3f} "
                      f"Cm={row['c_minus_sub_ff']:.3f} fF  n={row['unknowns']}", flush=True)
            out["rows"].append(row)
            target.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
