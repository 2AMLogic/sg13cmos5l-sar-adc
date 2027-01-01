# Comparator requirement: bench readings of full overdrive, R5, R6 and R9

Status: proposed

Answers [issue #32](https://github.com/2AMLogic/sg13cmos5l-sar-adc/issues/32) for
the comparator's first schematic campaign
([sg13cmos5l-comparator#24](https://github.com/2AMLogic/sg13cmos5l-comparator/issues/24)).
It reads [comparator-requirement.md](comparator-requirement.md) as it stands at
`1d3a450`, still proposed, and changes no bound, fixture or status there. It is
not a decision record. Each choice below is marked **requirement** (it follows
from the proposed text or its stated basis) or **convention** (the bench's own
choice, accepted here). [The last section](#what-this-note-does-not-change)
lists what would need a decision record.

No comparator was simulated for this note. Its figures are ideal charge
conservation and the ideal series source, reproduced by
`python3 verification/check_comparator_bench.py`. They do not qualify the
loaded array (#28).

| # | Campaign reading | Answer |
|---|---|---|
| 1 | Full overdrive is `a·VREF`, held inside the rails | Confirmed as the graded history. It is a stress test, not a reachable transition |
| 2 | R5 window: start of the rising ramp to the later output crossing `VDD/2` | Confirmed. The whole-evaluation peak is a diagnostic |
| 3 | R6: next trial at 0.1 and 100 mV, 2.0 ns from the 50 % point, runs differ only in the earlier pulse | Confirmed. Added: only the 0.1 mV readings enter R8, and the step is calibrated on the run without the pulse |
| 4 | R9: reset, ±50 mV, both motions, larger graded | Confirmed, with `ΔV` the pin's own step. Corrected: a same-direction sweep is graded only inside 0.50 to 0.70 V |
| 5 | Does the drop across `R_s` count against 2.4 mV? | Yes |

`v_d` is the non-inverting pin minus the inverting pin (`vinp − vinn` in the
comparator repo). The non-inverting pin is the N-bank top plate (DR-0002), so
`v_d` > 0 decides `cmp` = 1. `c` is the pin common mode; the pins sit at
`c ± v_d/2`.

## 1. Full overdrive (R3, R6, R7)

`V_FO = min(a·VDD, 2c, 2·(VDD − c))`, with `a` = 0.851827.

- **Requirement.** "Full", unqualified, is the largest differential the array
  applies: the first trial of a full-scale input, `a·VREF`, with `VREF = VDD` at
  each supply of the grid. R3 and R6 run both signs `s` of the next trial, each
  preceded by `−s·V_FO`. R7 runs both signs of the preceding decision.
- **Convention: the rail terms.** The requirement does not say what to do when
  `c ± a·VDD/2` leaves [0, `VDD`]. Holding both pins inside the rails is
  accepted. It binds at four of the nine pairs below.
- **Convention: no load dependence.** `a` is the array before wiring and
  comparator load. Loaded with 100 fF, the array reaches only `VREF/k`:
  0.8435·`VREF` at 10.15 pF and 0.7148·`VREF` at 12 pF. `a·VREF` bounds both.
  Use the same `V_FO` at both source sizes, so that they differ in the source
  only.

| VDD (V) | c (V) | Graded `V_FO` (V) | Limited by | Pins at `V_FO` (V) | First step `a·VDD/2` (V) | Pins at the first step (V) |
|---|---|---|---|---|---|---|
| 1.08 | 0.50 | 0.9200 | array | 0.9600 / 0.0400 | 0.4600 | 0.7300 / 0.2700 |
| 1.08 | 0.60 | 0.9200 | array | 1.0600 / 0.1400 | 0.4600 | 0.8300 / 0.3700 |
| 1.08 | 0.70 | 0.7600 | VDD | 1.0800 / 0.3200 | 0.4600 | 0.9300 / 0.4700 |
| 1.20 | 0.50 | 1.0000 | 0 V | 1.0000 / 0.0000 | 0.5111 | 0.7555 / 0.2445 |
| 1.20 | 0.60 | 1.0222 | array | 1.1111 / 0.0889 | 0.5111 | 0.8555 / 0.3445 |
| 1.20 | 0.70 | 1.0000 | VDD | 1.2000 / 0.2000 | 0.5111 | 0.9555 / 0.4445 |
| 1.32 | 0.50 | 1.0000 | 0 V | 1.0000 / 0.0000 | 0.5622 | 0.7811 / 0.2189 |
| 1.32 | 0.60 | 1.1244 | array | 1.1622 / 0.0378 | 0.5622 | 0.8811 / 0.3189 |
| 1.32 | 0.70 | 1.1244 | array | 1.2622 / 0.1378 | 0.5622 | 0.9811 / 0.4189 |

At nominal conditions (1.20 V, 0.60 V) `V_FO` is 1.0222 V. At 1.08 V with
0.70 V it is 0.7600 V, set by the supply, with one pin on `VDD`. The converter
does not put its pins at 0.70 V there: at 1.08 V their common mode at the first
decision is 0.447 to 0.633 V ([target-spec.md](target-spec.md#test-conditions)).
The requirement states one 0.50 to 0.70 V range at every supply, so the pair
is graded all the same.

**`V_FO` before a near-zero trial is a stress test.** Under DR-0002, trial
`n + 1` is trial `n` moved toward zero by `a·VREF/2^n`. A trial of the other
sign can only follow a level below that step, so below `a·VREF/2`, the first
DAC step (256 of 512 units). Over the 1024 bin centres the largest such level
is 511/1024 of `a·VREF`. The largest level of all, 1023/1024, is followed by
511/1024 of the same sign. The "first step" column is that reachable bound; it
is never rail-limited on this grid.

The text says "full", so `a·VREF/2` is not graded. Nothing shows that a larger
history is the harder one, so a result at `V_FO` does not stand in for the
reachable one. Run the first step beside `V_FO` wherever a row misses, and
elsewhere if the run count allows. It gets no verdict.

## 2 and 5. R5: window, and the resistor

- **Start: the start of the rising `CLK` ramp**, 50 ps before its 50 % point.
  **Requirement**: R5 says "`CLK` rise" where R3 says "50 % of `CLK` rise", and
  what the edge itself couples is disturbance from the strobe.
- **End: the later of `dout` and `doutb` crossing `VDD/2`.** **Requirement**:
  it is the decision that R3 times. With no decision before `CLK` falls the
  window has no end and the point has no R5 verdict.
- **Reference.** Each pin's own settled voltage at the start of the ramp.
  **Convention**: "applied value" could also mean the programmed number, and
  then a setting error would be graded as disturbance.
- **Graded.** The largest `|v_pin(t) − v_pin(start)|` in the window, for each
  pin, at 0.1 mV and at 100 mV, at each source size. Each value is held to
  2.4 mV. **Requirement.**
- **Whole-evaluation peak.** The same maximum taken on to the `CLK` fall. It is
  a diagnostic: no limit applies to it. A pin that moves after the decision
  cannot change that decision, and what is left at the next one belongs to R6.
- **The resistor counts.** The reading is the pin node. With `i` the current
  the comparator drives into the source network and `Δq` its integral,
  `Δv_pin(t) = Δq(t)/C_s + i(t)·R_s`: signed, both terms at the same instant,
  and the peak is the peak of the sum. Nothing is subtracted, at either source
  size or overdrive. **Requirement**: the fixture puts `R_s` in the pin's only
  path, and the bound is stated for each pin as "a converter voltage limit, not
  a charge limit". The 25 fC comparison says where 2.4 mV came from. It does not
  say what is measured.

Check, in the fixture with the comparator and the helper removed: +10 µA into
the pin for 1 ns (10 fC).

| `C_s` | Pin peak | R5 at the pin | Charge alone | Charge-only verdict |
|---|---|---|---|---|
| 10.15 pF | 2.985 mV | fail | 0.985 mV | pass |
| 12 pF | 2.833 mV | fail | 0.833 mV | pass |

So a short spike can fail R5 with little charge left on the capacitor: 12 µA
alone is 2.4 mV. `R_s·C_s` is 2.03 and 2.40 ns, longer than the 2.0 ns decision
limit. At the end of a rectangular pulse of width `T` the resistor part is
`R_s·C_s/T` times the charge part: 20 and 24 times for 100 ps.

The campaign reports the resistive part as several times the charge part at its
first probed point. The ideal fixture allows that. No trace was supplied, and
nothing here verifies it. To show the split, record the node between `C_s` and
`R_s`: the charge part is the change of `v(pin) − v(mid)` and the resistor part
is `v(mid) − v(source)`. Report both and grade the pin.

## 3. R6: residue at the next decision

- **Sample instant.** 2.0 ns after the 50 % point of the next `CLK` rise, so
  2.05 ns after that ramp starts. **Requirement**: R3 times from that point,
  and 2.0 ns is its limit.
- **The pair.** The runs are identical except that one has no `CLK` pulse one
  period earlier. Both start with the pins at `−s·V_FO`, and the same source
  waveform moves them to the next trial between that pulse's fall and the next
  rise. **Requirement** ("with and without a preceding strobe").
- **Why the pair isolates the strobe.** A source step reaches the pin reduced
  by `C_s/(C_s + C_in)`. At nominal conditions a step meant to go from `−V_FO`
  to +0.1 mV leaves −9.87 mV on a 100 fF pin at 10.15 pF, over a hundred times
  either R8 limit. The error is the same in both runs and cancels in the
  difference.
- **What preserves the residue.** Set the pins by initial condition once,
  before the earlier pulse, and do not drive or re-centre them afterwards.
  Calibrate the source step on the run without the pulse, then reuse that
  waveform unchanged in the run with it. Calibrating the run with the pulse
  would remove what R6 measures. That run must show a fresh decision of sign
  `−s` at the earlier pulse. Its pin level at the next rise is the measurement
  and is not a qualification.
- **Subtraction.** `r(s) = v_d(with) − v_d(without)` at the sample instant,
  signed, in µV, for each sign `s` of the next trial.
- **What counts: the next trial at ±0.1 mV.** **Requirement**, from its basis:
  R8 budgets an error that moves a decision, and only a trial whose overdrive is
  comparable with the error can be moved. It is also R3's sequence. R6 is the
  `r(s)` of larger magnitude, and that magnitude enters R8. The ±100 mV readings
  are reported beside it and do not enter R8. Say so if one of them is larger.
- **Limits.** R6 has none of its own. 80 µV at 10.15 pF and 70 µV at 12 pF
  bound `|R6| + |R7| + |offset change for a 20 mV common-mode step|` at that
  source size. They are pin limits: `k` is already in them.
- **A next decision that differs between the two runs** at 0.1 mV is reported,
  not dropped. It shows that the earlier pulse moved the decision by more than
  the 0.1 mV overdrive, which is above both limits.

## 4. R9: input capacitance

- **Clock state: low.** **Requirement**, with DR-0002: the array moves the pins
  only while `CLK` is low, and is still from the strobe edge to capture.
- **Reset alone suffices.** `k` converts a pin voltage that the array sets
  while `CLK` is low. R1 to R8 state their levels at the pins in that state and
  are measured with the same `C_s`, so a change of input capacitance during
  evaluation is already inside their readings, and R5 bounds the pin movement
  it causes. The array does not move during evaluation, so there is no settled
  range to take a capacitance over.
- **History: after strobes at 160 MHz.** **Convention**: it gives the reset
  state of the running converter, not the power-up one. Put no `CLK` edge
  between the two endpoints, and read the first after the last fall's own kick
  has settled. State the time from that fall to each endpoint.
- **Endpoints.** Each pin at `c` − 50 mV and `c` + 50 mV, for `c` = 0.50, 0.60
  and 0.70 V, each read once the current into the pin has died away.
  **Convention**: the requirement gives no span. This one is the pin excursion
  of R5's 100 mV level.
- **Other pin.** Once moving the opposite way, which holds `c` and is the
  motion that enters `k`, and once the same way. **Convention**: grading both
  is the wider reading of "each pin".
- **Derivation.** `ΔQ` is the charge into the comparator pin between the
  endpoints: the integral of the current in `R_s`, less any helper current.
  Once settled it equals `C_s·(ΔV_source − ΔV_pin)`. `ΔV` is that pin's own
  change, not the source step. Dividing by the source step reads low by
  `C_s/(C_s + C_in)`: a 100 fF pin would read 99.0 fF at 10.15 pF.
- **Selection.** The largest `ΔQ/ΔV` over both pins and both motions, at each
  grid point, common mode and source size, is held to 100 fF.
- **Same-direction sweep at 0.50 and 0.70 V.** It takes the common mode to 0.45
  or 0.75 V, where no row is stated. Split it at `c`. Grade 0.50 to 0.55 V and
  0.65 to 0.70 V. Report 0.45 to 0.50 V and 0.70 to 0.75 V without a verdict;
  they bear on the 0.447 to 0.753 V gap of #28. Do not grade the whole sweep: a
  pin with 140 fF above 0.50 V and 40 fF below reads 90 fF over the whole and
  140 fF over the graded half. At 0.60 V the sweep stays inside and is graded
  whole. The opposite-direction sweep holds `c` and is graded whole at all
  three common modes.

## What this note does not change

The requirement file is untouched and stays proposed. Three points above are
answered as the text stands, though the text may not be what the converter
needs. Each is a change to the requirement and needs a decision record with
its reviews. None is made here.

- **History.** Grading at the reachable `a·VREF/2` in place of `V_FO`. The
  first-step results asked for in section 1 are the evidence such a record
  would need.
- **R5 fixture.** All of `C_s` sits behind `R_s`. DR-0003's model has 1.50 pF
  of the 10.15 pF as substrate capacitance on the top plate itself (its field
  solve finds less), where a fast spike would meet no resistor. Splitting `C_s`
  needs the extracted load (#28).
- **R6 sample instant.** The pins have no DC path, so at 2.0 ns the two runs
  differ only as far as the latch's internal state differs then, including
  when it regenerates. A reading at the start of the next ramp would show what
  that decision starts from. This is reasoning, not a result. Report that
  reading beside R6 if it is available; it is not graded.

Not asked in #32 and not answered: the reference history of R7 and the
common-mode term of R8 (sg13cmos5l-comparator #25 and #26).
