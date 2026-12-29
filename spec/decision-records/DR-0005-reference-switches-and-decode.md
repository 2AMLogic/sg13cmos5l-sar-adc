# DR-0005: CDAC reference switches, switch-drive decode and sampling clocks

- **Status**: proposed
- **Date**: 2026-12-29
- **Decided by**: Builder agent, issue #16. It is to set reference drive limits,
  so it needs an EE and a market review; it is **not ready for ratification**
  (see "Open")
- **Supersedes**: none
- **Related**: DR-0002 (schedule and switching), DR-0003 (array), DR-0004 (input
  sampling)
- **Evidence**: `sim/cdac-switching/test_decode.py` (logic, no PDK) and the
  one-corner probe `sim/cdac-switching/probe.py`. **No PVT grid has run, and
  the only file under `sim/cdac-switching/records/` is that probe.**

## Decision (proposed)

Circuit: `sim/cdac-switching/logic.py` (gates) and `make_testbench.py`
(transistors and sizes), generated into `sim/cdac-switching/testbench/`.

### Switches

| Path to a bottom plate | Device | Total width per side (um), split by element units |
|---|---|---|
| input, sampling | bootstrapped NMOS (DR-0004 booster, one per side) | 40 |
| input, outside trials and sample window | transmission gate | 4 NMOS, 8 PMOS |
| `VCM` | NMOS | 200 |
| `VREFP` | PMOS | 40 |
| `VREFN` | NMOS | 20 |

Channel length 0.13 um; drawn width at least 0.15 um, so the small elements are
relatively stronger. The `VCM` path has no PMOS: at `ss`, -40 C, 1.08 V a 10 um
PMOS at 0.5 V was 188 kohm against 3.1 kohm for the NMOS (single-point probe,
not a record).

The input switch of DR-0004 is split: one device per element, all driven by the
one booster. A lumped switch cannot be used, because it would join plates that
the trials drive apart. The top-plate clamp is DR-0004's, unchanged, with a
small NMOS to `VCM` beside it for the time outside trials and sample window.

The **dummy** has the input paths and the `VCM` switch only.

### Decode

Elements are DR-0003's: 15 of 32 units, then 16, 8, 4, 2, 1 and the dummy.
A capacitor is decided when a lower bit of `dac` is set (DR-0002). With
`x_i = XNOR(dac[i], dac[9])`, the number of thermometer elements switched is
the 4-bit number

| Bit | Value |
|---|---|
| m3 | decided(8) ? x8 : decided(9) |
| m2 | decided(7) ? x7 : decided(8) |
| m1 | decided(6) ? x6 : decided(7) |
| m0 | decided(6) |

which is the magnitude of the signed sum in `sim/cdac/matching.py`. Element k
is switched when m >= k, towards the side given by `dac[9]`; otherwise it is on
`VCM`. The lower five capacitors follow DR-0002's table directly.

`test_decode.py` evaluates the same gate list as the netlist: all 1024 codes
come back with ideal elements; with unequal elements every decision threshold
equals `matching.py`'s `segmented` model (three seeds); fixed 8/4/2/1 grouping
of the elements recovers the ideal codes but misses the thresholds.

### Trial phase

The controller has no trial output, and `busy` is a combinational decode of two
state bits. The drivers hold one flip-flop instead, on the ADC clock:

    trial_q <= sample_en | (trial_q & ~dac[0])
    trial    = trial_q & ~ck & ~ck_delayed

`dac[0]` is 1 only in the last trial, so the flag clears on the edge that enters
DONE. `ck`, the input-switch clock, masks it until the input switch has been
told to open, which also covers a sample window of several clocks (during which
`dac` still holds the last result). The flag is a register output and the mask
is one delayed copy of one signal, so at each end of the trials a single input
of the gate changes. That argument is logical; the waveform check of it is in
the grid benches and has not run. No controller change is needed.

Outside the trials every `VCM`, `VREFP` and `VREFN` switch is off. In the sample
window the plates are on the input through the bootstrapped switch; in DONE,
IDLE and reset through the transmission gate. `test_decode.py` checks this for
every `dac` value and over back-to-back conversions with one and four sample
clocks.

