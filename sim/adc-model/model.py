"""Behavioral differential SAR converter and its graders. Standard library only.

A positive comparator offset acts like a more positive input: the decision is
vin - vdac + offset + noise >= 0. A decision slower than the window is *late*:
the capture flop is assumed to read the comparator's reset state, so the bit is
taken as 0 (the trial weight is dropped), and the conversion reports the bit in
`late`. Late codes are kept in the record and counted, never discarded.
"""

import cmath
import math
import random
from dataclasses import dataclass

import params as p

NOMINAL_WEIGHTS = tuple(float(1 << i) for i in reversed(range(p.BITS)))  # MSB first
DUMMY_WEIGHT = 1.0
OVERDRIVE_REF = 0.1e-3  # overdrive at which `delay` is specified


@dataclass
class Comparator:
    noise: float = 0.0  # V rms, independent on every trial
    offset: float = 0.0  # V
    delay: float = 0.0  # s, decision time at 0.1 mV overdrive or more
    tau: float = 0.0  # s, regeneration constant; slows smaller overdrives
    seed: int = 1

    def __post_init__(self):
        self._rng = random.Random(self.seed)

    def decide(self, difference):
        """Return (decision, decision_time) for a differential input."""
        v = difference + self.offset
        if self.noise:
            v += self._rng.gauss(0.0, self.noise)
        time = self.delay
        if self.tau and abs(v) < OVERDRIVE_REF:
            time += self.tau * math.log(OVERDRIVE_REF / max(abs(v), 1e-12))
        return v >= 0.0, time


def weights_with_fault(bit, error):
    """Nominal weights with binary weight 2**bit scaled by (1 + error)."""
    w = list(NOMINAL_WEIGHTS)
    w[p.BITS - 1 - bit] *= 1.0 + error
    return tuple(w)


def convert(vin, comparator=None, weights=NOMINAL_WEIGHTS, window=p.T_WINDOW):
    """Run the bit trials, MSB first. Return (code, late bit numbers)."""
    comparator = comparator or Comparator()
    total = sum(weights) + DUMMY_WEIGHT  # charge redistribution over the array
    code, charge, late = 0, 0.0, []
    for index, weight in enumerate(weights):
        bit = p.BITS - 1 - index
        vdac = p.FULL_SCALE * (charge + weight) / total - p.VREF
        keep, time = comparator.decide(vin - vdac)
        if time > window:
            keep = False
            late.append(bit)
        if keep:
            code |= 1 << bit
            charge += weight
    return code, late


def ideal_quantizer(vin):
    return min(max(math.floor((vin + p.VREF) / p.LSB), 0), 2**p.BITS - 1)


def tone(record=p.RECORD, cycles=p.CYCLES, amplitude=p.AMPLITUDE):
    # The fixed phase keeps samples off the code edges at the zero crossings.
    return [amplitude * math.sin(2 * math.pi * cycles * n / record + 0.1) for n in range(record)]


def fft(x):
    n = len(x)
    if n == 1:
        return [complex(x[0])]
    if n % 2:
        raise ValueError("record length must be a power of two")
    even, odd = fft(x[0::2]), fft(x[1::2])
    turned = [cmath.exp(-2j * math.pi * k / n) * odd[k] for k in range(n // 2)]
    return [e + t for e, t in zip(even, turned)] + [e - t for e, t in zip(even, turned)]


def spectrum_metrics(codes, cycles=p.CYCLES):
    """Coherent record, rectangular window, one-sided, DC excluded.

    SNDR = signal bin / sum of all other bins 1..N/2; SFDR = signal bin / the
    largest other bin; ENOB = (SNDR - 1.76) / 6.02 with no full-scale correction.
    """
    n = len(codes)
    spec = fft(codes)
    power = [abs(spec[k]) ** 2 * (1 if k == n // 2 else 2) for k in range(n // 2 + 1)]
    signal = power[cycles]
    others = [power[k] for k in range(1, n // 2 + 1) if k != cycles]
    if len(set(codes)) == 1:  # stuck output: no tone to measure
        return {"sndr": math.nan, "sfdr": math.nan, "enob": math.nan}
    sndr = 10 * math.log10(signal / sum(others))
    return {
        "sndr": sndr,
        "sfdr": 10 * math.log10(signal / max(others)),
        "enob": (sndr - 1.76) / 6.02,
    }


def sfdr_passes(sfdr_db, limit_db):
    """Grade the unrounded SFDRs from independent seeded runs at one PVT point."""
    return len(sfdr_db) >= 3 and all(value >= limit_db for value in sfdr_db)


def ramp(per_code=64, overdrive=32):
    """Uniform ramp, `per_code` samples per ideal code.

    It runs `overdrive` codes past each end of the full scale, so that an offset
    cannot pass for missing codes.
    """
    n = per_code * (2**p.BITS + 2 * overdrive)
    start = -p.VREF - overdrive * p.LSB
    return [start + p.LSB * (i + 0.5) / per_code for i in range(n)]


def linearity(codes):
    """DNL and INL in LSB from a uniform-ramp code histogram.

    Reference: end-point line through the first and last transitions. A missing
    code has no hits, so DNL = -1; it is listed in `missing`. The two end codes
    have no bounded width and get no DNL.
    """
    top = 2**p.BITS - 1
    hits = [0] * (top + 1)
    for code in codes:
        hits[code] += 1
    edges, running = [], 0  # edges[k-1] = samples below transition into code k
    for k in range(top):
        running += hits[k]
        edges.append(running)
    step = (edges[-1] - edges[0]) / (top - 1)
    missing = [k for k in range(1, top) if not hits[k]]
    if not step:  # no transitions between the end codes: no reference line
        return {"dnl": math.nan, "inl": math.nan, "missing": missing}
    dnl = [hits[k] / step - 1 for k in range(1, top)]
    inl = [(edges[k - 1] - edges[0]) / step - (k - 1) for k in range(1, top + 1)]
    return {
        "dnl": max(abs(d) for d in dnl),
        "inl": max(abs(i) for i in inl),
        "missing": missing,
    }
