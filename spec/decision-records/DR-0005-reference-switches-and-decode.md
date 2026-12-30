# DR-0005: CDAC reference switches, switch-drive decode and sampling clocks

- **Status**: proposed
- **Date**: 2026-12-29
- **Decided by**: Builder agent, issue #16. It is to set reference drive limits,
  so it needs an EE and a market review; it is **not ready for ratification**
  (gate-to-bulk and gate-to-source voltages are over the assumed limit; see "Open")
- **Supersedes**: none
- **Related**: DR-0002 (schedule and switching), DR-0003 (array), DR-0004 (input
  sampling)
- **Evidence**: `sim/cdac-switching/test_decode.py` (logic, no PDK) and the
  records under `sim/cdac-switching/records/`. The current circuit's are the
  45-point grid `20261230-fanout-sized-grid/` and the waveform probes
  `20261230-flag-located-handover/`.

## Summary of the current circuit

Over five MOS corners x -40 / 27 / 125 C x 1.08 / 1.20 / 1.32 V, every trial of
codes 1023, 512 and 341 is within 0.1 LSB with the correct sign at **both**
3.125 ns (DR-0002) and 3.5 ns, with ideal sources (worst 0.034 LSB) and with
10 ohm on each of `VREFP` and `VREFN` and 5 ohm on `VCM` (worst 0.098 LSB).
No timing change is proposed. Device voltages over the assumed limit (gate-to-bulk,
and gate-to-source on a parking switch) remain open.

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
the benches, over the 45-point grid (below). No controller change is needed.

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

Two changes made the DR-0002 strobe at 1.08 V (they change no logic value):