### Non-overlap and clock sequence

Each element's `VCM`, "high" and "low" drive can rise only after the other two
have fallen (cross-coupled gating), and its parking gate only after all three.
The input switch and the reference side are separated by delay, not by sensing:
`trial` waits for `ck` and a delayed `ck`. `cktop` follows `sample_en`; `ck`
falls one delay cell later (DR-0004: clamp first).

## Single-corner probe: the timing is not met

`probe.py`: `tt`, 27 C, 1.2 V, ideal reference and `VCM` sources, checker
sources removed, one conversion whose trial words are code 512's with a
full-scale input. Strobe `a` = 3.125 ns after the clock edge (DR-0002), `b` =
3.5 ns (`spec/error-budget.md`). **Those two documents disagree** on when the
array must have settled; this record does not resolve it.

The checked-in circuit (waveforms to 55 ns, so the first three trials):

| Quantity | Result |
|---|---|
| clamp off to input switch off (probe: clamp gate to `VCM`, input gate to input only) | 1.12 ns (DR-0004 assumed 0.3 ns) |
| clock edge to `VCM` switch gates on, first trial | 2.8 ns |
| clock edge to `VREF` switch gates on, second trial | 1.4 ns |
| error at the strobe, trial 1 / 2 / 3, strobe `a` | 0.30 / 2.65 / 0.68 LSB |
| same, strobe `b` | 0.06 / 1.04 / 0.32 LSB |

So this circuit **does not meet** DR-0002's schedule at the one corner tried,
and is recorded as a starting point, not as a solution. Its clamp-to-input lag
is also not DR-0004's 0.3 ns.

An independent run of the probe in review of the pull request (same point,
ngspice 47) gave 2.67 LSB at trial 2 and 1.11 ns of lag, but 0.03 LSB at trial 1
against 0.30 LSB above. The two are on opposite sides of the 0.1 LSB band, so
the probe does not resolve errors of that size.

A second sizing (two- and four-stage delay cells at 0.35 and 0.3 um; widths
300 / 100 / 50 um) was tried once. ngspice aborted at 15.3 ns with "timestep too
small", so it has no result and is not checked in.

## Drive limits

**None are established.** DR-0004's 580 ohm for source plus reference switch is
neither confirmed nor revised, no `VCM` source limit is derived, and `VCM` must
still be treated as ideal. Reference-settling error against the shared 0.25 mV
rms is not computed; DR-0003 has already given all of that allocation to
mismatch, so any reference-settling error conflicts with it. Settling to 0.1 LSB
was missed at the one corner tried, with ideal sources.

## Alternatives not chosen

- **Decode `busy`, `sample_en` and `valid`** for the trial phase: can glitch
  after the sampling instant.
- **A trial output in the controller**: needs a change in the sibling and a pin
  move; the one flip-flop does without it.
- **Fixed 8/4/2/1 groups of thermometer elements**: binary-array matching.
- **Transmission gate to `VCM`**: the PMOS adds almost nothing at 0.5 V.

## Open

1. Run the grid: `slow`, `ref0`, `ref400`, `ref1000`, `vcm50` over 45 points.
   The batch fleet refused launches for lack of capacity on 2026-12-29.
2. Settling: the drive path (delay cells, decode depth, gate drivers) and the
   switch sizes need work before the reference limits can be found.
3. Waveform checks of non-overlap, parked state, trial-gate glitches, the clock
   sequence over PVT, and device voltages against 1.65 V: measurements are in
   the benches, none has run.
4. Device voltages: nothing is claimed. DR-0004's `VGB` risk on the bootstrapped
   devices applies to the split switches.
5. The probe and benches give `dac` bits no skew; real skew adds decode glitches
   and settling time.

## Limits of the evidence

Schematic level. Controller outputs, clock and reference sources are ideal, with
an assumed 0.25 ns clock-to-output delay. No layout parasitics, comparator
input, mismatch, noise, capacitor spread or reference decoupling.
