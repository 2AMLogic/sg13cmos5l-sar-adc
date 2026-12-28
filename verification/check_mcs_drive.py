#!/usr/bin/env python3
"""Check the DR-0002 mapping from ``dac`` to merged-capacitor switch states.

    python3 verification/check_mcs_drive.py

During a bit trial, capacitor ``i`` (i = 1..9, weight 2**(i-1) units of 512 per
side) has left VCM exactly when some ``dac`` bit below ``i`` is set, and
``dac[i]`` then says which reference each side takes. This walks the trial
words for all 1024 codes and checks, with exact integers, that the level the
capacitors make equals the threshold the controller assumes: ``trial - 512``
in units of VREF/512. The trial words are the binary search the cocotb
regression holds the RTL to. It checks arithmetic only: no parasitics, no
settling, no switch timing.
"""

from __future__ import annotations

import sys

N = 10


def switch_states(dac: int) -> list[int]:
    """Per capacitor 1..N-1: +1 decided one, -1 decided zero, 0 still at VCM."""
    return [0 if dac & ((1 << i) - 1) == 0 else (1 if dac >> i & 1 else -1)
            for i in range(1, N)]


def level(states: list[int]) -> int:
    """Differential DAC level in units of VREF/512 (VREFP=VREF, VREFN=0).

    Each switched capacitor moves one side up VREF/2 and the other down, so it
    contributes its weight 2**(i-1) out of 512, with the sign of the decision,
    times VREF.
    """
    return sum(state << (i - 1) for i, state in enumerate(states, start=1))


def mismatches() -> list[tuple[int, int, int]]:
    """``(code, bit, level)`` wherever the capacitors disagree with ``dac``."""
    bad = []
    for code in range(1 << N):
        decided = 0
        for bit in range(N - 1, -1, -1):
            trial = decided | (1 << bit)
            made = level(switch_states(trial))
            if made != trial - (1 << (N - 1)):
                bad.append((code, bit, made))
            if code >= trial:
                decided = trial
    return bad


def main() -> int:
    bad = mismatches()
    if bad:
        print(f"FAIL: {len(bad)} mismatches, first {bad[:3]}")
        return 1
    print(f"ok: {1 << N} codes, {N} trials each, capacitor level equals trial - {1 << (N - 1)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
