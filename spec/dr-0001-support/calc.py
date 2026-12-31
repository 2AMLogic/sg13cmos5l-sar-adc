#!/usr/bin/env python3
"""Arithmetic behind spec/target-spec.md and DR-0001. Standard library only.

    python3 spec/dr-0001-support/calc.py

No capacitor density, spread or mismatch figure from any process enters here.
"""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "sim" / "adc-model"))
import params  # noqa: E402  (the error budget's allocations)
import model  # noqa: E402
from budget import comparator_pin_limits, input_referral, jitter_rms  # noqa: E402
from run import sfdr_seed_example  # noqa: E402

N = 10
CODES = 1 << N
VDD_LO, VDD, VDD_HI = 1.08, 1.20, 1.32  # VREF = VDD
FS, FS_STRETCH = 10e6, 25e6
K_B = 1.380649e-23
DBFS = -1.0  # graded stimulus amplitude
SIGNAL_RMS = CODES / 2 * 10 ** (DBFS / 20) / math.sqrt(2)  # differential LSB


def lsb(vref):
    return 2 * vref / CODES


def sndr_db(enob):
    return 6.02 * enob + 1.76


def budget_lsb(sndr):
    """rms noise + distortion allowed beyond ideal quantization."""
    return math.sqrt((SIGNAL_RMS / 10 ** (sndr / 20)) ** 2 - 1 / 12)


def sndr_of(extra_lsb):
    return 20 * math.log10(SIGNAL_RMS / math.sqrt(1 / 12 + extra_lsb**2))


