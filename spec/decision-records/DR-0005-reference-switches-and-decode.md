# DR-0005: CDAC reference switches, switch-drive decode and sampling clocks

- **Status**: proposed
- **Date**: 2026-12-29
- **Decided by**: Builder agent, issue #16. It is to set reference drive limits,
  so it needs an EE and a market review; it is **not ready for ratification**
  (see "Open")
- **Supersedes**: none
- **Related**: DR-0002 (schedule and switching), DR-0003 (array), DR-0004 (input
  sampling)
- **Evidence**: `sim/cdac-switching/test_decode.py` (logic, no PDK), and probe,
  overlap and ten-point records under `sim/cdac-switching/records/`; the
  current circuit's is `20261230-request-blocking-subset/`. **No 45-point
  settling grid record exists.**

## Decision (proposed)

Circuit: `sim/cdac-switching/logic.py` (gates) and `make_testbench.py`
(transistors and sizes), generated into `sim/cdac-switching/testbench/`.

### Switches

| Path to a bottom plate | Device | Total width per side (um), split by element units |
|---|---|---|
| input, sampling | bootstrapped NMOS (DR-0004 booster, one per side) | 40 |
| input, outside trials and sample window | transmission gate | 4 NMOS, 8 PMOS |
| `VCM` | NMOS, gate bootstrapped (below) | 200 |
| `VREFP` | PMOS | 300 |
| `VREFN` | NMOS | 120 |

The `VCM`, `VREFP` and `VREFN` widths were 200, 40 and 20 um in the first
version of this record, which missed by 2.65 LSB at `tt`, 1.2 V. The second
had a 400 um `VCM` switch with its gate driven by the logic, which missed at
1.08 V.
Channel length 0.13 um; drawn width at least 0.15 um, so the small elements are
relatively stronger. The `VCM` path has no PMOS: at `ss`, -40 C, 1.08 V a 10 um
PMOS at 0.5 V was 188 kohm against 3.1 kohm for the NMOS (single-point probe,
not a record).

### `VCM` gate boost

Each element's `VCM` switch has its own copy of DR-0004's booster, with `VCM`
as the booster input, so that the gate goes to `VCM` + the boost capacitor's
voltage (ideally `VCM` + `VDD`) while `en_cm` is high and to ground otherwise.
It is the arrangement of the top-plate clamp. Boost capacitor: 256 `cap_cmomi`
units per side (about 4.3 pF), split by element units, at least one unit.
Booster device widths are DR-0004's times (element `VCM` width / 25 um), at
least 0.15 um. The dummy has one too. This adds 42 boosters (nine transistors
and a capacitor each) to the two sides.

The break-before-make feedback still senses the logic drive, not the boosted
gate, which falls later than `enb_cm` rises. Only the overlap monitor, which
watches the boosted gate, can show that this is safe.

The booster draws charge from the `VCM` source (its capacitor's bottom plate
rises from ground to `VCM`) and from `VDD` (precharge). The `VCM` source limit,
when derived, has to include it.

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
    armed_q <= trial_q & ~sample_en
    trial    = trial_q & ~ck & ~ck_delayed

`dac[0]` is 1 only in the last trial, so the flag clears on the edge that enters
DONE. `ck`, the input-switch clock, masks it until the input switch has been
told to open, which also covers a sample window of several clocks (during which
`dac` still holds the last result). The flag is a register output and the mask
is one delayed copy of one signal, so at each end of the trials a single input
of the gate changes.

`armed_q` is low in the first trial and high from the second (added after the
overlap was located, below). In the first trial nothing is decided and every
plate goes to `VCM` whatever the decode says: the element selects are ANDed
with `armed_q` (buffered) at the drivers. This is needed because `dac` holds
the previous result until the edge that starts the trials, and the thermometer
count settles after `trial` has risen. `armed_q` is static in later trials, so
it adds no delay to their decode. `trial` and `park` each drive about forty gate inputs, so
each is followed by a two-inverter tapered buffer. That argument is logical; the waveform check of it is in
the benches, which have run at ten points only (below). No controller change is needed.

Outside the trials every `VCM`, `VREFP` and `VREFN` switch is off. In the sample
window the plates are on the input through the bootstrapped switch; in DONE,
IDLE and reset through the transmission gate. `test_decode.py` checks this for
every `dac` value and over back-to-back conversions with one and four sample
clocks.

### Non-overlap and clock sequence

Each element's `VCM`, "high" and "low" drive can rise only while the other two
are neither requested (first driver stage, `pre`) nor still on (`fb`), and its
parking gate only after all three. Sensing `fb` alone let a decode glitch turn
the outgoing path back on before the incoming one showed. The dummy's `VCM`
request goes through two inverters so that it is as deep as the others'.
The input switch and the reference side are separated by delay, not by sensing:
`trial` waits for `ck` and a delayed `ck`. `cktop` follows `sample_en`; `ck`
falls one delay cell later (DR-0004: clamp first). The cells are two inverter
stages at 0.25 um (`ck`) and 0.13 um (delayed `ck`); they were six and four
stages at 0.5 um. Driver inverters are sized from `units // 8` (they were
`units // 4`, larger than the switches they drove).

