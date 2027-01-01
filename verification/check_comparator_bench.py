#!/usr/bin/env python3
"""Arithmetic behind spec/comparator-requirement-interpretation.md (issues #32, #34).

    python3 verification/check_comparator_bench.py

Ideal charge conservation (DR-0002) and the ideal series source of the
comparator requirement: pin, then C_s, then R_s, then an ideal source. There is
no comparator and no simulation here. It fixes how a bench reading is formed
and is not evidence about any circuit. The R7 section adds the strobe timeline
and the arithmetic of threshold brackets, at the R3 and R4 limits where a
latch is needed.
"""

from __future__ import annotations

import math
import sys
from itertools import pairwise
from pathlib import Path

import check_mcs_drive as mcs

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sim" / "adc-model"))
import params  # noqa: E402
from budget import comparator_pin_limits, input_referral  # noqa: E402

GAIN = params.ARRAY_TRANSFER  # input to top plate, before wiring and comparator load
SUPPLIES = (1.08, 1.20, 1.32)  # VREF = VDD
COMMON_MODES = (0.50, 0.60, 0.70)
SOURCE_CAPS = (10.15e-12, 12e-12)  # C_s as the requirement's fixture states it
R_S = 200.0
R5_LIMIT = 2.4e-3  # each pin
R9_LIMIT = params.C_IN_MAX
# 1/k: the full-scale pin differential per volt of VREF once the array is loaded.
LOADED_GAINS = tuple(1 / input_referral(c) for c in params.COMPARATOR_SOURCE_CAPS)
R8_LIMITS = tuple(comparator_pin_limits(input_referral(c))[2]
                  for c in params.COMPARATOR_SOURCE_CAPS)
# A +10 uA step into the pin that lasts 1 ns. A repeated time is a step.
PULSE = ((0.0, 0.0, 1e-9, 1e-9), (0.0, 10e-6, 10e-6, 0.0))


# -- 1. Full overdrive --------------------------------------------------------

def full_overdrive(vdd, cm, gain=GAIN):
    """Graded history ``(volts, what limits it)``: full-scale first trial, inside the rails."""
    return min((gain * vdd, "array"), (2 * cm, "0 V"), (2 * (vdd - cm), "VDD"))


def first_step(vdd, gain=GAIN):
    """Bound on the differential that a trial of the other sign can follow."""
    return gain * vdd / 2


def pins(cm, diff):
    """``(inp, inn)`` for a positive differential about ``cm``."""
    return cm + diff / 2, cm - diff / 2


def trial_levels(code):
    """``VtopN - VtopP`` at each of the ten trials, in units of VREF, at a bin centre."""
    vinp, vinn = mcs.bin_centre(code)
    decided, levels = 0, []
    for bit in range(mcs.N - 1, -1, -1):
        trial = decided | (1 << bit)
        top_p, top_n = mcs.top_plates(vinp, vinn, trial)
        levels.append(top_n - top_p)
        if top_n > top_p:
            decided = trial
    return levels


def successive_trials():
    """``(n, level at trial n, level at trial n + 1)`` for all 1024 bin centres."""
    for code in range(1 << mcs.N):
        levels = trial_levels(code)
        yield from ((n, a, b) for n, (a, b) in enumerate(pairwise(levels), start=1))


def largest_before_reversal():
    """Largest ``|level|`` that a trial of the other sign follows, in units of VREF."""
    return max(abs(a) for _, a, b in successive_trials() if a * b < 0)


# -- 2 and 5. R5: the pin reading includes the resistor -----------------------

def departures(times, currents, c_s, r_s=R_S):
    """``(pin departure, its charge part)`` at each sample of a current into the pin.

    The departure is ``q / C_s + i * R_s`` with both terms at the same instant.
    ``currents`` is piecewise linear, so the charge integral is exact.
    """
    charge, out = 0.0, []
    for k, (t, i) in enumerate(zip(times, currents)):
        if k:
            charge += (t - times[k - 1]) * (i + currents[k - 1]) / 2
        out.append((charge / c_s + i * r_s, charge / c_s))
    return out


def peaks(times, currents, c_s, r_s=R_S):
    """Largest magnitude of the pin departure, and of its charge part alone."""
    samples = departures(times, currents, c_s, r_s)
    return max(abs(total) for total, _ in samples), max(abs(q) for _, q in samples)


# -- 3. R6: the pair cancels the setting error and keeps the residue ----------

def pin_after_step(start, source_step, c_s, c_in=R9_LIMIT, residue_charge=0.0):
    """Pin differential after the ideal sources step, for a linear pin capacitance."""
    return start + (source_step * c_s + residue_charge) / (c_s + c_in)


