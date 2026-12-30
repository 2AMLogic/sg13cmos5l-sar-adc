#!/usr/bin/env python3
"""Run DR-0004's tone and opposite-step regression with this CDAC's sampling devices."""
import argparse
import gzip
import hashlib
import json
import pathlib

import grade
import make_testbench as mt

SS = mt.SS
sampling = mt._load("sampling_grade", SS.HERE / "grade.py")


def front_end(side, kind, source, rs, units, previous):
    # DR-0004's read/reset switches join all bottom plates. Preserve each
    # input switch's drawn width and junctions with those plates on one net.
    i, bp, top = f"in_{side}", f"bp_{side}", f"top_{side}"
    lines = [f"Rs_{side} {source} {i} {rs}"]
    lines += mt.booster(side, i, "unused", "ck", "ckb", False)
    for el, size in mt.L.ELEMENTS:
        drain, gate, _, bulk = mt.in_switch(side, el)
        lines.append(mt.mos(f"in_{side}_{el}", drain, gate, bp, bulk, "n", mt.width(mt.W_IN, size)))
    lines += mt.booster(f"{side}c", "vcm", top, "cktop", "cktopb", True)
    return lines + [f"X{side}_arr {bp} {top} cap_cmomi {SS.UNIT} m={units}",
                    f"Sprev_{side} {bp} {previous} rst 0 swid", f"Srst_{side} {top} vcm rst 0 swid",
                    f"Srd_{side} {bp} vcm rd 0 swid"]


def bench(name):
    if name == "tone":
        return SS.bench_tone("boot", 200, 614, front_end=front_end)
    return SS.bench_settle("boot", cases=[("", 200, 614)], front_end=front_end)


def deck(name):
    lines, analysis, measures = bench(name)
    text = [f"* CDAC split sampling switches, DR-0004 {name} regression",
            ".options reltol=1e-5 abstol=1e-13 vntol=1e-7 chgtol=1e-15", *lines]
    req = SS.request(name, analysis, measures)
    req["options"]["osdi_preload"] = [f"$PDK_ROOT/ihp-sg13cmos5l/libs.tech/ngspice/osdi/{m}.osdi"
                                       for m in mt.OSDI]
    req["options"]["save_vectors"] = ["v(vddr)"]
    return "\n".join(text) + "\n", req


def generate(directory):
    directory.mkdir(exist_ok=True, parents=True)
    for name in ("tone", "step"):
        text, req = deck(name)
        (directory / f"{name}.spice").write_text(text)
        (directory / f"{name}.request.json").write_text(json.dumps(req, indent=2) + "\n")


def recovered_corners(reports, identity, names, expected):
    """Use a native retry only for a failed attempt at that exact PVT and deck."""
    primary, *retries = reports
    for report in reports:
        if report["environment"].get("netlist_sha256") != identity:
            raise ValueError("report does not identify the generated sampling deck")
    rows = list(primary["corners"])
    notes = []
    for retry in retries:
        replaced = set()
        for row in retry["corners"]:
            corner = row["corner_id"]
            matches = [i for i, prior in enumerate(rows) if prior["corner_id"] == corner]
            if len(matches) != 1 or corner in replaced or expected.get(corner) != grade.pvt(row):
                raise ValueError(f"unexpected or duplicate sampling retry at {corner}")
            index = matches[0]
            prior = rows[index]
            _, fault = grade.corner_values(prior, names)
            if not fault or grade.pvt(prior) != grade.pvt(row):
                raise ValueError(f"retry must match a failed sampling attempt at {corner}")
            diagnostics = ", ".join(d["code"] for d in prior.get("diagnostics", []))
            notes.append(f"{corner} originally {prior['status']} ({diagnostics or fault}), "
                         f"retry {row['status']}.")
            rows[index] = row
            replaced.add(corner)
    return rows, notes


def results(directory):
    print("# Isolated-well input sampling regression\n")
    for name in ("tone", "step"):
        if name == "step":
            print()
        with gzip.open(directory / f"{name}.report.json.gz", "rt") as handle:
            reports = [json.load(handle)]
        retry_path = directory / f"{name}.retries.json.gz"
        if retry_path.exists():
            with gzip.open(retry_path, "rt") as handle:
                reports.extend(json.load(handle))
        text, req = deck(name)
        identity = hashlib.sha256(text.encode()).hexdigest()
        names = {m["name"] for m in req["measurements"]}
        expected = grade.expected_points(req["corners"])
        rows, notes = recovered_corners(reports, identity, names, expected)
        bad, good = [], []
        for where, row in grade.distinct_corners(rows, expected, name, bad):
            values, fault = grade.corner_values(row, names)
            if fault:
                bad.append(f"{where}: {fault}")
            elif name == "tone":
                tone = sampling.tone_of(values)
                good.append((where, tone["sfdr"], tone["thd"]))
            else:
                errors = []
                for polarity, stimulus in SS.SETTLE_INPUTS.items():
                    step, ref = (values[f"_{polarity}_{suffix}"] for suffix in ("step", "ref"))
                    if ref * stimulus >= 0:
                        bad.append(f"{where}: {polarity} settled readout has the wrong sign")
                        break
                    errors.append(abs((step - ref) * SS.VREF / ref))
                else:
                    good.append((where, max(errors) * 1e3))
        print(f"## {name}\n")
        print(f"Deck SHA-256 `{identity}`. Complete points {len(good)}/{len(expected)}.\n")
        for why in notes + bad:
            print(f"- {why}")
        passing = []
        if good and name == "tone":
            passing = [s >= -sampling.ALLOC_DB and t <= sampling.ALLOC_DB for _, s, t in good]
            worst_sfdr, worst_thd = min(good, key=lambda r: r[1]), max(good, key=lambda r: r[2])
            print(f"Minimum SFDR {worst_sfdr[1]:.3f} dBc at {worst_sfdr[0]}. "
                  f"Maximum THD {worst_thd[2]:.3f} dB at {worst_thd[0]}. "
                  f"{sum(passing)}/{len(good)} meet the {abs(sampling.ALLOC_DB):.2f} dB allocation.")
        elif good:
            passing = [v <= sampling.TOL * 1e3 for _, v in good]
            where, error = max(good, key=lambda r: r[1])
            print(f"Worst step error {error:.6f} mV at {where}. "
                  f"{sum(passing)}/{len(good)} are within 0.25 LSB ({sampling.TOL*1e3:.6f} mV).")
        for row, ok in zip(good, passing):
            if not ok:
                print("- Outside allocation", *row)



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "grade"))
    parser.add_argument("directory", type=pathlib.Path)
    args = parser.parse_args()
    (generate if args.command == "generate" else results)(args.directory)
