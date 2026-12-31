"""The switch-drive decode (issue #16), evaluated as boolean logic from the same
gate list the netlist is generated from, on ideal capacitors. No PDK.

    python3 sim/cdac-switching/test_decode.py       # needs numpy, as matching.py does
"""

import importlib.util
import pathlib
import unittest

import numpy as np

SIM = pathlib.Path(__file__).resolve().parents[1]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


mt = _load("cdac_switching_testbench", SIM / "cdac-switching" / "make_testbench.py")
L = mt.L
matching = _load("cdac_matching", SIM / "cdac" / "matching.py")
LOGIC = L.build()

# Level on one bottom plate relative to VCM, in VREF, per conducting path.
LEVEL = {"p": {"hi": 0.5, "lo": -0.5, "cm": 0.0}, "n": {"hi": -0.5, "lo": 0.5, "cm": 0.0}}


def drive(dac, depth_states=None):
    """{element: path} during the trial whose word is `dac`."""
    # only the first trial's word is 512, and `armed_q` is low in that trial
    values = L.evaluate(LOGIC, 0, dac, 1, dac != 512)
    out = {}
    for name, paths in L.states(values).items():
        assert len(paths) == 1, (dac, name, paths)
        out[name] = next(iter(paths))
    return out


def fixed_groups(dac):
    """Negative control: the upper elements switched as fixed 8/4/2/1 groups."""
    out = drive(dac)
    k = 1
    for bit, size in ((9, 8), (8, 4), (7, 2), (6, 1)):
        decided = dac & ((1 << bit) - 1) != 0
        path = ("hi" if dac >> bit & 1 else "lo") if decided else "cm"
        for _ in range(size):
            out[f"t{k:02d}"] = path
            k += 1
    return out


def threshold(paths, caps_p, caps_n):
    """Differential input, in LSB, at which the two top plates are equal."""
    total = 0.0
    for side, caps in (("p", caps_p), ("n", caps_n)):
        charge = sum(caps[n] * LEVEL[side][paths[n]] for n, _ in L.ELEMENTS) / sum(caps.values())
        total += charge if side == "p" else -charge
    return 512 * total


def unequal(seed, sigma=0.05):
    rng = np.random.default_rng(seed)
    return {n: u * (1 + sigma * rng.standard_normal() / u ** 0.5) for n, u in L.ELEMENTS}


def as_column(caps):
    return np.array([[caps[n]] for n, _ in L.ELEMENTS], float)


def mismatch_with_model(decode, seed=1):
    """Largest |decode threshold - matching.py `segmented` threshold|, LSB."""
    caps_p, caps_n = unequal(seed), unequal(seed + 100)
    worst = 0.0
    for depth in range(L.N):
        model = matching.thresholds("segmented", depth, as_column(caps_p), as_column(caps_n))
        for prefix in range(1 << depth):
            # thresholds()[prefix]: first decision in the most significant bit
            dac = (prefix << (L.N - depth)) | 1 << (L.N - 1 - depth)
            worst = max(worst, abs(threshold(decode(dac), caps_p, caps_n) - model[prefix, 0]))
    return worst


def convert(vin, decode, caps_p, caps_n):
    decided = 0
    for bit in range(L.N - 1, -1, -1):
        trial = decided | 1 << bit
        if vin > threshold(decode(trial), caps_p, caps_n):
            decided = trial
    return decided


class Decode(unittest.TestCase):
    def test_element_order_matches_the_model(self):
        self.assertEqual([u for _, u in L.ELEMENTS], list(matching.units("segmented")))

    def test_all_codes_with_ideal_elements(self):
        ideal = {n: float(u) for n, u in L.ELEMENTS}
        bad = [c for c in range(1024) if convert(c - 512 + 0.5, drive, ideal, ideal) != c]
        self.assertEqual(bad, [])

    def test_thresholds_with_unequal_elements_match_the_segmented_model(self):
        for seed in (1, 2, 3):
            self.assertLess(mismatch_with_model(drive, seed), 1e-9)

    def test_control_fixed_grouping_fails(self):
        ideal = {n: float(u) for n, u in L.ELEMENTS}
        self.assertEqual([c for c in range(1024)
                          if convert(c - 512 + 0.5, fixed_groups, ideal, ideal) != c], [])
        self.assertGreater(mismatch_with_model(fixed_groups), 0.1)


class OutsideTrials(unittest.TestCase):
    PARKED = {name: {"in"} for name, _ in L.ELEMENTS}

    def test_every_dac_value_is_parked_outside_the_trials(self):
        for sample_en, trial_q in ((0, 0), (1, 0), (1, 1)):
            for dac in range(1024):
                for armed_q in (0, 1):
                    values = L.evaluate(LOGIC, sample_en, dac, trial_q, armed_q)
                    self.assertFalse(values["trial"])
                    self.assertEqual(L.states(values), self.PARKED,
                                     (sample_en, trial_q, armed_q, dac))

    def test_first_trial_ignores_whatever_dac_holds(self):
        # `dac` still reads the previous result for a moment after the edge
        for dac in range(1024):
            values = L.evaluate(LOGIC, 0, dac, 1, 0)
            self.assertEqual(L.states(values), {n: {"cm"} for n, _ in L.ELEMENTS}, dac)

    def test_trial_flag_over_back_to_back_conversions_and_reset(self):
        for sample_cycles in (1, 4):
            q, armed, held = 0, 0, 0
            for code in (1023, 0, 512, 341, 342):
                seen, seen_armed = [], []
                trials, result = mt.trial_words(code)
                schedule = ([(1, held)] * sample_cycles + [(0, w) for w in trials]
                            + [(0, result)] * 3)          # DONE, DONE (not ready), IDLE
                for sample_en, dac in schedule:
                    seen.append(int(L.evaluate(LOGIC, sample_en, dac, q, armed)["trial"]))
                    if seen[-1]:
                        seen_armed.append(int(armed))
                    q, armed = L.next_flags(LOGIC, sample_en, dac, q, armed)
                held = result
                self.assertEqual(seen, [0] * sample_cycles + [1] * 10 + [0] * 3, code)
                self.assertEqual(seen_armed, [0] + [1] * 9, code)

    def test_no_element_ever_has_two_paths_selected(self):
        for dac in range(1024):
            for paths in L.states(L.evaluate(LOGIC, 0, dac, 1, 1)).values():
                self.assertEqual(len(paths), 1)


if __name__ == "__main__":
    unittest.main()
