"""Largest unit-capacitor mismatch each array tolerates at 3 sigma.

    python sim/cdac/matching.py            # needs numpy; adds records/<UTC>.json

The dynamic criterion (units, tone, rms share) comes from
sim/adc-model/params.py, the error budget's inputs. matching.json is the
earlier run at 0.128 LSB and -0.5 dBFS; it is kept and not rewritten.

Switching scheme: DR-0002, Vcm-based (merged-capacitor) switching with
bottom-plate sampling (top plates clamped to VCM, the input on every bottom
plate), differential, 10 bit. The first decision uses no capacitor; each
later decision moves the bottom plate of one weight from VCM = VREF/2 to VREF
on one side and to ground on the other, so a side holds 2^9 = 512 units.

Mismatch model (ASSUMED, the PDK has none): every unit capacitor has an
independent Gaussian relative error of standard deviation sigma_u, so a weight
of m units has sigma_u / sqrt(m). The two sides are independent. No gradient,
no switch or reference error, no comparator error. Capacitance on the top node
scales the sampled input and the DAC alike, so it does not move an
input-referred threshold.

The split-array mismatch limits set the internal-node parasitic to zero: they
are IDEAL limits. `split_nominal` gives the same circuit with the model's own
substrate shunt and no mismatch.

Pass criterion ("3 sigma"): at least 99.73 % of converters meet the bound at
EVERY code. DNL and INL are graded from the 1023 transition levels against their
least-squares best-fit line, as spec/target-spec.md defines them. Records before
this used the end-point line and stay as evidence; they have no "fit" key.
"""

import datetime
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adc-model"))
import params  # noqa: E402  (the error budget's inputs)

TONE_AMPLITUDE = 10 ** (params.TONE_DBFS / 20)  # of full scale
CDAC_ALLOC = params.ALLOC_DETERMINISTIC[params.CDAC_KEY]  # volts rms
BITS = 10
CODES = 1 << BITS
YIELD = 0.9973
DRAWS = 20000
SEED = 3
BINARY = (256, 128, 64, 32, 16, 8, 4, 2, 1)
THERM_BITS = 4
SEG_ELEMENT = 32
SEG_LOWER = (16, 8, 4, 2, 1)
SPLIT_UPPER = (16, 8, 4, 2, 1)
SPLIT_LOWER = (8, 4, 2, 1)
BRIDGE = 16 / 15  # units; makes the lower array's span exactly one upper unit
# Model substrate shunt per unit over unit capacitance (C_minus-sub / C_pm of the
# candidate unit, sim/mom-cap/model-table.md). The bench puts MINUS, and so the
# shunt of every lower unit, on the split array's internal node.
SHUNT_PER_UNIT = 2.940 / 16.903


def units(name):
    """Element sizes of one side, in units, dummies and bridge included."""
    if name == "binary":
        return np.array(BINARY + (1,), float)
    if name == "segmented":
        return np.array((SEG_ELEMENT,) * (2**THERM_BITS - 1) + SEG_LOWER + (1,), float)
    return np.array(SPLIT_UPPER + SPLIT_LOWER + (1, BRIDGE), float)


ARRAYS = ("binary", "segmented", "split")


def signs(depth):
    """All 2^depth decision prefixes as +1/-1, first decision in column 0."""
    if not depth:
        return np.zeros((1, 0))
    index = np.arange(1 << depth)
    return np.array([2 * ((index >> (depth - 1 - i)) & 1) - 1 for i in range(depth)],
                    float).reshape(depth, -1).T


def side_weights(name, c, cp_lower=0.0, cp_top=0.0):
    """Top-node volts per volt on each switched weight. c: (elements, draws)."""
    if name == "binary":
        return c[:9] / c.sum(axis=0)
    upper, lower = c[:5], c[5:10]
    bridge = c[10]
    cu = upper.sum(axis=0) + cp_top
    cl = lower.sum(axis=0) + cp_lower
    det = (cu + bridge) * (bridge + cl) - bridge**2
    return np.concatenate([upper * (bridge + cl) / det, lower[:4] * bridge / det])


