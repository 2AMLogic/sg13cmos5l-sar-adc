# Comparator requirement: bench readings of full overdrive, R5 to R7 and R9

Status: proposed

Answers [issue #32](https://github.com/2AMLogic/sg13cmos5l-sar-adc/issues/32) and
[issue #34](https://github.com/2AMLogic/sg13cmos5l-sar-adc/issues/34) for the
comparator's first schematic campaigns
([sg13cmos5l-comparator#24](https://github.com/2AMLogic/sg13cmos5l-comparator/issues/24),
[#25](https://github.com/2AMLogic/sg13cmos5l-comparator/issues/25)). It reads
[comparator-requirement.md](comparator-requirement.md) as it stands at
`1d3a450`, still proposed, and changes no bound, fixture or status there. It is
not a decision record. Each choice below is marked **requirement** (it follows
from the proposed text or its stated basis) or **convention** (the bench's own
choice, accepted here). [The last section](#what-this-note-does-not-change)
lists what would need a decision record.

No comparator was simulated for this note. Run
`python3 verification/check_comparator_bench.py` to reproduce the ideal charge
and source calculations, threshold brackets and illustrative output crossing
estimates. These figures do not qualify the loaded array (#28).

| # | Campaign reading (#32) | Answer |
|---|---|---|
| 1 | Full overdrive is `a·VREF`, held inside the rails | Confirmed as the graded history. It is a stress test, not a reachable transition |
| 2 | R5 window: start of the rising ramp to the later output crossing `VDD/2` | Confirmed. The whole-evaluation peak is a diagnostic |
| 3 | R6: next trial at 0.1 and 100 mV, 2.0 ns from the 50 % point, runs differ only in the earlier pulse | Confirmed. Added: only the 0.1 mV readings enter R8, and the step is calibrated on the run without the pulse |
| 4 | R9: reset, ±50 mV, both motions, larger graded | Confirmed, with `ΔV` the pin's own step. Corrected: a same-direction sweep is graded only inside 0.50 to 0.70 V |
| 5 | Does the drop across `R_s` count against 2.4 mV? | Yes |

| # | Campaign reading (#34) | Answer |
|---|---|---|
| 1 | R7 reference without the pulse one period earlier | One reference at `−V_FO` serves both signs. Trim the sources separately for each history |
| 2 | Initialising at `−V_FO` makes the negative decision repeat the output | Confirmed. Check the latch nodes for reset and re-evaluation |
| 3 | R7 threshold at the measured pin differential at `t0` | Confirmed. R6 counts the residue once |
| 4 | R7 capture at the start of the falling ramp | Confirmed. Check for fresh evaluation and matching latch and output polarities. R3 times a flip through `VDD/2` |
| 5 | R7 includes a shift that persists through long reset | Confirmed. The 34.375 ns control is diagnostic. Only the disturbed-reset control gates R7 |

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

## R7: reset memory (issue #34)

Answers [issue #34](https://github.com/2AMLogic/sg13cmos5l-sar-adc/issues/34)
for [sg13cmos5l-comparator#25](https://github.com/2AMLogic/sg13cmos5l-comparator/issues/25).
R7 is "the change in the 50 % point after a full-overdrive decision of either
sign, one period earlier". Its magnitude enters R8 beside R6 and the
common-mode term. The common-mode term and the grid reading of R8 are
outside this note (sg13cmos5l-comparator #26).

`t0` is the start of the probed rising `CLK` ramp. Its 50 % point is 50 ps
later. `S1`, `S2` and `S3` are the strobes whose ramps start at `t0` − 12.5 ns,
`t0` − 6.25 ns and `t0`. A **history** is one run of two or three strobes. The
**reference** has `S1` at `−V_FO` and no `S2`. A **conditioned** history has
`S1` at `−V_FO`, `S2` at `s·V_FO` for `s` = +1 or −1, and `S3`. All end with
the probe `S3`, whose input is searched. With noise and mismatch off, the
**threshold** `T` (50 % point) lies between the highest measured input deciding
low and the lowest deciding high in a single transition. The change for sign
`s` is `T(s) − T(ref)`, and R7 is the larger magnitude of the two.

### Histories (points 1 and 2)

- **One reference for both signs (convention).** Measure the change from a
  history with the same `S1` and no `S2`. This borrows the omitted clock pulse
  from R6. Only R6 requires identical source waveforms within a pair. For R7
  the reference stays at `−V_FO` through the empty slot. The positive history
  must move to `+V_FO` before `S2`, and each history has its own probe trim.
- **One initialising decision (convention).** `S1` at `−V_FO` leaves `dout`
  low in all three histories. The positive `S2` changes the output and the
  negative `S2` repeats it. Converter trials can either change or repeat a
  sign. Initialising each sign with the opposite decision would give two
  references holding different outputs and could hide an output-dependent
  shift.
- **Why this baseline.** DR-0002 puts the ten trials on consecutive clocks.
  Keep `S1` in its slot so its age is the same across histories. Skipping
  `S2` gives the reference 9.375 ns of reset without assuming that all memory
  has decayed. Extending reset further would also change the age of `S1`.
  Using the mean of the two conditioned thresholds would assume R2 measures
  offset at that midpoint. R2 leaves this open. Report the spread
  `T(+) − T(−)` separately and leave it out of R8.

Start with `CLK` low and both pins at `c` by initial condition. Set the pins
to `c ± v_d/2` through the sources. The table gives target differentials,
with `x` the probe target. By **convention**, use the
[proposed deck's trim](https://github.com/2AMLogic/sg13cmos5l-comparator/blob/b5ad804f4684659427b30d367e7bb472f1311a67/spec/decision-records/0004-array-source-kickback-definitions.md#L46-L80)
from 3 ns to 1 ns before each rise, including the empty slot's scheduled
rise. Hold the sources still through evaluation. Each edge in the table
marks the start of a 100 ps ramp. Verify the actual pin levels at every rise.

| From `t0` | Reference | After `+V_FO` | After `−V_FO` |
|---|---|---|---|
| −15.5 to −13.5 ns | move from zero differential to `−V_FO` | same | same |
| −12.5 ns | `S1` rises at `−V_FO` | same | same |
| −9.375 ns | `S1` falls with `dout` low | same | same |
| −9.25 to −7.25 ns | maintain `−V_FO` | move from `−V_FO` to `+V_FO` | maintain `−V_FO` |
| −6.25 ns | `CLK` stays low | `S2` rises at `+V_FO` | `S2` rises at `−V_FO` |
| −3.125 ns | `CLK` still low | `S2` falls with `dout` high | `S2` falls with `dout` low |
| −3.0 to −1.0 ns | trim from near `−V_FO` to `x` | trim from near `+V_FO` to `x` | trim from near `−V_FO` to `x` |
| 0 | `S3` rises, read `v_d` | same | same |
| +3.125 ns | `S3` falls, capture decision | same | same |

### Measured input (point 3)

**Requirement.** R8 sums errors referred to the pins. A trial changes sign
when the applied differential plus any residue reaches the latch threshold.
Read `vinp − vinn` at `t0` for every probe and order the search by that reading.
Using the programmed source level would fold the pin setting error into the
threshold shift and could count residue twice. R6 measures the residue with
the same source waveform in both runs. R5 measures disturbance from `t0` on.

**Trim each probe from its own starting level (convention).** After the
initial condition, move each pin only through the ideal source, `R_s` and
`C_s`, with no DC path. Trim to `c ± x/2` in the last move of the table,
including any correction for charge left on the pins. In the linear model
of section 3, if the actual starting differential is `v`, the required
differential source step is `(x − v)·(C_s + C_in)/C_s`. For a probe near zero,
step up in the reference and negative histories and down in the positive
history. Replaying the reference's step from `−V_FO` to zero starting at
`+V_FO` would give twice the full overdrive (2.0444 V) at nominal conditions
in this model.

### Capture (point 4)

**Capture at the start of the falling ramp, `t0` + 3.125 ns (convention).**
This gives the latch the full evaluation half before reset begins. Read all
four nodes at that instant. Use the same polarity check at the falls of
`S1` and `S2`. Each entry is a percentage of `VDD`.

| Decision | `lp` | `ln` | `dout` | `doutb` |
|---|---|---|---|---|
| High | ≥ 90 % | ≤ 10 % | ≥ 90 % | ≤ 10 % |
| Low | ≤ 10 % | ≥ 90 % | ≤ 10 % | ≥ 90 % |

**Verify a fresh decision.** R7 requires a preceding decision of the specified
sign. In the [comparator netlist](https://github.com/2AMLogic/sg13cmos5l-comparator/blob/34ebd61b15482a276959f62328e65441b2b8f34f/design/comparator.fingers.spice)
the outputs hold between strobes while reset pulls `lp` and `ln` toward
`VDD`. A repeated decision can leave both outputs unchanged. Check three
readings for each `S2` and `S3`, including the reference's `S3` after `S1`.

1. At the previous evaluation's end, record the decision and which latch
   node was low. Require low for `S1` and the sign of `s·V_FO` for `S2`.
2. Just before the new rise, check that the outputs still hold that decision
   and both latch nodes are above 10 % of `VDD`. This convention shows the
   formerly low node left the low band while allowing incomplete precharge.
3. At the new fall, require one row of the table. For example, when `S2`
   repeats a negative `S1`, `lp` must have risen during reset and fallen back
   to the low band during evaluation. Apply the same test when `S3` repeats.

A latch that stayed at its old rails is held. A mid-rail node or incompatible
polarities (for example, high `dout` with low `lp`) leave the probe unresolved.
Neither a held nor an unresolved probe may supply a bracket endpoint.

**Why use the full evaluation time.** R3 times a flip at 0.1 mV overdrive
from the midpoint of the rise to the later output crossing `VDD/2`. Its
2.0 ns deadline and R6's sample are at `t0` + 2.05 ns, 1.075 ns before
capture. A repeated output may have no crossing. Even for a flip, a crossing
alone cannot establish the four rail readings.

For illustration, assume a symmetric log-linear flip delay at the R3 and R4
limits. At time `Δt` after the deadline, the model puts the crossing at an
overdrive of `0.1 mV · exp(−Δt / 250 ps)`. Doubling that magnitude gives an
illustrative crossing band of 200 µV at the deadline. R4 fits only 10 to
1000 µV. Extending the fit to capture gives an extrapolated crossing at
1.4 µV and a crossing band of 2.7 µV, with zero time left to settle to the
90/10 % rails. Allow even 100 ps for settling and the model's crossing band
widens to 4.05 µV. Only the measured inputs of probes that pass the capture
checks establish the actual bracket width.

### Held state (point 5)

**Include a shift that persists through long reset (requirement).** R7
measures the change in the 50 % point after a decision. Its stated basis,
"incomplete reset in 3.125 ns", describes the expected mechanism. The output
stage holds its state between trials, so the converter also sees any shift
that depends on that state. Leaving it out would relax R7 and needs a
decision record.

**Long-reset control (convention).** Repeat all three histories with the
probe delayed by 31.25 ns, moving its trim window with it. Keep the empty
slot in the reference. The conditioned reset is then 34.375 ns, 11 times
the nominal reset. Report the signed change for each sign at long reset and
the difference between the nominal and long-reset changes. The latter
estimates how much the extra reset removed. Keep the full nominal change for
R7. A persistent shift could indicate held-output dependence or slow reset.
For scale, 34.375 ns spans 137.5 time constants of 250 ps. A single exponential
leaving 1 % would need a time constant of about 7.5 ns, 30 times the limit
in R4. R4 measures regeneration and places no bound on reset dynamics.

**Disturbed-reset control (convention).** Show that the bench can detect
memory. The [comparator profile](https://github.com/2AMLogic/sg13cmos5l-comparator/blob/34ebd61b15482a276959f62328e65441b2b8f34f/spec/target-spec.md#L343-L355)
requires a deliberate reset disturbance to give `L` above zero.
[Campaign #25](https://github.com/2AMLogic/sg13cmos5l-comparator/issues/25)
also requires the disturbed shift to exceed nominal by more than the search
resolution. If this control fails, report the observed shifts and withhold
R7. A failed control cannot establish zero memory.

**Difference from campaign #25.** The campaign also asks for the long-reset
shift to approach zero within bracket uncertainty and withholds R7 if a
sensitivity control fails. Applying that rule to long reset conflicts with
the ADC reading because it would exclude a held-output shift that R7 counts.
The comparator team's decision record should treat long reset as a
diagnostic and keep the full nominal shift in R7 and R8.

### Reporting

- **Brackets.** For each history, order the measured pin differentials at
  `t0` in µV. Require a single resolved low-to-high transition. Record the
  highest low and lowest high as finite, strictly increasing endpoints.
  Campaign #25 requires a transition within the declared search width.
  The proposed search resolution in #34 is at most 4 µV per bracket, so a
  change is known within 8 µV against the smaller R8 allowance of 70 µV.
  R7 has no separate ADC limit.
- **When to withhold R7.** Withhold the point if `S1` or `S2` fails, the
  crossing is unresolved, transitions repeat or an unresolved probe falls
  outside the bracket. A missing reference bracket or a missing conditioned
  bracket for either sign also leaves R7 without a value. Report the reason
  and any available brackets. A wider interval with valid endpoints can
  still bound a shift for diagnosis. It cannot enter R8 for this campaign.
  Withhold the R8 verdict at that point unless all three nominal brackets
  qualify and the disturbed-reset control passes.
- **Bounds for each sign.** For a reference bracket `(a, b)` and a conditioned
  bracket `(c, d)` the change lies in `[c − b, d − a]`, and its magnitude in
  `[L, U]` with `L = max(0, c − b, a − d)` and `U = max(d − a, b − c)`. These
  are the [comparator's rules](https://github.com/2AMLogic/sg13cmos5l-comparator/blob/34ebd61b15482a276959f62328e65441b2b8f34f/spec/target-spec.md#L343-L355),
  and they are the tightest bounds the two brackets give.
- **What enters R8.** At each grid point, common mode and source size, R7 is
  `[L, U]` with `L` the larger of the two signs' `L` and `U` the larger of
  their `U`, taken independently. That interval holds the larger magnitude,
  whichever sign has it. The per-point sum is bracketed with `L` and with `U`.
  How it combines with the common-mode term and over the grid is for #26 and
  the comparator's record.
- **Example.** The table uses the illustrative brackets from #34 in µV.

| History | Bracket | Change `[c − b, d − a]` | `L` | `U` |
|---|---|---|---|---|
| Reference | [0, 4] | | | |
| After `+V_FO` | [7, 8] | [3, 8] | 3 | 8 |
| After `−V_FO` | [−6, −2] | [−10, −2] | 2 | 10 |
| R7 | | | 3 | 10 |

After `+V_FO` the change ranges from 7 − 4 to 8 − 0, giving a magnitude
between 3 and 8. After `−V_FO` it ranges from −6 − 4 to −2 − 0, giving a
magnitude between 2 and 10. Taking the larger lower bound (3) and the
larger upper bound (10) reproduces the comparator's result.

**Persistent shift example.** Suppose the reference, positive and negative
brackets are [0, 4], [30, 34] and [0, 4] µV at both nominal and long reset.
The positive shift survives the extra reset. If the disturbed-reset control
passes, R7 contributes [26, 34] µV to R8.

## What this note does not change

The requirement file is untouched and stays proposed. Four points above are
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
- **R7 reference and scope.** Taking the mean of the two signs as the
  reference, which halves a symmetric spread, or leaving out the part of the
  shift that a long reset keeps. Both relax R7.

Not asked in #32 or #34 and not answered: the common-mode term of R8 and the
grid reading of its "worst case over the grid" (sg13cmos5l-comparator #26).
