#!/usr/bin/env python3
"""Run the behavioral SAR converter: one tone record and one static ramp.

    python3 sim/adc-model/run.py                          # ideal comparator
    python3 sim/adc-model/run.py --noise-mv 0.5 --seed 3  # any impairment
    python3 sim/adc-model/run.py --record                 # append a run record

--record runs the fixed case list (not the options above) and writes a new
file under sim/adc-model/records/. Needs no PDK, ngspice or third-party package.
"""

import argparse
import datetime
import math
import platform
import random
import subprocess
import sys
from pathlib import Path

import model
import params as p

HERE = Path(__file__).resolve().parent
FAULT_BIT, FAULT_ERROR = 6, 0.05
IDEAL_LINEARITY_TOL = 1 / 64  # LSB: one ramp step
DNL_LIMIT, INL_LIMIT = 0.75, 1.0  # LSB, spec/target-spec.md bounds


def run_case(noise=0.0, offset=0.0, delay=0.0, tau=0.0, seed=1, fault=None):
    weights = model.weights_with_fault(*fault) if fault else model.NOMINAL_WEIGHTS
    ramp = model.ramp()
    out = {}
    for name, stimulus in (("tone", model.tone()), ("ramp", ramp)):
        comp = model.Comparator(noise, offset, delay, tau, seed)
        results = [model.convert(v, comp, weights) for v in stimulus]
        codes = [c for c, _ in results]
        out[name + "_codes"] = codes
        out[name + "_late"] = sum(bool(late) for _, late in results)
    out.update(model.spectrum_metrics(out["tone_codes"]))
    out.update(model.linearity(out["ramp_codes"]))
    ideal = [model.ideal_quantizer(v) for v in ramp]
    shifts = [a - b for v, a, b in zip(ramp, out["ramp_codes"], ideal)
              if abs(v) < p.VREF / 2]  # away from the clipped ends
    out["shift"] = sum(shifts) / len(shifts)
    out["changed"] = sum(a != b for a, b in zip(out["ramp_codes"], ideal))
    return out


def sfdr_seed_example(fs):
    """DR-0001's mixed-pass example with a planted −72.2 dBc third harmonic."""
    fin = fs * p.CYCLES / p.RECORD
    harmonic = 10 ** (-72.2 / 20)
    sfdr_db = []
    for seed in (1, 2, 3):
        clock = random.Random(seed)
        comparator = model.Comparator(noise=0.20e-3, seed=100 + seed)
        codes = []
        for n in range(512 + p.RECORD):
            t = n / fs + clock.gauss(0, 5e-12)
            phase = 2 * math.pi * fin * t + 0.1
            vin = p.AMPLITUDE * (math.sin(phase) + harmonic * math.sin(3 * phase))
            code, _ = model.convert(vin, comparator)
            codes.append(code)
        sfdr_db.append(model.spectrum_metrics(codes[512:])["sfdr"])
    return sfdr_db


CASES = [
    ("ideal", {}),
    ("noise 0.50 mV rms, seed 1", {"noise": 0.5e-3}),
    ("noise 0.50 mV rms, seed 2", {"noise": 0.5e-3, "seed": 2}),
    ("noise 1.00 mV rms, seed 1", {"noise": 1.0e-3}),
    ("offset +15 mV", {"offset": 15e-3}),
    ("offset -15 mV", {"offset": -15e-3}),
    ("delay 1.7 ns", {"delay": 1.7e-9}),
    ("delay 3.0 ns", {"delay": 3.0e-9}),
    ("delay 1.7 ns, tau 250 ps", {"delay": 1.7e-9, "tau": 250e-12}),
    (f"weight 2^{FAULT_BIT} +{FAULT_ERROR:.0%}", {"fault": (FAULT_BIT, FAULT_ERROR)}),
]


