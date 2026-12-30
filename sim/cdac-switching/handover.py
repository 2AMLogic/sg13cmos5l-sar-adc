#!/usr/bin/env python3
"""The two entries to DONE that flag under 50 ohm on VCM, at one point (issue #16).

    python3 handover.py generate <dir>        # vcm50, ff, -40 C, 1.32 V
    (cd <dir> && klt sim handover.request.json --backend batch \\
        --wait-for-capacity 600 -o out)
    python3 handover.py grade <dir>/out/report.json   # or a .json.gz copy

A plate is flagged while two of its paths pass the benches' criterion. The
flagged time is the integral of that flag, so it is as fine as the time steps.
"""

import gzip
import json
import pathlib
import sys

import make_testbench as mt

L = mt.L
CONVERSIONS = (1, 3)          # codes 512 and 341
PLATES = [(s, n) for s in mt.SIDES for n, _ in L.ELEMENTS]
# (side, element): the plates whose voltage and overdrives are reported
PROBED = (("p", "b4"), ("p", "t06"))


def monitors():
    lines = [f"Bfl_{s}_{n} fl_{s}_{n} 0 V=u(v(cnt_{s}_{n})-1.5)" for s, n in PLATES]
    for s, n in PROBED:
        bp, src = f"v(bp_{s}_{n})", f"v(in_{s})"
        low = f"min({src},{bp})"
        od_in = (f"max(max(v(g_{s})-{low}, v(en_in_{n})-{low}), "
                 f"max({src},{bp})-v(enb_in_{n}))")
        od = {"in": od_in,
              "cm": f"v(g_{s}_{n}v)-min(v(vcmn),{bp})",
              "rp": f"max(v(vrefp),{bp})-v(enb_{'hi' if s == 'p' else 'lo'}_{n})",
              "rn": f"v(en_{'lo' if s == 'p' else 'hi'}_{n})-min(v(vrefn),{bp})"}
        for path, expr in od.items():
            lines.append(f"Bod_{path}_{s}_{n} od_{path}_{s}_{n} 0 V={expr}")
        # plate voltage while flagged, and a value out of range otherwise
        for tag, rest in (("lo", 9), ("hi", -9)):
            lines.append(f"Bq{tag}_{s}_{n} q{tag}_{s}_{n} 0 "
                         f"V=v(fl_{s}_{n}) > 0.5 ? {bp} : {rest}")
    return lines


def window(c):
    edges = mt.netlist("vcm50")[1]
    start = edges[c * mt.CYCLES + mt.CYCLES - 2]
    return f"FROM={start:.9g} TO={start + mt.TCLK:.9g}"


def measurements():
    meas = []
    for c in CONVERSIONS:
        wanted = [(f"time_{s}_{n}", "INTEG", f"fl_{s}_{n}") for s, n in PLATES]
        for s, n in PROBED:
            wanted += [(f"qlo_{s}_{n}", "MIN", f"qlo_{s}_{n}"), (f"qhi_{s}_{n}", "MAX", f"qhi_{s}_{n}")]
            wanted += [(f"od{p}_{s}_{n}", "MAX", f"od_{p}_{s}_{n}") for p in ("in", "cm", "rp", "rn")]
        for name, kind, vec in wanted:
            meas.append({"name": f"c{c}_{name}",
                         "spice": f".meas tran c{c}_{name} {kind} v({vec}) {window(c)}"})
    return meas


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "core.spice").write_text(mt.core())
    text, _, end = mt.netlist("vcm50")
    (directory / "handover.spice").write_text(text + "\n".join(monitors()) + "\n")
    request = mt.corner_request("handover.spice", {"ff": mt.SS.MOS["ff"]}, [-40], [1.32],
                                end, measurements())
    (directory / "handover.request.json").write_text(json.dumps(request, indent=1) + "\n")


def grade(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as handle:
        report = json.load(handle)
    corner, = report["corners"]
    v = {m["name"]: m["value"] for m in corner["measurements"]}
    text = [f"Point: vcm50, {corner['corner_id']}, status {corner['status']}, job "
            f"{corner.get('job_id') or (report['environment'].get('remote') or {}).get('job_id')}."]
    for c in CONVERSIONS:
        times = {(s, n): v[f"c{c}_time_{s}_{n}"] for s, n in PLATES}
        flagged = {k: t for k, t in times.items() if t > 0}
        text += ["", f"## Entry to DONE after code {mt.conversions()[c]}", "",
                 f"{len(flagged)} plates flagged: "
                 + ", ".join(f"{s}_{n} {t * 1e12:.1f} ps" for (s, n), t in flagged.items()) + ".", "",
                 "| Plate | Plate voltage while flagged (V) | Peak overdrive in the DONE clock: "
                 "in / cm / rp / rn (V) |", "|---|---|---|"]
        for s, n in PROBED:
            lo, hi = v[f"c{c}_qlo_{s}_{n}"], v[f"c{c}_qhi_{s}_{n}"]
            span = f"{lo:+.3f} to {hi:+.3f}" if (s, n) in flagged else "not flagged"
            peaks = " / ".join(f"{v[f'c{c}_od{p}_{s}_{n}']:.3f}" for p in ("in", "cm", "rp", "rn"))
            text.append(f"| {s}_{n} | {span} | {peaks} |")
    return "\n".join(text) + "\n"


if __name__ == "__main__":
    if sys.argv[1] == "generate":
        generate(pathlib.Path(sys.argv[2]).resolve())
    else:
        print(grade(pathlib.Path(sys.argv[2]).resolve()), end="")