## Probes of the boosted circuit (before the overlap fix)

At `mos_ss`, -40 C, 1.08 V the unboosted circuit's worst residual at 3.125 ns
was 46.8 LSB. An ideal 1.5 V source on the `VCM` gates alone brought it to
0.03 LSB, and the chosen booster to 0.01 LSB or less. With 128 units of boost
capacitor per side it missed: 0.46 LSB with a 100 um switch, 2.2 LSB with
200 um
([record](../../sim/cdac-switching/records/20261229-vcm-boost-sizing/record.md)).

Over five MOS corners x -40 / 27 / 125 C x 1.08 / 1.20 / 1.32 V, the five-trial
probe's worst residual is 0.01 LSB at both 3.125 ns and 3.5 ns, with all 45
points complete
([record](../../sim/cdac-switching/records/20261229-boost-probe-grid/record.md)).
The probe has one full-scale input, the first five trials, ideal reference
sources, and compares each trial with itself just before the next DAC update.
It does not cover the other codes and trials, a slow-run reference, source
resistance, or any switching monitor.

## Earlier ten-point run (before the overlap fix)

`slow` and `ref0` (all codes and trials, ideal sources, all monitors) ran at
`ss` and `ff` x -40 / 125 C x 1.08 / 1.32 V, `tt` 27 C 1.2 V and `ss` 27 C
1.08 V ([record](../../sim/cdac-switching/records/20261229-boost-subset/record.md)).
This is ten of the 45 points.

| Result | Value |
|---|---|
| Worst error at 3.5 ns | 0.026 LSB; 10 of 10 points within 0.1 LSB |
| Worst error at 3.125 ns | **1.003 LSB**, `ss` -40 C 1.08 V, trial 1 of code 512, wrong sign; the other 9 points at most 0.046 LSB |
| rms over all points at 3.125 / 3.5 ns | 0.116 / 0.022 mV (allocation 0.25 mV, already used by DR-0003) |
| Worst-corner rms at 3.125 / 3.5 ns | 0.359 / 0.036 mV |
| Parked outside the trials; trial gate glitch-free | all 10 points |
| Clamp off to input switch off | 165 to 549 ps |
| Input path off to `VCM` switch on | 15 ps or more |
| **Two paths conducting on one plate** | **seen (monitor value 1), so non-overlap fails** |

So that circuit **did not meet** the DR-0002 strobe at every probed point or
the non-overlap requirement. The sections below give what changed.

## Sizing probes of the unboosted circuit: misses at 1.08 V

Debug probes of the previous circuit (`sizing_probe.py` variants `v1` to `v3`), **not a grid record**: one conversion with a full-scale input,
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

In the unboosted `v2` probes, the clamp-to-input lag from the gate-to-source thresholds is 0.22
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
and 48 LSB (`ss`). A wider switch also loads its driver, hence the gate boost
above.

The DC operating point failed ("timestep too small") at some points in the
archived probes. The benches now set `rshunt=1e12` (1 pA per volt). The
[startup comparison](../../sim/cdac-switching/records/20261229-sizing-probe-reruns/record.md)
uses production tolerance at `ss`, 27 C and 1.08 V and checks the first 2 ns
of the probe and `ref0`. Full-bench convergence still needs verification.

## Drive limits

**No passing source resistance is established**, so `VREFP`, `VREFN` and `VCM`
must still be treated as ideal. Neither bench has reference decoupling.

- **`ref400`** (400 ohm on each of `VREFP` and `VREFN`) fails: 111.9 LSB at
  3.125 ns with 6 wrong signs, 84.3 LSB at 3.5 ns. It is the failing
  source-resistance control; `ref1000` did not run. DR-0004's 580 ohm combined
  source plus switch is therefore **not confirmed** for a resistive reference
  without decoupling. This evidence gives no replacement figure and no split
  between source and switch.
- **`vcm50`** (50 ohm on `VCM`, ideal references) fails at both strobes: 4.15
  and 0.381 LSB, 2 wrong signs, about 0.38 LSB in every trial. The overlap
  monitor also reads 34 there, against 0 with an ideal `VCM`; whether that is
  real conduction or `VCM` moving under the 0.25 V criterion has not been
  located. **Non-overlap is shown only with ideal sources.**

Reference charge is up to 2.63 pC per conversion from `VREFP` and 2.40 pC from
`VREFN` (`ref0`). Booster loading of `VCM` is inside `vcm50` but not separated.

Residual reference-settling error against the shared 0.25 mV rms: with ideal
sources it is switch and decode settling, not source impedance, and is 0.022 mV
rms at 3.5 ns and 0.590 mV rms at 3.125 ns. With 50 ohm on `VCM` it is 0.458 mV
rms at 3.5 ns. DR-0003 has already given all 0.25 mV to mismatch, so any of
these conflicts with it, and the 3.125 ns and `vcm50` figures exceed the whole
allocation on their own.

