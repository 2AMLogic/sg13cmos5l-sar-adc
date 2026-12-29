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
  debug probes under `sim/cdac-switching/records/`. **No PVT grid record
  exists.**

## Decision (proposed)

Circuit: `sim/cdac-switching/logic.py` (gates) and `make_testbench.py`
(transistors and sizes), generated into `sim/cdac-switching/testbench/`.

### Switches

| Path to a bottom plate | Device | Total width per side (um), split by element units |
|---|---|---|
| input, sampling | bootstrapped NMOS (DR-0004 booster, one per side) | 40 |
| input, outside trials and sample window | transmission gate | 4 NMOS, 8 PMOS |
| `VCM` | NMOS | 400 |
| `VREFP` | PMOS | 300 |
| `VREFN` | NMOS | 120 |

The `VCM`, `VREFP` and `VREFN` widths were 200, 40 and 20 um in the first
version of this record, which missed by 2.65 LSB at `tt`, 1.2 V.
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
of the gate changes. `trial` and `park` each drive about forty gate inputs, so
each is followed by a two-inverter tapered buffer. That argument is logical; the waveform check of it is in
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
falls one delay cell later (DR-0004: clamp first). The cells are two inverter
stages at 0.25 um (`ck`) and 0.13 um (delayed `ck`); they were six and four
stages at 0.5 um. Driver inverters are sized from `units // 8` (they were
`units // 4`, larger than the switches they drove).

## Sizing probes: small residuals at 1.2 V, clear misses at 1.08 V

Debug probes, **not a grid record**: one conversion with a full-scale input,
ideal references, the first five trials, checker sources removed, `tt` and `ss`
at -40 and 27 C, 1.08 and 1.2 V, on the batch fleet. The
[archived results](../../sim/cdac-switching/records/20261229-sizing-probes/probes.txt)
and [reproduction commands](../../sim/cdac-switching/records/20261229-sizing-probes/reproduce.md)
use `reltol=1e-3` and no `rshunt`. The reference is the same node 0.10 ns
before the next DAC update. For the chosen sizing (`v2`), the table gives the worst
residual over the first five trials in LSB at the DR-0002 strobe (3.125 ns)
and the error-budget strobe (3.5 ns).

| Point | 3.125 ns | 3.5 ns |
|---|---|---|
| `tt` 1.2 V, -40 and 27 C | 0.03 | below probe resolution |
| `ss` 1.2 V, -40 and 27 C | 0.04 | below probe resolution |
| `tt` 1.08 V, 27 C | 0.58 | 0.02 |
| `tt` 1.08 V, -40 C | 11.9 | 4.9 |
| `ss` 1.08 V, -40 C | 48 | 38 |
| `ss` 1.08 V, 27 C | no result (operating point failed) | no result |

Small residuals near the 0.1 LSB band are sensitive to the numerical setup.
[Reruns with production solver settings](../../sim/cdac-switching/records/20261229-sizing-probe-reruns/record.md)
showed the same pattern at the tested 1.2 V points and the cold `ss`, 1.08 V
point. Settling against the slow reference and the full set of transitions
still needs the grid.

For `v2`, the clamp-to-input lag from the gate-to-source thresholds is 0.22
to 0.33 ns (DR-0004 assumed 0.3 ns). The trial gate rises 0.90 to 1.23 ns
after the first trial clock edge. The input-off to trial-gate interval is
0.07 to 0.18 ns at the probed points.

**Cause of the low-supply miss.** The `VCM` switch is an NMOS passing 0.5 V
with its gate at `VDD`. At `mos_ss`, -40 C its resistance at one side's full
400 um is 69 ohm at 1.08 V, against 12 ohm at 1.2 V
(`records/20261229-vcm-ron/vcm_ron.txt`, `vcm_ron.py`). Widening `VCM`,
`VREFP` and `VREFN` from probe variant `v3` (200/100/40 um) to `v2`
(400/300/120 um), together with shortening the trial delay cell, improved most
cold 1.08 V trials. The worst residual at 3.125 ns stayed at 11.9 LSB (`tt`)
and 48 LSB (`ss`). A wider switch also loads its driver. This circuit is
therefore **not expected to meet the schedule at 1.08 V**; a `VCM`
switch with more gate drive (bootstrapped or boosted) is the next thing to try.
That is an inference from the probes, not a simulated result.

The DC operating point failed ("timestep too small") at some points in the
archived probes. The benches now set `rshunt=1e12` (1 pA per volt). The
[startup comparison](../../sim/cdac-switching/records/20261229-sizing-probe-reruns/record.md)
uses production tolerance at `ss`, 27 C and 1.08 V and checks the first 2 ns
of the probe and `ref0`. Full-bench convergence still needs verification.

## Drive limits

**None are established.** DR-0004's 580 ohm for source plus reference switch is
neither confirmed nor revised, no `VCM` source limit is derived, and `VCM` must
still be treated as ideal. Reference-settling error against the shared 0.25 mV
rms is not computed; DR-0003 has already given all of that allocation to
mismatch, so any reference-settling error conflicts with it. Settling to 0.1 LSB
is missed at 1.08 V with ideal sources.

## Alternatives not chosen

- **Decode `busy`, `sample_en` and `valid`** for the trial phase: can glitch
  after the sampling instant.
- **A trial output in the controller**: needs a change in the sibling and a pin
  move; the one flip-flop does without it.
- **Fixed 8/4/2/1 groups of thermometer elements**: binary-array matching.
- **Transmission gate to `VCM`**: the PMOS adds almost nothing at 0.5 V.

## Open

1. The `VCM` switch at 1.08 V: needs more gate drive (see above).
2. Run the grid: `slow`, `ref0`, `ref400`, `ref1000`, `vcm50` over 45 points.
   On 2026-12-29 the fleet launched none of the ten jobs in about 55 minutes
   (`records/20261229-grid-not-launched/`). No drive limit, settling figure
   against a slow run, or monitor result exists until it does.
3. Waveform checks of non-overlap, parked state, trial-gate glitches, the clock
   sequence over PVT, and device voltages against 1.65 V: measurements are in
   the benches. In particular, verify non-overlap at `ff`, 125 C and 1.32 V,
   which is outside the archived probe set and can reduce the already short
   input-off to trial-gate interval.
4. Device voltages: nothing is claimed. DR-0004's `VGB` risk on the bootstrapped
   devices applies to the split switches.
5. The probes and benches give `dac` bits no skew; real skew adds decode
   glitches and settling time.

## Limits of the evidence

Schematic level. Controller outputs, clock and reference sources are ideal, with
an assumed 0.25 ns clock-to-output delay. No layout parasitics, comparator
input, mismatch, noise, capacitor spread or reference decoupling.
