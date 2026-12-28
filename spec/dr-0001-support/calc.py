#!/usr/bin/env python3
"""Arithmetic behind spec/target-spec.md and DR-0001. Standard library only.

    python3 spec/dr-0001-support/calc.py

No capacitor density, spread or mismatch figure from any process enters here.
"""

import math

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


def rss_left(total, *terms):
    return math.sqrt(total**2 - sum(t * t for t in terms))


def main():
    print("== Scale")
    for v in (VDD_LO, VDD, VDD_HI):
        print(f"VREF {v:.2f} V: LSB {lsb(v) * 1e3:.4f} mV")
    print(f"signal rms at {DBFS:.0f} dBFS: {SIGNAL_RMS:.1f} LSB")

    lo = lsb(VDD_LO)
    print("\n== Noise and distortion budget, VREF = 1.08 V, -1 dBFS")
    for name, sndr, comp, t_j, fs, sfdr in (
        ("target", 56.0, 0.50e-3, 20e-12, FS, 66.0),
        ("stretch", sndr_db(9.4), 0.30e-3, 5e-12, FS_STRETCH, 72.0),
    ):
        total = budget_lsb(sndr)
        c, j = comp / lo, jitter_lsb(t_j, fs)
        spur = SIGNAL_RMS / 10 ** (sfdr / 20)
        left = rss_left(total, c, j, spur)
        print(f"{name}: SNDR {sndr:.2f} dB -> total {total:.3f} LSB = {total * lo * 1e3:.3f} mV rms")
        print(f"  comparator {comp * 1e3:.2f} mV = {c:.3f} LSB")
        print(f"  jitter {t_j * 1e12:.0f} ps at fin = {fs / 2e6:.1f} MHz = {j:.3f} LSB")
        print(f"  one spur at {sfdr:.0f} dBc = {spur:.3f} LSB ({(spur / total) ** 2:.0%} of the total power)")
        print(f"  left for kT/C, reference and other distortion = {left:.3f} LSB = {left * lo * 1e3:.3f} mV rms")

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

    print("\n== Offset 15 mV")
    for v in (VDD_LO, VDD):
        head = (1 - 10 ** (DBFS / 20)) * v
        print(
            f"VREF {v:.2f} V: {15e-3 / lsb(v):.1f} LSB; peak headroom of a {DBFS:.0f} dBFS tone {head * 1e3:.0f} mV"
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