def checks(results):
    """(description, passed) for every claim the record makes."""
    ideal = results["ideal"]
    fault = results[CASES[-1][0]]
    noisy = results["noise 0.50 mV rms, seed 1"]
    comp = model.Comparator(noise=0.5e-3, seed=1)
    repeat = [model.convert(v, comp)[0] for v in model.ramp()]
    q = model.spectrum_metrics([model.ideal_quantizer(v) for v in model.tone()])
    return [
        ("offset +/-15 mV shifts the mean code by +/-offset/LSB within 0.05 code",
         all(abs(results[f"offset {s}15 mV"]["shift"] - float(s + "15e-3") / p.LSB) <= 0.05
             for s in "+-")),
        ("seeded noise repeats code for code, and another seed differs",
         repeat == noisy["ramp_codes"]
         and results["noise 0.50 mV rms, seed 2"]["ramp_codes"] != noisy["ramp_codes"]),
        ("a delay inside the window changes no code; one beyond it flags every conversion",
         results["delay 1.7 ns"]["changed"] == 0 and results["delay 1.7 ns"]["ramp_late"] == 0
         and results["delay 3.0 ns"]["ramp_late"] == len(model.ramp())),
        ("ideal tone and ramp codes equal the ideal quantizer exactly",
         ideal["tone_codes"] == [model.ideal_quantizer(v) for v in model.tone()]
         and ideal["changed"] == 0),
        ("ideal SNDR within 0.01 dB of the quantizer and 0.5 dB of 6.02N+1.76+dBFS",
         abs(ideal["sndr"] - q["sndr"]) <= 0.01
         and abs(q["sndr"] - (6.02 * p.BITS + 1.76 + p.TONE_DBFS)) <= 0.5),
        ("ideal |DNL| and |INL| within one ramp step (1/64 LSB), no missing codes",
         ideal["dnl"] <= IDEAL_LINEARITY_TOL and ideal["inl"] <= IDEAL_LINEARITY_TOL
         and not ideal["missing"]),
        (f"planted fault: |DNL| exceeds ideal by more than {DNL_LIMIT} LSB",
         fault["dnl"] - ideal["dnl"] > DNL_LIMIT),
        (f"planted fault: |INL| exceeds ideal by more than {INL_LIMIT} LSB",
         fault["inl"] - ideal["inl"] > INL_LIMIT),
    ]


def table(rows):
    lines = [
        "| Case | SNDR dB | ENOB | SFDR dB | max DNL | max INL | missing codes "
        "| mean code shift | late tone / ramp |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for name, r in rows:
        lines.append(
            f"| {name} | {r['sndr']:.2f} | {r['enob']:.3f} | {r['sfdr']:.2f} "
            f"| {r['dnl']:.3f} | {r['inl']:.3f} | {len(r['missing'])} "
            f"| {r['shift']:+.3f} | {r['tone_late']} / {r['ramp_late']} |"
        )
    return "\n".join(lines)


def git(*args):
    return subprocess.run(["git", *args], cwd=HERE, capture_output=True, text=True,
                          check=True).stdout.strip()


def record():
    results = {name: run_case(**kwargs) for name, kwargs in CASES}
    graded = checks(results)
    now = datetime.datetime.now(datetime.timezone.utc)
    sha = git("rev-parse", "--short", "HEAD")
    dirty = bool(git("status", "--porcelain", "--", "."))
    path = HERE / "records" / f"{now:%Y%m%d-%H%M%S}-{sha}.md"
    verdicts = "\n".join(f"- {'PASS' if ok else 'FAIL'}: {d}" for d, ok in graded)
    text = f"""# Behavioral converter run {path.stem}

- Command: `python3 sim/adc-model/run.py --record`
- Source: commit `{sha}`{" with uncommitted changes in sim/adc-model" if dirty else ""}
- Python {platform.python_version()}, standard library only; no PDK, no circuit simulation
- Sample rate: {p.FS / 1e6:.0f} MS/s; bit cycle {p.T_BIT * 1e9:.3f} ns; decision window {p.T_WINDOW * 1e9:.3f} ns
- VREF {p.VREF} V; differential full scale +/-{p.VREF} V; LSB {p.LSB * 1e3:.6f} mV
- Tone: {p.AMPLITUDE:.6f} V peak ({p.TONE_DBFS} dBFS), {p.CYCLES / p.RECORD * p.FS / 1e6:.6f} MHz, phase 0.1 rad
- FFT: {p.RECORD} points, coherent ({p.CYCLES} cycles), rectangular window, DC excluded,
  SNDR over bins 1..N/2, ENOB = (SNDR - 1.76) / 6.02, no full-scale correction
- Static: uniform ramp, 64 samples per ideal code, 32 codes past each end, code histogram
- Mean code shift: against the ideal quantizer, inputs within +/-VREF/2
- `nan`: the output never changed, so there is nothing to measure
- Linearity reference: end-point line; a missing code counts as DNL = -1
- Late decision: bit captured as 0, conversion flagged, code kept in the metrics
- Capacitor mismatch: none. The one weight error below is planted to test the graders.

{table(results.items())}

## Checks

{verdicts}
"""
    with path.open("x") as handle:
        handle.write(text)
    print(path)
    return all(ok for _, ok in graded)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--noise-mv", type=float, default=0.0, help="input-referred, rms")
    parser.add_argument("--offset-mv", type=float, default=0.0)
    parser.add_argument("--delay-ns", type=float, default=0.0, help="decision time")
    parser.add_argument("--tau-ps", type=float, default=0.0, help="regeneration constant")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    if args.record:
        return 0 if record() else 1
    result = run_case(args.noise_mv * 1e-3, args.offset_mv * 1e-3,
                      args.delay_ns * 1e-9, args.tau_ps * 1e-12, args.seed)
    print(table([("run", result)]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
