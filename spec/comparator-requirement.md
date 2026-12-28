# Comparator requirement for the 10-bit SAR ADC

Status: proposed

For `2AMLogic/sg13cmos5l-comparator`. Issue: https://github.com/2AMLogic/sg13cmos5l-comparator/issues/8

Numbers come from [error-budget.md](error-budget.md) (generated from
`sim/adc-model/params.py`) unless another source is named. All rest on inputs
not yet settled: ratification of
[target-spec.md](target-spec.md) (#1), harness and PDK pin (#2), array
(#3), schedule and switching (#4), sampling and drive (#5).

## Conditions for every row

| Condition | Value | Basis |
|---|---|---|
| Grid | MOS `tt ff ss sf fs` x VDD 1.08 / 1.20 / 1.32 V x -40 / 27 / 125 °C (45 points). Every bound holds at every point; a failed point is reported | [target-spec.md](target-spec.md) |
| Netlist | schematic first; the bound applies to the extracted netlist | sibling signoff practice |
| Input common mode | 0.600 V nominal; rows hold from 0.50 to 0.70 V | 0.6 V: comparator draft. +/-0.1 V: assumed tolerance (#4, #5) |
| Input source, per pin | C_s from the pin, then R_s to an ideal source. C_s = 1 pF and 8 pF; R_s = 200 ohm. Pin voltage set by initial condition; no other DC path (a 1 Gohm helper is allowed) | range and R_s assumed (#3, #5) |
| Switching state | array settled and not switching from strobe edge to capture | bit-trial timing below |
| Output load | 10 fF on each output | assumed: one or two standard-cell inputs and wire (#4) |
| Strobe | one `CLK`: high evaluates, low resets. Period 6.25 ns (160 MHz), high 2.75 ns, low 3.50 ns, edges 100 ps | 16 clocks per sample at 10 MS/s (#4); edges assumed |

## Bounds

| # | Quantity | Bound | How to grade it | Basis |
|---|---|---|---|---|
| R1 | Input-referred noise, differential rms, at the pins | <= 0.50 mV | Transient noise, whole latch. Constant differential input at 5 or more levels spanning about +/-2 sigma, at least 500 decisions each; fit a Gaussian CDF to the fraction of ones. Report sigma, its confidence interval and the fitted centre | Budget allocation; up to 0.590 mV referred to the converter input still closes |
| R2 | Offset, uncalibrated, no trim assumed | \|mean\| + 3 sigma <= 15 mV | Mismatch Monte Carlo of the whole latch, at least 200 samples per point; offset is the input giving 50 % ones | Comparator draft. An offset does not change SNDR. The converter row allows 20 mV: this 15 mV plus 5 mV for the sampling switch and the rest, out of 117 mV headroom left by a -1 dBFS tone at VREF = 1.08 V |
| R3 | Decision time at 0.1 mV differential overdrive | <= 2.0 ns, both polarities | 50 % of `CLK` rise to the later output crossing VDD/2, previous trial at full overdrive of the opposite sign | 2.450 ns window less 0.45 ns held for clock and output routing |
| R4 | Regeneration time constant | <= 250 ps | Slope of decision time against ln(overdrive), 0.01 to 1 mV | Comparator draft. With R3, a decision is later than 2.450 ns only below about 17 uV overdrive |
| R5 | Peak disturbance from the strobe | differential <= 5 mV; each pin <= 25 mV | Largest departure from the applied value, `CLK` rise to decision, C_s = 1 pF, 0.1 mV and 100 mV overdrive | 5 mV borrowed from the sky130-sar-adc draft (measured there into 1 kohm); 25 mV = 25 fC (comparator draft) / 1 pF |
| R6 | Residual differential error at the next decision time | see R8 | Two runs, with and without a preceding strobe at full overdrive of the opposite sign. Difference of the differential pin voltages 2.0 ns after the next `CLK` rise, both source sizes | Kickback left on the array |
| R7 | Reset memory, input-referred | see R8 | Change in the 50 % point after a full-overdrive decision of either sign, one period earlier | Incomplete reset in 3.50 ns |
| R8 | \|R6\| + \|R7\| + \|offset change for a 20 mV common-mode step\| | <= 100 uV | Sum of the three, worst case over the grid; report each | Budget's 0.10 mV deterministic term. The 20 mV step assumes symmetric switching (#4) |
| R9 | Input capacitance, each pin | <= 100 fF | Charge into the pin over the settled input range | At C_s = 1 pF the array attenuates by up to 1.1, so R1 refers to 0.55 mV, inside 0.590 mV. Array parasitics add to this (#3) |

## Where the decision window comes from

10 MS/s gives 100 ns per sample. At 16 clocks per sample a bit trial is
6.250 ns: 0.500 ns controller and switch drive, 3.000 ns CDAC settling,
**2.450 ns for the comparator**, 0.300 ns capture setup and skew. `CLK` rises
3.500 ns into the trial, and reset overlaps the drive and settling time. The
three non-comparator times are assumptions until #3, #4 and #5 replace them.

## Relation to the comparator draft (at `6934c0f`)

| Comparator draft row | Here | Difference |
|---|---|---|
| Noise <= 1.0 mV rms | R1 <= 0.50 mV | Tighter. 1.0 mV predicts SNDR 54.07 dB, 1.93 dB short of the ADC target |
| Offset 3 sigma <= 15 mV | R2 | Same figure; the mean is included in the statistic |
| 0.1 mV decision <= 2.0 ns | R3 | Same figure. A borrowed 1.7 ns is not kept: the derived window supports 2.0 ns |
| 50 mV decision <= 1.5 ns | none | Implied by R3 |
| tau <= 250 ps | R4 | Same |
| Kickback <= 25 fC per side, 1 kohm and 100 fF | R5 | Stated as voltage into the array model, not as charge. Report the charge too |
| Residue <= 100 uV after 30 ns, 1 Gohm and 1 pF | R6, R8 | Tighter in time (next trial, 6.25 ns) and shared with reset memory and common-mode sensitivity |
| Clock 33.3 MHz, 10 ns strobe | Strobe condition | 160 MHz; reset has 3.50 ns, not 20 ns |
| Common mode 0.600 V, range open | condition | Range 0.50 to 0.70 V requested |

The SG13G2 comparator, the starting circuit for the port, misses noise and
kickback targets before layout and decision time after it. R1, R3 and R5 are
therefore known risks. If the comparator cannot meet one, the budget is
reviewed in a proposed decision record; the bound is not edited to pass.
