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


def jitter_lsb(sigma_t, fs):
    return 2 * math.pi * (fs / 2) * sigma_t * SIGNAL_RMS


def main():
    print("== Scale")
    for v in (VDD_LO, VDD, VDD_HI):
        print(f"VREF {v:.2f} V: LSB {lsb(v) * 1e3:.4f} mV")
    print(f"signal rms at {DBFS:.0f} dBFS: {SIGNAL_RMS:.1f} LSB")

    lo = lsb(VDD_LO)
    print("\n== Allowed totals and single terms, VREF = 1.08 V, -1 dBFS")
    print("(the split between sources is sim/adc-model/params.py, not this script)")
    for name, sndr, comp, t_j, fs, sfdr in (
        ("target", 56.0, 0.50e-3, 10e-12, FS, 66.0),
        ("stretch", sndr_db(9.4), 0.30e-3, 5e-12, FS_STRETCH, 72.0),
    ):
        total = budget_lsb(sndr)
        c, j = comp / lo, jitter_lsb(t_j, fs)
        spur = SIGNAL_RMS / 10 ** (sfdr / 20)
        print(f"{name}: SNDR {sndr:.2f} dB -> total {total:.3f} LSB = {total * lo * 1e3:.3f} mV rms")
        print(f"  comparator {comp * 1e3:.2f} mV = {c:.3f} LSB")
        print(f"  jitter {t_j * 1e12:.0f} ps at fin = {fs / 2e6:.1f} MHz = {j:.3f} LSB = {j * lo * 1e3:.3f} mV rms")
        print(f"  largest spur at {sfdr:.0f} dBc = {spur:.3f} LSB = {spur * lo * 1e3:.3f} mV rms")

    # Stretch remainder: independent terms leave the budget in power.
    stretch = budget_lsb(sndr_db(9.4)) * lo
    kt_c = math.sqrt(2 * K_B * 398.15 / 1e-12)
    terms = (0.30e-3, jitter_lsb(5e-12, FS_STRETCH) * lo, kt_c)
    left = math.sqrt(stretch**2 - sum(t**2 for t in terms))
    print(f"stretch: kT/C at 1 pF per side = {kt_c * 1e3:.3f} mV rms")
    print(f"  left for reference and distortion = {left * 1e3:.3f} mV rms")

    # Why the Clock row is not 20 ps: the error budget with its sampling
    # allocation replaced by kT/C and the jitter error (rss), in volts.
    jitter = jitter_lsb(20e-12, FS) * lo
    random = dict(params.ALLOC_RANDOM)
    random["sampling (kT/C and clock jitter)"] = math.hypot(kt_c, jitter)
    deterministic = sum(params.ALLOC_DETERMINISTIC.values())
    total = math.sqrt(lo**2 / 12 + sum(v**2 for v in random.values()) + deterministic**2)
    print("\n== Error budget with 20 ps jitter")
    print(f"jitter error {jitter * 1e3:.3f} mV rms")
    print(f"total {total * 1e3:.3f} mV rms -> SNDR {20 * math.log10(SIGNAL_RMS * lo / total):.2f} dB")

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

    print("\n== Offset 20 mV")
    for v in (VDD_LO, VDD):
        head = (1 - 10 ** (DBFS / 20)) * v
        print(
            f"VREF {v:.2f} V: {20e-3 / lsb(v):.1f} LSB; peak headroom of a {DBFS:.0f} dBFS tone {head * 1e3:.0f} mV"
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
