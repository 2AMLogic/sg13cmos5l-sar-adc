#!/usr/bin/env python3
"""Check the DR-0002 switching scheme by ideal charge conservation.

    python3 verification/check_mcs_drive.py

Each side has capacitors 1, 2, ... 256 units and a 1-unit dummy (512 units).
The input is sampled on the bottom plates (P bank on VINP, N bank on VINN, top
plates on VCM). In each bit trial the switch table maps ``dac`` to bottom-plate
voltages, the floating top-plate voltages follow from the sampled charge, and
the crossed comparator decides ``cmp = VtopN > VtopP``. The binary search the
cocotb regression holds the RTL to is run on those decisions, with the input at
the centre of each of the 1024 code bins, and must return that code. Exact
rational arithmetic only: no parasitics, no settling, no switch timing.
"""

from __future__ import annotations

import sys
from fractions import Fraction

N = 10
UNITS = 1 << (N - 1)  # per side
VREFP, VREFN = Fraction(1), Fraction(0)
VCM = (VREFP + VREFN) / 2

# DR-0002 table: decision -> (P-side, N-side) bottom-plate voltage.
DRIVE = {None: (VCM, VCM), 1: (VREFP, VREFN), 0: (VREFN, VREFP)}


def bottom_plates(dac: int, drive=DRIVE) -> list[tuple[int, Fraction, Fraction]]:
    """``(units, VbotP, VbotN)`` for capacitors 1..N-1 and the dummy."""
    caps = []
    for i in range(1, N):
        decided = dac & ((1 << i) - 1) != 0
        caps.append((1 << (i - 1), *drive[dac >> i & 1 if decided else None]))
    caps.append((1, VCM, VCM))  # dummy: at VCM during every trial
    return caps


def top_plates(vinp: Fraction, vinn: Fraction, dac: int, drive=DRIVE) -> tuple[Fraction, Fraction]:
    """Floating top-plate voltages ``(VtopP, VtopN)`` during a trial.

    Sampled charge per side is ``UNITS * (VCM - Vin)`` and is conserved, so
    ``UNITS * Vtop - sum(C * Vbot)`` equals it.
    """
    caps = bottom_plates(dac, drive)
    top_p = VCM - vinp + sum(c * p for c, p, _ in caps) / UNITS
    top_n = VCM - vinn + sum(c * n for c, _, n in caps) / UNITS
    return top_p, top_n


def convert(vinp: Fraction, vinn: Fraction, drive=DRIVE) -> int:
    """The code the binary search returns for this input."""
    decided = 0
    for bit in range(N - 1, -1, -1):
        trial = decided | (1 << bit)
        top_p, top_n = top_plates(vinp, vinn, trial, drive)
        if top_n > top_p:  # cmp
            decided = trial
    return decided


def bin_centre(code: int) -> tuple[Fraction, Fraction]:
    """``(VINP, VINN)`` at the centre of ``code``; one code is VREF/512."""
    diff = (code - UNITS + Fraction(1, 2)) * (VREFP - VREFN) / UNITS
    return VCM + diff / 2, VCM - diff / 2


def mismatches(drive=DRIVE) -> list[tuple[int, int]]:
    """``(expected, converted)`` for every code that does not come back."""
    pairs = ((code, convert(*bin_centre(code), drive)) for code in range(1 << N))
    return [(code, got) for code, got in pairs if code != got]


def main() -> int:
    bad = mismatches()
    if bad:
        print(f"FAIL: {len(bad)} wrong codes, first {bad[:3]}")
        return 1
    print(f"ok: all {1 << N} codes recovered from the top-plate voltages")
    return 0


if __name__ == "__main__":
    sys.exit(main())