def r8_sum(r6_by_sign, r7, common_mode_term):
    """``|R6| + |R7| + |common-mode term|``; R6 is the larger of its two signed readings."""
    return max(abs(r) for r in r6_by_sign) + abs(r7) + abs(common_mode_term)


# -- 4. R9 --------------------------------------------------------------------

def pin_capacitance(c_s, source_step, pin_step):
    """Per-pin dQ/dV between settled endpoints, from the charge that crossed C_s."""
    return c_s * (source_step - pin_step) / pin_step


def same_direction_spans(cm_mv, swing_mv=50, lo_mv=500, hi_mv=700):
    """``(graded span, spans with no verdict)`` in mV when both pins move together."""
    low, high = cm_mv - swing_mv, cm_mv + swing_mv
    outside = [span for span in ((low, lo_mv), (hi_mv, high)) if span[0] < span[1]]
    return (max(low, lo_mv), min(high, hi_mv)), outside


# -- R7: reset memory (#34) -----------------------------------------------------

PERIOD = 6.25e-9
HALF = PERIOD / 2  # evaluation and reset, between 50 % points
EDGE = 100e-12  # a ramp, start to end; its 50 % point is EDGE / 2 in
R3_LIMIT = 2.0e-9  # from the 50 % point of the rise
R3_OVERDRIVE = 0.1e-3
R4_LIMIT = 250e-12
BRACKET = 4e-6  # the campaign's search resolution
LONG_RESET = 34.375e-9  # the campaign's long-reset control


def threshold_change(reference, conditioned):
    """``(L, U)`` on the magnitude of a change of 50 % point, each in a bracket.

    A bracket ``(low, high)`` holds the highest level that decides low and the
    lowest that decides high. The change lies in ``[c - b, d - a]``.
    """
    (a, b), (c, d) = reference, conditioned
    return max(0.0, c - b, a - d), max(d - a, b - c)


def r7_bounds(reference, *by_sign):
    """R7's ``(L, U)``: the larger of each bound over the signs, taken independently."""
    bounds = [threshold_change(reference, bracket) for bracket in by_sign]
    return max(low for low, _ in bounds), max(up for _, up in bounds)


def strobe_offsets():
    """Instants of the probe cycle from ``t0``, the start of the probed rising ramp."""
    mid = EDGE / 2
    return {
        "s1": -2 * PERIOD, "s1_end": -2 * PERIOD + HALF,
        "s2": -PERIOD, "s2_end": -PERIOD + HALF,
        "mid": mid, "r3": mid + R3_LIMIT, "capture": HALF,
    }


def smallest_resolved_overdrive(capture, tau=R4_LIMIT):
    """Overdrive whose output crosses ``VDD/2`` at ``capture``, from ``t0``.

    At the limits: R3 puts 0.1 mV at 2.0 ns after the 50 % point, and R4 adds
    ``tau`` per e-fold of overdrive below that.
    """
    return R3_OVERDRIVE * math.exp(-(capture - EDGE / 2 - R3_LIMIT) / tau)


def residual_after(reset, tau):
    """Fraction of a memory with time constant ``tau`` left after ``reset``."""
    return math.exp(-reset / tau)


def tau_leaving(fraction, reset=LONG_RESET):
    """Time constant that leaves ``fraction`` of a memory after ``reset``."""
    return reset / math.log(1 / fraction)


# -- Tables of the note -------------------------------------------------------

def overdrive_rows():
    rows = []
    for vdd in SUPPLIES:
        for cm in COMMON_MODES:
            graded, limit = full_overdrive(vdd, cm)
            step = first_step(vdd)
            rows.append(
                f"| {vdd:.2f} | {cm:.2f} | {graded:.4f} | {limit} "
                f"| {pins(cm, graded)[0]:.4f} / {pins(cm, graded)[1]:.4f} "
                f"| {step:.4f} | {pins(cm, step)[0]:.4f} / {pins(cm, step)[1]:.4f} |")
    return rows


def r5_rows():
    rows = []
    for c_s in SOURCE_CAPS:
        pin, charge = peaks(*PULSE, c_s)
        rows.append(
            f"| {c_s * 1e12:g} pF | {pin * 1e3:.3f} mV | {verdict(pin <= R5_LIMIT)} "
            f"| {charge * 1e3:.3f} mV | {verdict(charge <= R5_LIMIT)} |")
    return rows


def verdict(ok):
    return "pass" if ok else "fail"


# The issue's illustrative brackets, in uV: a reference and one per sign.
R7_EXAMPLE = ((0, 4), ((7, 8), (-6, -2)))


def num(value):
    """A figure as the note prints it, with the typographic minus."""
    return f"{value:g}".replace("-", "\u2212")


def bracket_text(bracket):
    return f"[{num(bracket[0])}, {num(bracket[1])}]"