def main():
    print("== Scale")
    for v in (VDD_LO, VDD, VDD_HI):
        print(f"VREF {v:.2f} V: LSB {lsb(v) * 1e3:.4f} mV")
    print(f"signal rms at {DBFS:.0f} dBFS: {SIGNAL_RMS:.1f} LSB")

    lo = lsb(VDD_LO)
    print("\n== Allowances beyond ideal quantization, and single terms, at minimum VREF, -1 dBFS")
    print("(the split between sources is sim/adc-model/params.py, not this script)")
    for name, sndr, comp, t_j, fs, sfdr, vref in (
        ("target", 56.0, 0.50e-3, 10e-12, FS, 66.0, VDD_LO),
        ("stretch", sndr_db(9.4), 0.30e-3, 5e-12, FS_STRETCH, 72.0, VDD_LO),
    ):
        lo = lsb(vref)
        total = budget_lsb(sndr)
        fin = params.CYCLES / params.RECORD * fs
        c, j = comp / lo, jitter_rms(SIGNAL_RMS, fin, t_j)
        spur = SIGNAL_RMS / 10 ** (sfdr / 20)
        print(f"{name} (VREF {vref:.2f} V): SNDR {sndr:.2f} dB -> allowed beyond ideal quantization {total:.3f} LSB = {total * lo * 1e3:.3f} mV rms")
        print(f"  comparator {comp * 1e3:.2f} mV = {c:.3f} LSB")
        print(f"  independent jitter {t_j * 1e12:.0f} ps at fin = {fin / 1e6:.6f} MHz = {j:.3f} LSB = {j * lo * 1e3:.3f} mV rms")
        print(f"  largest spur at {sfdr:.0f} dBc = {spur:.3f} LSB = {spur * lo * 1e3:.3f} mV rms")

    # Stretch remainder at its tightest point (25 MS/s, 125 C, 1.08 V, 5 ps):
    # independent terms leave the budget in power.
    nom = lsb(VDD_LO)
    fin = params.CYCLES / params.RECORD * FS_STRETCH
    signal = SIGNAL_RMS * nom
    allowed = budget_lsb(sndr_db(9.4)) * nom
    kt_c_hot = math.sqrt(2 * K_B * 398.15 / 1e-12)
    j5, j10 = (jitter_rms(signal, fin, t) for t in (5e-12, 10e-12))
    left = math.sqrt(allowed**2 - 0.30e-3**2 - j5**2 - kt_c_hot**2)
    worse = math.sqrt(nom**2 / 12 + 0.30e-3**2 + j10**2 + kt_c_hot**2)
    print(f"stretch at 25 MS/s, 1.08 V, 125 C: allowed beyond quantization {allowed * 1e3:.3f} mV rms")
    print(f"  jitter 5 ps {j5 * 1e3:.3f} mV rms, kT/C at 1 pF per side {kt_c_hot * 1e3:.3f} mV rms")
    print(f"  left for reference and distortion = {left * 1e3:.3f} mV rms")
    print(f"  with 10 ps and the noise terms alone: SNDR {20 * math.log10(signal / worse):.2f} dB")

    sfdr_db = sfdr_seed_example(FS_STRETCH)
    print("\n== Behavioral SFDR example, 25 MS/s, 5 ps rms Gaussian jitter")
    print("clock seeds 1-3, comparator seeds 101-103: " + ", ".join(f"{v:.3f} dB" for v in sfdr_db))
    print(f"mean {sum(sfdr_db) / len(sfdr_db):.3f} dB, minimum {min(sfdr_db):.3f} dB, "
          f"72 dB stretch: {'PASS' if model.sfdr_passes(sfdr_db, 72) else 'FAIL'}")

    target_offset_mv = 20
    stretch_offset_mv = 8
    comparator_offset_mv = params.COMPARATOR_OFFSET * 1e3
    other_offset_mv = target_offset_mv - comparator_offset_mv
    stretch_comparator_mv = stretch_offset_mv - other_offset_mv
    print("\n== Comparator pin limits referred to the converter input")
    for source_cap in params.COMPARATOR_SOURCE_CAPS:
        k = input_referral(source_cap)
        noise, offset, residual = comparator_pin_limits(k)
        print(f"C_s {source_cap * 1e12:.2f} pF, k = {k:.4f}")
        print(f"  noise {noise * 1e3:.2f} -> {noise * k * 1e3:.3f} mV rms, "
              f"offset {offset * 1e3:.1f} -> {offset * k * 1e3:.2f} mV, "
              f"residual {residual * 1e6:.0f} -> {residual * k * 1e6:.1f} µV")
        print(f"  including {other_offset_mv:g} mV other offset: {offset * k * 1e3 + other_offset_mv:.2f} mV")
        print(f"  {stretch_offset_mv} mV stretch with the same other offset: "
              f"{stretch_comparator_mv:g} mV comparator share, {stretch_comparator_mv / k:.2f} mV at the pins")

    kt_c = math.sqrt(2 * K_B * 398.15 / 1e-12)
    # Why the Clock row is not 20 ps: the error budget with its sampling
    # allocation replaced by kT/C and the jitter error (rss), in volts.
    lo = lsb(VDD_LO)
    jitter = jitter_rms(SIGNAL_RMS * lo, params.CYCLES / params.RECORD * FS, 20e-12)
    random = dict(params.ALLOC_RANDOM)
    random["sampling (kT/C and clock jitter)"] = math.hypot(kt_c, jitter)
    deterministic = sum(params.ALLOC_DETERMINISTIC.values())
    total = math.sqrt(lo**2 / 12 + sum(v**2 for v in random.values()) + deterministic**2)
    print("\n== Error budget with 20 ps jitter")
    print(f"jitter error {jitter * 1e3:.3f} mV rms")
    print(f"total {total * 1e3:.3f} mV rms -> SNDR {20 * math.log10(SIGNAL_RMS * lo / total):.2f} dB")

    lo = lsb(VDD_LO)
    print("\n== Comparator draft figure (1.0 mV rms) against this budget, comparator alone")
    for v in (VDD_LO, VDD, VDD_HI):
        c = 1.0e-3 / lsb(v)
        print(f"VREF {v:.2f} V: {c:.3f} LSB -> SNDR {sndr_of(c):.2f} dB (target 56.0)")
    print("\n== Comparator at 0.50 mV rms, comparator alone")
    print(f"VREF 1.08 V: SNDR {sndr_of(0.50e-3 / lo):.2f} dB")

    print("\n== Comparator window: half a bit period, at 0.1 mV overdrive bound of 2.0 ns")
    for fs in (FS, FS_STRETCH):
        for m in (13, 16):
            half = 0.5 / (m * fs)
            print(
                f"{fs / 1e6:.0f} MS/s, {m} clocks/conversion: half period {half * 1e9:.3f} ns, "
                f"left for logic {(half - 2.0e-9) * 1e9:+.3f} ns (with 1.7 ns: {(half - 1.7e-9) * 1e9:+.3f} ns)"
            )

    # Comparator pins at the first decision: every bottom plate on VCM.
    a, tol = 0.851827, 0.050  # DR-0003 transfer; VCM and input tolerances
    half = (1 + a) * tol
    print(f"\n== Comparator pin common mode: VMID +/- {half * 1e3:.1f} mV")
    for vdd in (1.08, 1.20, 1.32):
        print(f"VDD {vdd:.2f} V: {vdd / 2 - half:.3f} to {vdd / 2 + half:.3f} V")

    print("\n== Input common-mode window about VMID: (VREF - differential peak)/2")
    for v in (VDD_LO, VDD, VDD_HI):
        peak = v * 10 ** (DBFS / 20)
        print(
            f"VREF {v:.2f} V: {DBFS:.0f} dBFS peak {peak:.3f} V, window +/-{(v - peak) / 2 * 1e3:.2f} mV; "
            f"peak left with 100 mV of offset {v - 0.2:.3f} V"
        )

    print(f"\n== Offset {target_offset_mv} mV")
    for v in (VDD_LO, VDD):
        head = (1 - 10 ** (DBFS / 20)) * v
        print(
            f"VREF {v:.2f} V: {target_offset_mv * 1e-3 / lsb(v):.1f} LSB, "
            f"{target_offset_mv * 1e-3 / (2 * v):.2%} full scale, "
            f"peak headroom of a {DBFS:.0f} dBFS tone {head * 1e3:.0f} mV"
        )

    print("\n== Sampling noise floor (informative), two arrays, 125 C")
    share = 0.05 * lo  # allot kT/C 0.05 LSB rms
    c_min = 2 * K_B * 398.15 / share**2
    print(f"kT/C <= 0.05 LSB needs C_side >= {c_min * 1e15:.0f} fF")

    print("\n== Walden figure of merit at ENOB 9.0, 10 MS/s")
    for p in (1.2e-3, 0.6e-3):
        print(f"{p * 1e3:.1f} mW: {p / (2**9 * FS) * 1e15:.0f} fJ/conversion-step")


if __name__ == "__main__":
    main()