## Alternatives not chosen

- **Decode `busy`, `sample_en` and `valid`** for the trial phase: can glitch
  after the sampling instant.
- **A trial output in the controller**: needs a change in the sibling and a pin
  move; the one flip-flop does without it.
- **Fixed 8/4/2/1 groups of thermometer elements**: binary-array matching.
- **Transmission gate to `VCM`**: the PMOS adds almost nothing at 0.5 V.
- **A wider unboosted `VCM` switch**: 400 um per side still missed by 47 LSB.
- **A boosted supply rail for the `VCM` drivers**: needs a pump or a second
  supply, and level shifters in the timing path. Not simulated.

## The overlap, located

The two-paths flag of the ten-point record had two causes in the decode and one
in the dummy, none in the boost
([record](../../sim/cdac-switching/records/20261230-overlap-located/record.md)):
a stale decode in the first trial (`t01`, `VCM` with `VREF`, after code 1023,
also with unboosted gates), a decode glitch in a later trial (`t07`), and the
dummy's `VCM` switch turning on before its input path was off. The first of
these is also the 1.0 LSB miss at `ss` -40 C 1.08 V: with the mask alone, the
worst error at 3.125 ns over the ten points is 0.213 LSB with no wrong sign
([record](../../sim/cdac-switching/records/20261230-first-trial-mask-subset/record.md)).
The sections above on probes and ten-point benches describe the circuit
**before** these changes.

## The current circuit at ten points

`slow`, `ref0`, `ref400` and `vcm50` ran at the same ten points
([record](../../sim/cdac-switching/records/20261230-request-blocking-subset/record.md));
`ref1000` did not launch.

| `ref0` (ideal sources) | Value |
|---|---|
| Two paths conducting on one plate | **none** (monitor 0 at all 10 points) |
| Parked outside the trials; trial gate glitch-free | all 10 points |
| Clamp off to input switch off | 165 to 547 ps |
| Input path off to `VCM` switch on | 46 ps or more |
| Worst error at 3.5 ns | 0.026 LSB, 10 of 10 points within 0.1 LSB, no wrong sign |
| Worst error at 3.125 ns | **3.942 LSB** (`ss` -40 C 1.08 V, trial 5 of code 341); **7 of 10** points within 0.1 LSB; 2.81 and 1.97 LSB at `ss` 1.08 V, 27 and 125 C; no wrong sign |
| rms at 3.125 / 3.5 ns, all points | 0.590 / 0.022 mV |
| rms at 3.125 / 3.5 ns, worst corner | 1.406 / 0.036 mV |

**Blocking requests costs time at 1.08 V.** With the first-trial mask alone the
worst 3.125 ns error was 0.213 LSB (9 of 10 points within 0.1 LSB), at the same
trial and code, but plates still overlapped. The added gates sit in the path
that releases an incoming switch. In trial 5 of code 341 element `t06` goes from
`VREF` to `VCM`; that this handover is the slow one is an inference. So the
circuit meets the 0.1 LSB band at the error-budget deadline at these points and
**does not meet** it at the DR-0002 strobe. Upsizing the two new gates has not
been tried.

## Open

1. **The DR-0002 strobe at 1.08 V** (above). Either the handover gets faster or
   a decision record changes the timing policy.
2. **The settling grid**: the other 35 points, and `ref1000`. Earlier attempts
   and most of 2026-12-30's were refused for fleet capacity. The waveform checks
   (parked state, trial gate, clock sequence, non-overlap) and the device
   voltages also cover ten points only.
3. **Drive limits**: find a passing reference and `VCM` source arrangement,
   probably with decoupling, and add it to the benches.
4. **The `vcm50` overlap reading**: locate it with `overlap.py`'s monitors.
5. Device voltages. The input booster's gate-to-bulk voltage reaches 2.13 V
   (DR-0004's open risk, now on the split switches). The boost added here takes
   the `VCM` switches and their boosters to 1.69 V at 1.32 V supply. Both
   exceed the assumed 1.65 V limit and have to be resolved before ratification.
6. **The settling deadline is stated twice.** DR-0002 strobes at 3.125 ns, the
   falling edge. `spec/error-budget.md` allows 0.5 ns of drive plus 3.0 ns of
   settling, 3.5 ns. Results are reported against both. Changing either needs a
   decision record.
7. Trial-gate pulses are checked, but the element drives are not checked for
   decode glitches that move charge without overlapping.
8. The probes and benches give `dac` bits no skew; real skew adds decode
   glitches and settling time.

## Limits of the evidence

Schematic level. Controller outputs, clock and reference sources are ideal, with
an assumed 0.25 ns clock-to-output delay. No layout parasitics, comparator
input, mismatch, noise, capacitor spread or reference decoupling.