def r7_rows():
    (reference, by_sign) = R7_EXAMPLE
    rows = [f"| Reference | {bracket_text(reference)} | | | |"]
    for name, bracket in zip(("After `+V_FO`", "After `\u2212V_FO`"), by_sign, strict=True):
        (a, b), (c, d) = reference, bracket
        low, up = threshold_change((a, b), (c, d))
        rows.append(f"| {name} | {bracket_text(bracket)} | [{num(c - b)}, {num(d - a)}] "
                    f"| {num(low)} | {num(up)} |")
    low, up = r7_bounds(reference, *by_sign)
    rows.append(f"| R7 | | | {num(low)} | {num(up)} |")
    return rows


def r7_figures():
    """Computed figures of the R7 section as the note's prose quotes them."""
    t = strobe_offsets()
    at_r3 = smallest_resolved_overdrive(t["r3"])
    at_capture = smallest_resolved_overdrive(t["capture"])
    tau_1pct = tau_leaving(0.01)
    return [
        f"`t0` \u2212 {-t['s1'] * 1e9:g} ns, `t0` \u2212 {-t['s2'] * 1e9:g} ns and `t0`",
        f"{-t['s1_end'] * 1e9:g} ns of reset",
        f"`t0` + {t['r3'] * 1e9:g} ns",
        f"`t0` + {t['capture'] * 1e9:g} ns",
        f"{(t['capture'] - t['r3']) * 1e9:g} ns",
        f"{at_r3 * 1e3:g} mV",
        f"{2 * at_r3 * 1e6:g} µV",
        f"{at_capture * 1e6:.1f} µV",
        f"{2 * at_capture * 1e6:.1f} µV",
        f"{LONG_RESET / HALF:g} times",
        f"{LONG_RESET / R4_LIMIT:g} time constants",
        f"about {tau_1pct * 1e9:.1f} ns, {tau_1pct / R4_LIMIT:.0f} times the limit",
        f"within {2 * BRACKET * 1e6:g} µV",
    ]


def prose_figures():
    """Computed figures as the note's prose quotes them."""
    nominal = full_overdrive(1.20, 0.60)[0]
    c_s = SOURCE_CAPS[0]
    left = pin_after_step(-nominal, nominal + 0.1e-3, c_s)
    pin_step = c_s / (c_s + R9_LIMIT)  # per volt of source step
    read_low = pin_capacitance(c_s, 1.0, pin_step) * pin_step  # divided by the source step
    return [
        f"(1.20 V, 0.60 V) `V_FO` is {nominal:.4f} V",
        f"0.70 V it is {full_overdrive(1.08, 0.70)[0]:.4f} V",
        f"{LOADED_GAINS[0]:.4f}·`VREF` at 10.15 pF and {LOADED_GAINS[1]:.4f}·`VREF` at 12 pF",
        f"is {largest_before_reversal()} of `a·VREF`",
        f"{trial_levels(1023)[0]}, is followed by {trial_levels(1023)[1]} of the same sign",
        f"{R5_LIMIT / R_S * 1e6:g} µA alone is {R5_LIMIT * 1e3:g} mV",
        f"`R_s·C_s` is {R_S * SOURCE_CAPS[0] * 1e9:.2f} and {R_S * SOURCE_CAPS[1] * 1e9:.2f} ns",
        " and ".join(f"{R_S * c / 100e-12:.0f}" for c in SOURCE_CAPS) + " times for 100 ps",
        f"leaves \u2212{-left * 1e3:.2f} mV on a {R9_LIMIT * 1e15:g} fF pin at 10.15 pF",
        f"{R8_LIMITS[0] * 1e6:.0f} µV at 10.15 pF and {R8_LIMITS[1] * 1e6:.0f} µV at 12 pF",
        f"would read {read_low * 1e15:.1f} fF at 10.15 pF",
        f"{params.C_TOP * (1 - GAIN) * 1e12:.2f} pF of the 10.15 pF",
    ]


def main() -> int:
    print("| VDD (V) | c (V) | Graded V_FO (V) | Limited by | Pins at V_FO (V) "
          "| First step (V) | Pins at the first step (V) |")
    print("\n".join(overdrive_rows()))
    print("\n| C_s | Pin peak | R5 at the pin | Charge alone | Charge-only verdict |")
    print("\n".join(r5_rows()))
    print("\n" + "\n".join(prose_figures()))
    print("\n| History | Bracket | Change `[c \u2212 b, d \u2212 a]` | `L` | `U` |")
    print("\n".join(r7_rows()))
    print("\n" + "\n".join(r7_figures()))
    for cm_mv in (500, 600, 700):
        graded, outside = same_direction_spans(cm_mv)
        print(f"same-direction sweep about {cm_mv} mV: graded {graded}, no verdict {outside}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
