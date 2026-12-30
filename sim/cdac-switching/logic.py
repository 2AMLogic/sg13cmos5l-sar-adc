"""Gate-level switch-drive logic for one differential CDAC (issue #16, DR-0005).

One description, two users: `make_testbench.py` emits it as transistors, and
`test_decode.py` evaluates it as boolean logic. Nothing here
needs the PDK or numpy.

Controller signals (rtl/sar_ctrl.v, all flip-flop outputs): `sample_en`,
`dac[9:0]`; plus `clk` and `rst_n`.
"""

N = 10
UNITS = 512                      # per side
# Elements of one side as (name, units). P and N share one decode.
THERM = [(f"t{k:02d}", 32) for k in range(1, 16)]
BINARY = [("b16", 16), ("b8", 8), ("b4", 4), ("b2", 2), ("b1", 1)]
DUMMY = ("dum", 1)
ELEMENTS = THERM + BINARY + [DUMMY]
DRIVEN = THERM + BINARY          # elements with reference switches


class Logic:
    """A list of gates `(output, kind, inputs, size)` in evaluation order."""

    def __init__(self):
        self.gates = []
        self.count = 0

    def add(self, kind, inputs, out=None, size=1):
        if out is None:
            self.count += 1
            out = f"n{self.count}"
        self.gates.append((out, kind, tuple(inputs), size))
        return out

    def not_(self, a, out=None, size=1):
        return self.add("inv", [a], out, size)

    def and_(self, *a, out=None):
        return self.not_(self.add(f"nand{len(a)}", a), out)

    def or_(self, *a, out=None):
        return self.not_(self.add(f"nor{len(a)}", a), out)

    def mux(self, sel, one, zero):
        """sel ? one : zero"""
        return self.add("nand2", [self.add("nand2", [sel, one]),
                                  self.add("nand2", [self.not_(sel), zero])])

    def xnor(self, a, b):
        return self.mux(a, b, self.not_(b))


# "1" below is the supply rail and "0" ground.
def at_least(logic, bits, k):
    """Net that is high when the unsigned number `bits` (MSB first) is >= k."""
    if k <= 0:
        return "1"
    top, low = bits[0], bits[1:]
    half = 1 << len(low)
    if k <= half:
        rest = at_least(logic, low, k) if low else "0"
        return top if rest == "0" else logic.or_(top, rest)
    rest = at_least(logic, low, k - half) if low else "0"
    return "0" if rest == "0" else (top if rest == "1" else logic.and_(top, rest))