def thresholds(name, depth, side_p, side_n, **parasitics):
    """Decision thresholds in LSB after each prefix of `depth` decisions."""
    s = signs(depth)  # (prefixes, depth)
    draws = side_p.shape[1]
    if depth == 0:
        return np.zeros((1, draws))
    if name != "segmented":
        w = side_weights(name, side_p, **parasitics) + side_weights(name, side_n, **parasitics)
        return 256.0 * (s @ w[:depth])
    total = side_p.sum(axis=0), side_n.sum(axis=0)
    cum = sum(
        np.concatenate([np.zeros((1, draws)), np.cumsum(side[:15], axis=0)]) / t
        for side, t in zip((side_p, side_n), total))
    low = side_p[15:20] / total[0] + side_n[15:20] / total[1]
    k = min(depth, THERM_BITS)
    value = (s[:, :k] @ 2.0 ** np.arange(THERM_BITS - 1, THERM_BITS - 1 - k, -1)).astype(int)
    t = np.sign(value)[:, None] * cum[np.abs(value)]
    if depth > THERM_BITS:
        t = t + s[:, THERM_BITS:] @ low[: depth - THERM_BITS]
    return 256.0 * t


def linearity(name, side_p, side_n, **parasitics):
    """Return (dnl, inl) arrays of shape (codes, draws) in LSB.

    The SAR search tree is followed exactly, so a non-monotonic array gives
    missing codes (DNL = -1) and not a re-sorted transfer curve.
    """
    draws = side_p.shape[1]
    lo = np.full((1, draws), -np.inf)
    hi = np.full((1, draws), np.inf)
    # Depth 0 is the sign decision; thresholds()[depth] follows `depth` of them.
    for depth in range(BITS):
        t = thresholds(name, depth, side_p, side_n, **parasitics)
        lo = np.stack([lo, np.maximum(lo, t)], axis=1).reshape(-1, draws)
        hi = np.stack([np.minimum(hi, t), hi], axis=1).reshape(-1, draws)
    width = np.clip(hi[1:-1] - lo[1:-1], 0, None)
    # Transition levels up to a common shift, which the fit removes.
    levels = np.concatenate([np.zeros((1, draws)), np.cumsum(width, axis=0)])
    k = np.arange(levels.shape[0]) - (levels.shape[0] - 1) / 2
    slope = k @ levels / (k @ k)  # the best-fit LSB of each draw
    inl = (levels - levels.mean(axis=0)) / slope - k[:, None]
    dnl = width / slope - 1
    return dnl, inl


def sine_inl_rms(inl, amplitude=TONE_AMPLITUDE):
    """rms INL in LSB seen by the budget's test tone, offset and gain removed."""
    levels = np.linspace(-1, 1, inl.shape[0])
    inside = np.abs(levels) < amplitude
    x = levels[inside]
    weight = 1 / np.sqrt(amplitude**2 - x**2)
    weight /= weight.sum()
    basis = np.stack([np.ones_like(x), x], axis=1) * np.sqrt(weight)[:, None]
    y = inl[inside] * np.sqrt(weight)[:, None]
    coef = np.linalg.lstsq(basis, y, rcond=None)[0]
    return np.sqrt(((y - basis @ coef) ** 2).sum(axis=0))


def statistics(name, sigma, draws=DRAWS, seed=SEED, batch=250):
    """Worst |DNL|, worst |INL| and sine INL rms of each drawn converter."""
    rng = np.random.default_rng(seed)
    m = units(name)[:, None]
    out = [[], [], []]
    for start in range(0, draws, batch):
        n = min(batch, draws - start)
        sides = [m * (1 + sigma * rng.standard_normal((m.size, n)) / np.sqrt(m)) for _ in range(2)]
        dnl, inl = linearity(name, *sides)
        out[0].append(np.abs(dnl).max(axis=0))
        out[1].append(np.abs(inl).max(axis=0))
        out[2].append(sine_inl_rms(inl))
    return [np.concatenate(v) for v in out]


