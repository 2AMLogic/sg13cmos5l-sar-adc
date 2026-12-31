# Comparator requirement for the 10-bit SAR ADC

Status: proposed

For `2AMLogic/sg13cmos5l-comparator`. Issue: https://github.com/2AMLogic/sg13cmos5l-comparator/issues/8

Numbers come from [error-budget.md](error-budget.md) (generated from
`sim/adc-model/params.py`) unless another source is named. Issues #2 through
#5 supplied the harness, PDK pin and component characterization. The conditions
below use the proposed array, schedule and drive. Issue #16 tracks the joint
reference/VCM drive and #28 tracks the converter load, clock ratio and
qualification at the proposed reference spans. [Target specification](target-spec.md)

## Conditions for every row

| Condition | Value | Basis |
|---|---|---|
| Grid | MOS `tt ff ss sf fs` x VDD 1.08 / 1.20 / 1.32 V x -40 / 27 / 125 °C (45 points). Every bound holds at every point; a failed point is reported | [target-spec.md](target-spec.md) |
| Netlist | schematic first; the bound applies to the extracted netlist | sibling signoff practice |
| Input common mode | 0.600 V nominal; rows hold from 0.50 to 0.70 V | 0.6 V: comparator draft. +/-0.1 V: assumed tolerance (#4, #5) |
| Input source, per pin | C_s from the pin, then R_s to an ideal source. C_s = 10.15 pF and 12 pF; R_s = 200 ohm. Pin voltage set by initial condition; no other DC path (a 1 Gohm helper is allowed) | 10.15 pF: DR-0003 segmented array at the top plate. 12 pF: assumed wiring margin. R_s assumed (#5) |
| Switching state | array settled and not switching from strobe edge to capture | bit-trial timing below |
| Output load | 10 fF on each output | assumed: one or two standard-cell inputs and wire (#4) |
| Strobe | one `CLK`: high evaluates, low resets. Period 6.25 ns (160 MHz), high 3.125 ns, low 3.125 ns, edges 100 ps | 16 clocks per sample and a 3.125 ns strobe (DR-0002); edges assumed |

**The common-mode range does not cover the converter's scope rows.** The
`VCM` and input tolerances of the target specification put the pins between
0.447 and 0.753 V over the supply range, at the proposed standard reference
([derivation](target-spec.md#test-conditions)). No row here is stated outside
0.50 to 0.70 V. The 20 mV step of R8 is also smaller than the 21.3 mV move after
the first bit when `VCM` is 50 mV from `VMID`. Issue #28 tracks both.

## Referral

[target-spec.md](target-spec.md) bounds noise and offset at the converter input.
The bounds below are at the comparator pins. A pin error reaches the converter
input multiplied by `k = (C_top + C_in) / (a x C_top)` = 1.186, with the DR-0003
segmented array: `C_top` = 10.15 pF at the top plate and `a` = 0.851827 from
input to top plate at `tt`, 27 °C and 1.20 V (`sim/cdac-settling` record
20261228-235122-59bb08b), and
`C_in` = 100 fF (R9 at its limit). So R1, R2 and R8 are the converter-input
allocations divided by `k`, rounded down ([error-budget.md](error-budget.md)).
Both capacitances are model values with no routing: extraction must re-derive
`k`. At 12 pF total pin load with the same array it would be 1.40.

## Bounds

| # | Quantity | Bound | How to grade it | Basis |
|---|---|---|---|---|
| R1 | Input-referred noise, differential rms, at the pins | <= 0.42 mV | Transient noise, whole latch. Constant differential input at 5 or more levels spanning about +/-2 sigma, at least 500 decisions each; fit a Gaussian CDF to the fraction of ones. Report sigma, its confidence interval and the fitted centre | 0.498 mV at the converter input, within the 0.50 mV ADC row and budget allocation |
| R2 | Offset, uncalibrated, no trim assumed | \|mean\| + 3 sigma <= 12.6 mV | Mismatch Monte Carlo of the whole latch, at least 200 samples per point; offset is the input giving 50 % ones | 14.94 mV at the converter input. The converter row allows 20 mV: 15 mV for the comparator plus 5 mV for the sampling switch and the rest, out of 117 mV headroom left by a -1 dBFS tone at VREF = 1.08 V. An offset does not change SNDR |
| R3 | Decision time at 0.1 mV differential overdrive | <= 2.0 ns, both polarities | 50 % of `CLK` rise to the later output crossing VDD/2, previous trial at full overdrive of the opposite sign | Decision plus `CLK` and output routing must be <= 2.29 ns (below); this leaves 0.29 ns for routing |
| R4 | Regeneration time constant | <= 250 ps | Slope of decision time against ln(overdrive), 0.01 to 1 mV | Comparator draft. With R3 at its limit and 0.29 ns of routing, a decision is late below 0.1 mV overdrive |
| R5 | Peak disturbance from the strobe | each pin <= 2.4 mV (implies differential <= 4.8 mV) | Largest departure from the applied value, `CLK` rise to decision, both source sizes, 0.1 mV and 100 mV overdrive | 25 fC (comparator draft) / 10.15 pF = 2.46 mV per pin. R6 and R8 grade the separate differential residue at the next decision. |
| R6 | Residual differential error at the next decision time | see R8 | Two runs, with and without a preceding strobe at full overdrive of the opposite sign. Difference of the differential pin voltages 2.0 ns after the next `CLK` rise, both source sizes | Kickback left on the array |
| R7 | Reset memory, input-referred | see R8 | Change in the 50 % point after a full-overdrive decision of either sign, one period earlier | Incomplete reset in 3.125 ns |
| R8 | \|R6\| + \|R7\| + \|offset change for a 20 mV common-mode step\| | <= 80 uV | Sum of the three, worst case over the grid; report each | 95 uV at the converter input, within the budget's 0.10 mV deterministic term. The 20 mV step assumes symmetric switching (#4) |
| R9 | Input capacitance, each pin | <= 100 fF | Charge into the pin over the settled input range | Enters `k` (see Referral) |

## Where the decision window comes from

10 MS/s gives 100 ns per sample. At 16 clocks per sample a bit trial is
6.250 ns, and DR-0002 strobes the comparator 3.125 ns after the launching edge.
Routed timing of the pinned 13-clock controller
(`flow/records/20261228-dbcd809`, slow 1.08 V 125 °C) has -0.156 ns setup slack
with `cmp` arriving at 5.575 ns, so the latest arrival is 5.419 ns.
**Decision plus `CLK` and output routing must therefore be <= 2.29 ns.** R3's
2.0 ns leaves 0.29 ns for routing. An earlier 0.45 ns routing share does not
fit with it. No layout shows that 0.29 ns is met, the STA applies no clock
uncertainty or derate. **Timing closure for the proposed 16-clock schedule
is open** (#28). DR-0005 graded CDAC settling at 3.125 ns with a 1.0 V reference.
Issue #28 tracks settling at the proposed converter span and load.

## Relation to the comparator draft (at `6934c0f`)

| Comparator draft row | Here | Difference |
|---|---|---|
| Noise <= 1.0 mV rms | R1 <= 0.42 mV | Tighter. 1.0 mV, even unreferred, predicts SNDR 54.07 dB, 1.93 dB short of the ADC target |
| Offset 3 sigma <= 15 mV | R2 <= 12.6 mV | Tighter, by the referral; the mean is included in the statistic |
| 0.1 mV decision <= 2.0 ns | R3 | Same figure. A borrowed 1.7 ns is not kept; 2.0 ns fits the routed path only with routing <= 0.29 ns |
| 50 mV decision <= 1.5 ns | none | Implied by R3 |
| tau <= 250 ps | R4 | Same |
| Kickback <= 25 fC per side, 1 kohm and 100 fF | R5 | Same charge, stated as voltage into the array. Report the charge too |
| Residue <= 100 uV after 30 ns, 1 Gohm and 1 pF | R6, R8 (<= 80 uV) | Tighter in time (next trial, 6.25 ns) and shared with reset memory and common-mode sensitivity |
| Clock 33.3 MHz, 10 ns strobe | Strobe condition | 160 MHz; reset has 3.125 ns, not 20 ns |
| Common mode 0.600 V, range open | condition | Range 0.50 to 0.70 V requested |

The SG13G2 comparator, the starting circuit for the port, misses noise and
kickback targets before layout and decision time after it. R1, R3 and R5 are
therefore known risks. If the comparator cannot meet one, the budget is
reviewed in a proposed decision record; the bound is not edited to pass.