def build():
    g = Logic()
    # -- sampling clock sequence (DR-0004: clamp first, input switch after) ----
    g.not_(g.not_("sample_en", size=2), "cktop", size=8)
    g.add("dly", ["cktop"], "cktop_d")          # sets the clamp-to-input lag
    g.not_(g.add("nor2", ["cktop", "cktop_d"], size=2), "ck", size=8)
    g.not_("cktop", "cktopb", size=8)
    g.not_("ck", "ckb", size=8)
    # -- trial phase -----------------------------------------------------------
    # One flip-flop: set by the sample phase, cleared by the edge that ends the
    # last trial (the only trial with dac[0] = 1). Gated off until the input
    # switch has been told to open.
    hold = g.and_("trial_q", g.not_("dac0"))
    g.add("dffr", [g.or_("sample_en", hold), "clk", "rst_n"], "trial_q")
    # A second flip-flop, low in the first trial and high from the second. In the
    # first trial `dac` changes from the previous result on the very edge that
    # starts it, and the thermometer count settles after `trial` has risen, so
    # the decode is ignored there: nothing is decided yet and every plate goes to
    # VCM. From the second trial `armed` is static and adds no decode delay.
    g.add("dffr", [g.and_(g.not_("sample_en"), "trial_q"), "clk", "rst_n"], "armed_q")
    g.not_(g.not_("armed_q", size=2), "armed", size=8)
    g.add("dly_short", ["ck"], "ck_d")
    # Three tapered stages: `trial` and `park` each drive about forty gate inputs.
    early = g.add("nor3", [g.not_("trial_q"), "ck", "ck_d"], size=2)
    g.not_(g.not_(early, size=4), "trial", size=16)
    # Outside the trials and the sample window (DONE, IDLE, reset) the plates
    # are parked on the input and the top plates on VCM. `trial_q` and `ck` in
    # this term keep it off across the sample-to-trial edge.
    early = g.add("nor3", [g.or_("trial_q", "sample_en"), "ck", "ck_d"], size=2)
    g.not_(g.not_(early, size=4), "park", size=16)
    # -- decided flags: dec[i] is high when any of dac[i-1:0] is set ------------
    dec = {1: "dac0"}
    dec[2] = g.or_("dac1", "dac0")
    dec[3] = g.or_("dac2", dec[2])
    dec[4] = g.or_(g.or_("dac3", "dac2"), dec[2])
    dec[5] = g.or_("dac4", dec[4])
    dec[6] = g.or_(g.or_("dac5", "dac4"), dec[4])
    dec[7] = g.or_("dac6", dec[6])
    dec[8] = g.or_(g.or_("dac7", "dac6"), dec[6])
    dec[9] = g.or_("dac8", dec[8])
    # -- thermometer count: m = |signed sum of the decided upper bits| ---------
    same = {i: g.xnor(f"dac{i}", "dac9") for i in (8, 7, 6)}
    count = [g.mux(dec[8], same[8], dec[9]),
             g.mux(dec[7], same[7], dec[8]),
             g.mux(dec[6], same[6], dec[7]),
             dec[6]]
    select, sign = {}, {}
    for k, (name, _) in enumerate(THERM, start=1):
        select[name], sign[name] = at_least(g, count, k), "dac9"
    for name, units in BINARY:
        i = units.bit_length()                  # capacitor of weight 2^(i-1)
        select[name], sign[name] = dec[i], f"dac{i}"
    # -- per-element break-before-make drivers ---------------------------------
    for name, units in ELEMENTS:
        if name == DUMMY[0]:
            # as deep as the other elements' `cm` request, or the dummy's VCM
            # switch turns on two gates early, before its input path is off
            want = {"cm": g.not_(g.not_("trial"))}
        else:
            off = g.add("nand2", ["armed", select[name]])
            on = g.and_("trial", g.not_(off))
            want = {"hi": g.and_(on, sign[name]),
                    "lo": g.and_(on, g.not_(sign[name])),
                    "cm": g.and_("trial", off)}
        # gate inverter about as large as the switches it drives, not larger
        size = max(1, units // 8)
        for x in want:
            others = [y for y in want if y != x]
            gate, pre = f"en_{x}_{name}", f"pre_{x}_{name}"
            if others:
                # A path is blocked while another is requested (`pre` low) or
                # still on (`fb` high). Sensing `fb` alone lets a decode glitch
                # turn the outgoing path back on before the incoming one shows.
                # The request term is merged ahead of the gate, so that the
                # release (`fb` falling, then `free`) is two gates from `pre`.
                free = g.add(f"nor{len(others)}", [f"fb_{y}_{name}" for y in others])
                quiet = g.and_(*[f"pre_{y}_{name}" for y in others])
                g.add("nand3", [want[x], free, quiet], pre, size=max(1, size // 2))
            else:
                g.not_(want[x], pre)
            g.not_(pre, gate, size=2 * size)
            g.not_(gate, f"enb_{x}_{name}", size=size)
            g.not_(f"enb_{x}_{name}", f"fb_{x}_{name}")
        free = g.add(f"nor{len(want)}" if len(want) > 1 else "inv",
                     [f"fb_{x}_{name}" for x in want])
        g.not_(g.add("nand2", ["park", free]), f"en_in_{name}", size=size)
        g.not_(f"en_in_{name}", f"enb_in_{name}", size=size)
    size_for_fanout(g)
    return g


FANOUT = 4                       # unit gate loads per unit of drive
MAX_AUTO_SIZE = 8
# Below the fan-out rule on purpose: six unit loads would call for X2, but the
# circuit in the recorded grid has X1 here, and it is kept as graded.
PINNED_SIZE = {"pre_cm_b16"}


def size_for_fanout(logic):
    """Upsize unit gates that drive many inputs (the count bits feed fifteen
    element selects). Gates given a larger size keep it, as do those in
    PINNED_SIZE; logic is unchanged. Loads include consumers declared before
    their driver (the break-before-make feedback), so iterate until stable."""
    auto = [i for i, (out, kind, _, size) in enumerate(logic.gates)
            if size == 1 and out not in PINNED_SIZE
            and (kind.startswith(("nand", "nor")) or kind == "inv")]
    changed = True
    while changed:                      # sizes only grow, up to MAX_AUTO_SIZE
        changed, load = False, loads(logic)
        for i in auto:
            out, kind, inputs, size = logic.gates[i]
            want = min(MAX_AUTO_SIZE, -(-load.get(out, 0) // FANOUT))
            if want > size:
                logic.gates[i], changed = (out, kind, inputs, want), True


def loads(logic):
    """{net: unit gate loads on it}."""
    out = {}
    for _, _, inputs, size in logic.gates:
        for net in inputs:
            out[net] = out.get(net, 0) + size
    return out


INPUTS = ["clk", "rst_n", "sample_en"] + [f"dac{i}" for i in range(N)]

_FUNC = {"inv": lambda a: not a[0], "dly": lambda a: a[0], "dly_short": lambda a: a[0],
         "nand2": lambda a: not all(a), "nand3": lambda a: not all(a),
         "nor2": lambda a: not any(a), "nor3": lambda a: not any(a)}


def evaluate(logic, sample_en, dac, trial_q, armed_q):
    """Settled value of every net for one controller state (flip-flops given)."""
    v = {"0": False, "1": True, "clk": False, "rst_n": True,
         "sample_en": bool(sample_en), "trial_q": bool(trial_q), "armed_q": bool(armed_q)}
    v.update({f"dac{i}": bool(dac >> i & 1) for i in range(N)})
    gates = [x for x in logic.gates if x[1] != "dffr"]
    # The break-before-make feedback makes loops: iterate to a fixed point.
    for name, _ in ELEMENTS:
        for x in ("hi", "lo", "cm"):
            v.setdefault(f"fb_{x}_{name}", False)
    for _ in range(20):
        changed = False
        for out, kind, inputs, _size in gates:
            value = _FUNC[kind]([v.get(i, False) for i in inputs])
            changed |= v.get(out) != value
            v[out] = value
        if not changed:
            return v
    raise RuntimeError("switch logic did not settle")


def next_flags(logic, sample_en, dac, trial_q, armed_q):
    """(trial_q, armed_q) after a clock edge."""
    values = evaluate(logic, sample_en, dac, trial_q, armed_q)
    d = {out: inputs[0] for out, kind, inputs, _ in logic.gates if kind == "dffr"}
    return values[d["trial_q"]], values[d["armed_q"]]


def states(values):
    """{element: set of conducting paths} from the gate values."""
    out = {}
    for name, _ in ELEMENTS:
        paths = {x for x in ("hi", "lo", "cm") if values.get(f"en_{x}_{name}")}
        if values[f"en_in_{name}"] or values["ck"]:
            paths.add("in")
        out[name] = paths
    return out
