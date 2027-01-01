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

No comparator was simulated for this note. Its figures are ideal charge
conservation, the ideal series source and the arithmetic of threshold brackets
at the R3 and R4 limits, reproduced by
`python3 verification/check_comparator_bench.py`. They do not qualify the
loaded array (#28).

| # | Campaign reading (#32) | Answer |
|---|---|---|
| 1 | Full overdrive is `a·VREF`, held inside the rails | Confirmed as the graded history. It is a stress test, not a reachable transition |
| 2 | R5 window: start of the rising ramp to the later output crossing `VDD/2` | Confirmed. The whole-evaluation peak is a diagnostic |
| 3 | R6: next trial at 0.1 and 100 mV, 2.0 ns from the 50 % point, runs differ only in the earlier pulse | Confirmed. Added: only the 0.1 mV readings enter R8, and the step is calibrated on the run without the pulse |
| 4 | R9: reset, ±50 mV, both motions, larger graded | Confirmed, with `ΔV` the pin's own step. Corrected: a same-direction sweep is graded only inside 0.50 to 0.70 V |
| 5 | Does the drop across `R_s` count against 2.4 mV? | Yes |

| # | Campaign reading (#34) | Answer |
|---|---|---|
| 1 | R7 reference: the same programme without the pulse one period earlier | Confirmed. One reference serves both signs. Not a longer reset, not the mean of the two signs |
| 2 | R7: one initialising decision at `−V_FO`, so the `−V_FO` decision repeats the output | Confirmed. The latch nodes show that decision; the output cannot |
| 3 | R7 threshold: the pin differential at `t0`, not the programmed source level | Confirmed. The residue is R6's and is not counted twice |
| 4 | R7 capture: the start of the falling ramp, not R3's 2.0 ns | Confirmed. At R3's deadline the narrowest bracket is 0.2 mV |
| 5 | R7: a shift that a long reset keeps is counted; a 34.375 ns control reports it | Confirmed. The control reports and does not grade |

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
sign, one period earlier", and has no limit of its own: its magnitude enters
R8 beside R6 and the common-mode term. The common-mode term and the grid
reading of R8 are not asked here (sg13cmos5l-comparator #26).

`t0` is the start of the probed rising `CLK` ramp; its 50 % point is 50 ps
later. `S1`, `S2` and `S3` are the strobes whose ramps start at `t0` − 12.5 ns,
`t0` − 6.25 ns and `t0`. A **history** is one run of two or three strobes. The
**reference** has `S1` at `−V_FO` and no `S2`. A **conditioned** history has
`S1` at `−V_FO`, `S2` at `s·V_FO` for `s` = +1 or −1, and `S3`. All end with
the probe `S3`, whose input is searched. The **threshold** `T` of a history is
the pin differential at `t0` at which `S3` decides high. With noise and
mismatch off each level decides one way, so a search brackets `T` between the
highest level deciding low and the lowest deciding high. The change for sign
`s` is `T(s) − T(ref)`, and R7 is the larger magnitude of the two.

### Histories (points 1 and 2)

- **Reference: the same programme without `S2`, as in R6's "without" run.**
  **Convention.** "Change" needs a 50 % point to change from. R6 states the
  same comparison for the pulse's other effect, so the two runs of a pair
  differ in `S2` alone, and one deck serves R6 and R7.
- **Not a longer reset.** DR-0002 puts the ten trials on consecutive clocks, so
  trials 2 to 10 each follow a decision one period earlier, and the strobe
  gives them 3.125 ns of reset. A latch in reset for longer is not a state
  those trials see. Moving `S1` away would make a pair differ in two strobes,
  not one, and its change would carry `S1`'s own memory. The reference's
  9.375 ns of reset stand for a latch without memory; [the long-reset
  control](#held-state-point-5) shows how far that holds.
- **Not the mean of the two signs.** That halves a symmetric spread, and it is
  right only if the offset of R2 is measured midway between the two conditioned
  thresholds. R2 does not say so. The spread `T(+) − T(−)` is `R7(+) − R7(−)`.
  It is reported beside the bounds for a reader who wants it, and it does not
  enter R8.
- **One reference serves both signs.** Each pair differs in `S2` alone, for
  `s` = +1 as for `s` = −1. An initialising decision of the opposite sign for
  each history would need two references holding opposite outputs, and nothing
  would tell their difference from the held-output shift below.
- **One initialising decision, at `−V_FO`; the `−V_FO` decision repeats the
  output.** **Convention.** It is R6's start, and `dout` is low before `S2` in
  all three histories. `S2` at `+V_FO` changes the output and `S2` at `−V_FO`
  repeats it. Both are converter histories: a change of sign between two
  trials, and two trials of one sign. Neither needs each preceding decision to
  flip the output.
- **A repeated decision is shown where the latch makes it.** **Requirement**:
  R7 says "decision". In the comparator's latch `lp` and `ln` are pulled to
  `VDD` while `CLK` is low and rest at opposite rails after a decision, while
  `dout` and `doutb` are a cross-coupled pair that holds its state between
  strobes ([netlist](https://github.com/2AMLogic/sg13cmos5l-comparator/blob/34ebd61b15482a276959f62328e65441b2b8f34f/design/comparator.fingers.spice)).
  So the output cannot show `S2` when it repeats `S1`. The preceding decision is
  shown by three readings of `lp` and `ln`: at opposite rails at the end of
  `S1`; off those rails toward `VDD` before `S2`'s ramp starts, which shows
  that the reset acted and leaves what it left as the memory R7 measures; and
  at the opposite rails of `s·V_FO` by the end of `S2`, as the comparator's
  ["preceding decision" check](https://github.com/2AMLogic/sg13cmos5l-comparator/blob/b5ad804f4684659427b30d367e7bb472f1311a67/spec/decision-records/0004-array-source-kickback-definitions.md#L164)
  (DR-0004, proposed in PR #30) reads them. No excursion means a latch held for
  two periods, and that history has no threshold.
- **The three histories, from `t0`.** The source steps are the comparator's
  proposed deck (DR-0004, PR #30): a step with the trim on, and the source
  still from 1 ns before the strobe it feeds.

| From `t0` | Reference | After `+V_FO` | After `−V_FO` |
|---|---|---|---|
| − 12.5 ns | `S1` ramp starts; pins at `−V_FO` | same | same |
| − 9.375 ns | `S1` evaluation ends: `dout` low, `lp`/`ln` at the − rails | same | same |
| − 9.375 to − 6.25 ns | `CLK` low; pins held at `−V_FO` | `CLK` low; pins moved to `+V_FO` | `CLK` low; pins held at `−V_FO` |
| − 6.25 ns | `CLK` stays low | `S2` ramp starts; `dout` rises | `S2` ramp starts; `dout` stays low |
| − 3.125 ns | `CLK` still low | `S2` evaluation ends: `dout` high | `S2` evaluation ends: `dout` low |
| − 3.0 to − 1.0 ns | sources step to the probe level | same | same |

From 1 ns before `t0` the decks do the same in all three: the source is still,
`t0` is `S3`'s ramp start, R3's deadline and R6's sample instant are at
`t0` + 2.05 ns, and the capture is at `t0` + 3.125 ns. What differs is what
each latch carries into the probe: `dout` low, high, low, and whatever the
reset left of `S2`.

- **When a history yields no threshold.** A point has no R7 value when `S1`
  does not decide `−V_FO` (all three histories fall); when `S2` does not decide
  `s·V_FO` or shows no excursion (that sign falls, and with it the larger of
  the two); when the reference search has no bracket (both signs fall); or when
  a search has a second transition, or an unresolved probe outside its
  bracket, which is not one 50 % point. A bracket that cannot be closed to the
  declared width is reported as found: it still bounds the change, and its `L`
  and `U` enter R8. Whatever brackets were found are reported beside the
  reason.

### Measured input (point 3)

- **The threshold is `vinp − vinn` at the pins at `t0`, measured.**
  **Requirement.** R8 adds R6 and R7 as pin errors, and the referral
  multiplies "the differential pin error". The latch decides on its pins. A
  trial flips when `pin = T(s)`, so when the array's level is `T(s) − residue`:
  the two errors add, and each is stated at the pin.
- **How the pins are set.** As the fixture says: by initial condition, then
  only through `R_s` and `C_s` from the ideal source, with no DC path. Every
  probe's pins are moved to its level after `S2` and before `t0`, and the
  source is still from 1 ns before `t0`. The step reaches the pin reduced by
  `C_s/(C_s + C_in)` (section 3), so the bench either trims through the source
  or calibrates the step on the reference and reuses it. Both stay inside the
  fixture. Either way the bracket is reported in the pin differential read at
  `t0`, not in the programme.
- **The residue is counted once, in R6.** What `S2` leaves on the source is,
  at `t0`, the same for every probe of a conditioned history. It is a setting
  error of that history's levels, not of its latch, and a bracket stated in
  measured pin differential does not contain it. Stating R7 against the
  programmed source level would put the residue into R7 as well, and R8 would
  add it twice. The probe's own kick is not in the bracket either: it starts
  at `t0`, is common to a history, and is R5's.

### Capture (point 4)

- **Capture at the start of the falling ramp, `t0` + 3.125 ns.**
  **Convention.** The clock is high for 3.125 ns between 50 % points, so the
  falling ramp starts 3.125 ns after the rising one. It is the last instant of
  the evaluation half; after it the reset begins to erase the decision.
- **Resolved, unresolved, held.** Resolved high: `lp` and `ln` at opposite
  rails, `dout` at `VDD` and `doutb` at 0 (90 and 10 % of supply, as the
  comparator's deck reads them); resolved low: the mirror. **Unresolved:**
  anything else at the capture. It is neither a low nor a high and does not
  end a bracket. The outputs alone cannot show a decision that repeats `S2`'s,
  since they are at a rail before the probe; `lp` and `ln` are what tell a
  resolved decision from a held output.
- **Why not R3's 2.0 ns.** R3's deadline is 2.0 ns after the 50 % point,
  `t0` + 2.05 ns, and it times the output crossing `VDD/2` at 0.1 mV overdrive.
  At R3's and R4's limits, 0.1 mV is the smallest overdrive that has crossed by
  then: every probe within 0.1 mV of the threshold is unresolved at R3's
  deadline, the narrowest bracket is 200 µV, wider than either R8 limit, and
  no search closes it. The 1.075 ns on to the capture resolve down to 1.4 µV
  at the same limits, a band of 2.7 µV inside the 4 µV search resolution. R3's
  deadline is a limit on decision time at one overdrive; a threshold read there
  would grade R4's regeneration into R7. The converter's own capture is not a
  threshold definition either: a probe that resolves only after it is a late
  decision, which R3 and R4 bound, not a moved 50 % point.
- **Time origins.** From `t0`: R5's window opens at 0, R3's deadline and R6's
  sample are at `t0` + 2.05 ns (2.0 ns after the 50 % point), and R7's capture
  is at `t0` + 3.125 ns, 1.075 ns after both.

### Held state (point 5)

- **A shift that a long reset keeps is counted in R7.** **Requirement.** The
  text measures the change in the 50 % point after a decision. "Incomplete
  reset in 3.125 ns" is the basis: the mechanism the budget expected, and why
  the row has its size. It does not restrict what is measured. The output
  stage holds its state through every reset the converter has, so a threshold
  that depends on the held output is one the converter meets at every trial,
  and no other row bounds it. Leaving it out would relax R7 and needs a
  decision record.
- **The 34.375 ns control reports; it does not grade.** Run the same three
  histories with the reset before the probe lengthened from 3.125 ns to
  34.375 ns, 11 times, and form the change the same way. The nominal-reset
  change less the long-reset change is the part that reset removes; the
  long-reset change is the part it does not. Both parts are in the graded R7,
  which stays the nominal-reset reading. A long-reset change that does not
  approach zero is a finding about the latch, not a failed control: it is what
  a held-output shift looks like, and the converter's trials see it at
  3.125 ns. The control that gates the value is the disturbed one, which must
  show `L` above zero. At R4's limit 34.375 ns is 137.5 time constants. A 1 %
  residue after it needs a time constant of about 7.5 ns, 30 times the limit,
  so what the control leaves behind is not the regeneration R4 measures.

### Reporting

- **Brackets.** Each bracket holds a 50 % point, in µV of measured pin
  differential at `t0`. The campaign closes each to 4 µV. That is its search
  resolution, a bench parameter: a change is then known within 8 µV, a ninth of
  the 70 µV limit. It is not an ADC limit. R7 has none.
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
- **Example.** The issue's illustrative brackets, in µV:

| History | Bracket | Change `[c − b, d − a]` | `L` | `U` |
|---|---|---|---|---|
| Reference | [0, 4] | | | |
| After `+V_FO` | [7, 8] | [3, 8] | 3 | 8 |
| After `−V_FO` | [−6, −2] | [−10, −2] | 2 | 10 |
| R7 | | | 3 | 10 |

  After `+V_FO` the change is between 7 − 4 and 8 − 0, so its magnitude between
  3 and 8. After `−V_FO` it is between −2 − 0 and −6 − 4, negative, so its
  magnitude between 2 and 10. The larger lower bound is 3 and the larger upper
  bound 10. No departure from the comparator's reading of its rule.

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