BOUNDS = {  # name: (index into statistics, bound in LSB)
    "dnl_0.75": (0, 0.75),
    "inl_1.0": (1, 1.0),
    "dnl_0.5_stretch": (0, 0.5),
    # The CDAC mismatch AND reference settling allocation, less settling.
    "budget_inl_rms": (2, params.MISMATCH_ALLOWANCE / params.LSB),
}


def largest_sigma(name, draws=DRAWS):
    """Largest sigma_u per bound.

    DNL and INL are proportional to sigma_u to first order, so the 99.73 %
    quantile at a reference sigma_u is scaled to the bound, then re-evaluated
    there and corrected once. The second evaluation is the reported check.
    """
    reference = statistics(name, 0.01, draws)
    result, check = {}, {}
    for key, (index, bound) in BOUNDS.items():
        sigma = 0.01 * bound / np.quantile(reference[index], YIELD)
        q = np.quantile(statistics(name, sigma, draws)[index], YIELD)
        result[key] = float(sigma * bound / q)
        check[key] = float(sigma * bound / q / sigma - 1)
    return result, check


def split_nominal():
    """Worst |DNL| and |INL| of the split array as drawn, with zero mismatch."""
    ideal = units("split")[:, None]
    cp = SHUNT_PER_UNIT * ideal[5:10].sum()  # lower units and dummy
    dnl, inl = linearity("split", ideal, ideal, cp_lower=cp)
    return {"cp_over_c_lower": SHUNT_PER_UNIT, "max_dnl": float(np.abs(dnl).max()),
            "max_inl": float(np.abs(inl).max())}


def main():
    out = {"scheme": "DR-0002 Vcm-based switching, bottom-plate sampling", "draws": DRAWS, "seed": SEED,
           "yield": YIELD, "fit": "least-squares best-fit line through the 1023 transitions",
           "budget": {"lsb_v": params.LSB, "tone_dbfs": params.TONE_DBFS, "cdac_alloc_v": CDAC_ALLOC,
                      "settling_allowance_v": params.REFERENCE_SETTLING_ALLOWANCE,
                      "inl_rms_bound_lsb": BOUNDS["budget_inl_rms"][1]},
           "arrays": {}, "split_lower_node_parasitic": []}
    for name in ARRAYS:
        sigma, correction = largest_sigma(name)
        m = units(name)
        # 99.73 % rms INL at 1.0 % unit mismatch, DR-0003's first limit.
        at_1pct = float(np.quantile(statistics(name, 0.01)[2], YIELD))
        out["arrays"][name] = {"units_per_side": float(m.sum()), "largest_sigma_u": sigma,
                               "inl_rms_at_1pct_lsb": at_1pct,
                               "inl_rms_at_1pct_v": at_1pct * params.LSB,
                               "last_correction": correction}
        print(name, m.sum(), {k: f"{100 * v:.3f}%" for k, v in sigma.items()}, flush=True)
    out["split_nominal"] = split_nominal()
    print("split nominal", out["split_nominal"])
    # Systematic error of the split array from parasitic on its internal node.
    ideal = units("split")[:, None]
    for ratio in (0.0, 0.01, 0.02, 0.05, 0.10):
        dnl, inl = linearity("split", ideal, ideal, cp_lower=ratio * 16)
        row = {"cp_over_c_lower": ratio, "max_dnl": float(np.abs(dnl).max()),
               "max_inl": float(np.abs(inl).max())}
        out["split_lower_node_parasitic"].append(row)
        print(row)
    path = HERE / "records" / f"{datetime.datetime.now(datetime.timezone.utc):%Y%m%d-%H%M%S}.json"
    path.parent.mkdir(exist_ok=True)
    with path.open("x") as handle:  # append-only evidence
        handle.write(json.dumps(out, indent=1) + "\n")
    print(path)


if __name__ == "__main__":
    main()