- The request term of a path's first driver stage is merged ahead of its last
  gate (`nand3` of the request, "other paths off" and "other paths not
  requested"), so that an outgoing path's release is two gates from the
  incoming one's drive instead of four.
- Logic gates that had unit size are sized by fan-out (one size step per four
  unit gate loads, at most 8; `size_for_fanout`). The count bits drive 12 to 15
  gates each. The load the decode puts on the controller's `dac` outputs is
  unchanged. One exception, `PINNED_SIZE`: `pre_cm_b16` drives six unit loads,
  two of them on gates declared before it, and the rule calls for X2. The
  recorded grid has X1 there, so it is pinned to X1 as graded.

## The 45-point grid

[Record](../../sim/cdac-switching/records/20261230-fanout-sized-grid/record.md):
all five benches, 45 of 45 points each, no failed or invalid point, clocks of
6.25 ns (`slow` 12.5 ns). `ref1000` was not run; `ref400` is the failing
source-resistance control.

| Bench (ohm: each reference / `VCM`) | Worst error 3.125 / 3.5 ns (LSB) | Points within 0.1 LSB | Wrong signs | rms (mV) 3.125 / 3.5 ns | Most plates flagged |
|---|---|---|---|---|---|
| `ref0` (ideal) | 0.034 / 0.026 | 45 / 45 | 0 / 0 | 0.017 / 0.017 | 0 |
| `drive` (10 / 5) | 0.098 / 0.068 | 45 / 45 | 0 / 0 | 0.081 / 0.080 | 0 |
| `vcm50` (0 / 50) | 0.375 / 0.377 | 0 / 45 | 3 / 3 | 0.464 / 0.464 | 34 |
| `ref400` (400 / 0) | 88.5 / 66.6 | 0 / 45 | 6 / 0 | 41.5 / 31.1 | 0 |

In every bench and point the plates are parked at reset, mid sample window, DONE
and IDLE, and the trial gate makes exactly the expected pulses. The input
switch releases 157 to 548 ps **after** the top-plate clamp, on both sides
(`ref0`: 165 ps at `ff` -40 C 1.32 V to 547 ps at `ss` 125 C 1.08 V). The
grid record's 36 ps input-off to `VCM`-on gap covers `t01`, `t15` and `b1`
in the first trial of conversion 1. The local `vcm50` run at `ff`, −40 °C,
1.32 V gives **33.58 ps** on the N-side dummy at that trial, using the 0.5
crossings of its two path monitors. The follow-up probe measures all 21 plates
per side in the first trial of conversions 1 through 3 and checks that both
crossings fall inside the trial. [Direct gap measurements](../../sim/cdac-switching/records/20261230-pin-stress/graded.md#input-path-off-to-vcm-switch-on-first-trial-edge)

### What the flags under 50 ohm on `VCM` are

The local `vcm50` waveform at `ff`, −40 °C, 1.32 V shows two DONE events.

- **After code 512, conversion 2.** The monitor flags 34 plates. The input and
  `VREFN` paths on `p_b4` are flagged for at least **116.5 ps**. At one flagged
  sample the plate is −0.288 V and the overdrives are 0.290 V and 0.288 V,
  with both gates near ground. The negative plate raises the overdrive of
  the nominally off NMOS devices above the 0.25 V criterion.
- **After code 341, conversion 3.** The monitor flags nine input/`VCM`
  handovers. On `p_t06` the plate is **+0.207 V** and both path overdrives
  exceed 0.25 V at the same sample (0.664 V and 0.265 V). One flagged sample
  leaves the duration of this interval unresolved.

The settling grid reports zero flagged plates for `ref0`, `ref400` and
`drive`. [DONE handover measurements](../../sim/cdac-switching/records/20261230-pin-stress/handover.md)

### Extra switching

Five element drives make one or two pulses more than the settled logic predicts
(`t01`..`t03` to `VREF`, `b16`, `t07` to `VCM`): decode hazards where two `dac`
bits change on one edge. They move charge and then settle to the right state,
without overlap. They are not fixed, and were counted in one-point probes only.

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
needed the grid (below).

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

## Drive limits (proposed)

| Source | Proposed limit | Demonstrated |
|---|---|---|
| `VREFP`, `VREFN` | **10 ohm each**, resistive, no decoupling | 45 points, with 5 ohm on `VCM` at the same time |
| `VCM` | **5 ohm**, resistive, no decoupling | the same run |

These are passing conditions, **not maxima**. The margin to 0.1 LSB is 0.002 LSB
at the worst point. One-point probes at `ss` -40 C 1.08 V, ideal other sources:
25 ohm references give 0.270 LSB at 3.125 ns (fail) and 0.020 LSB at 3.5 ns;
5 ohm on `VCM` passes; 50 ohm on `VCM` with 1 nF passes (0.031 LSB). The 1 nF
case covers four conversions from a charged capacitor, so it does not show the
long-run droop and is **not** proposed as a limit.

**DR-0004's 580 ohm combined MSB path is revised**: it does not hold for a
resistive reference without decoupling (`ref400` fails by 88 LSB). The split
demonstrated here is 10 ohm of source plus the switches as sized. The switches
of the 256-unit MSB group measure, DC, at `mos_ss` 1.08 V, -40 / 27 / 125 C
([`msb_ron.txt`](../../sim/cdac-switching/records/20261230-fanout-sized-grid/msb_ron.txt)):
`VREFP` 19.9 / 21.3 / 22.4 ohm, `VREFN` 12.3 / 13.2 / 15.8 ohm, `VCM` (boosted,
gate 1.40 V) 14.2 / 14.1 / 15.3 ohm. Those are `mos_ss` only and at the low
supply.

Reference charge is up to 2.69 pC per conversion from `VREFP` and 2.39 pC from
`VREFN` (`ref0`). Booster loading of `VCM` is inside `drive` and `vcm50` but not
separated. Omitted: decoupling, source inductance and bandwidth, codes beyond
the three, comparator kickback, layout.

Residual settling against the shared 0.25 mV rms: 0.017 mV rms is the circuit's
own (ideal sources); with the `drive` sources it is 0.081 mV rms (worst corner
0.095), so the source contributes most of it. DR-0003 has already given all
0.25 mV to mismatch, so **any** nonzero settling term conflicts with it. That
allocation is not changed here.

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
worst error at 3.125 ns over the ten points was 0.213 LSB
([record](../../sim/cdac-switching/records/20261230-first-trial-mask-subset/record.md)).
The sections above on probes and earlier ten-point benches describe the circuit
**before** these changes.

With request blocking added, `ref0` had no overlap at ten points but missed
3.125 ns by up to 3.942 LSB at `ss` 1.08 V (trial 5 of code 341,
[record](../../sim/cdac-switching/records/20261230-request-blocking-subset/record.md)).
The release-path and fan-out changes above removed that miss.

## Open

1. **Device voltages.** Gate-to-bulk reaches 2.130 V on the split input switches
   and on the input booster (DR-0004's open risk), and 1.693 V on the `VCM`
   switches and boosters. Both exceed the assumed 1.65 V |VGB| limit. The
   candidate `drive` condition reaches 1.675 V on `cm_n_b1` at `ff`, −40 °C,
   1.32 V in the follow-up probe.
   **|VGS| also exceeds the 1.65 V process limit.** On the parking PMOS
   `XMpkp_p_b4` the gate (`enb_in_b4`) reaches 1.44003 V with the source at
   −0.27027 V, giving **1.71030 V** at 96.24085 ns (`vcm50`, `ff`, −40 °C,
   1.32 V). A 50 ps maximum timestep also gives **1.69790 V**. The direct
   measurement supersedes the previous 1.608 V bound, which assumed the
   gate stayed within the supply rails. The archived 1.533 V maximum covers
   the input and booster devices measured in that sweep. The follow-up
   reports list the six locally measured points and the missing corners.
   [Direct-pin stress record](../../sim/cdac-switching/records/20261230-pin-stress/record.md)
2. **Drive limits** need the EE and market review, and a decision on whether an
   off-chip reference with decoupling is to be specified instead of 10 ohm.
3. **The settling deadline is stated twice.** DR-0002 strobes at 3.125 ns;
   `spec/error-budget.md` allows 3.5 ns. The circuit passes both.
4. The allocation conflict with DR-0003 (above).
5. Decode hazards (above) are not removed, and `dac` bits have no skew in the
   benches; real skew adds hazards and settling time.

## Limits of the evidence

Schematic level. Controller outputs, clock and reference sources are ideal, with
an assumed 0.25 ns clock-to-output delay. No layout parasitics, comparator
input, mismatch, noise, capacitor spread or reference decoupling.
