# sg13cmos5l-sar-adc — target specification

Status: RATIFIED (scope only)

Scope ratification takes effect on merge after the EE and market reviews of
the ratifying PR head and operator approval.
[DR-0001](decision-records/DR-0001-target-spec.md) records the decision and
review history for issue #1.

- **`RATIFIED (scope)`** applies to the stated scope or pin-level requirements.
- **`proposed (design target)`** marks a performance target supported by a
  public source or arithmetic in DR-0001. A later decision can ratify it when
  verification supports it.
- **`OPEN (#N)`** identifies the issue that owns an unresolved requirement.
  A row may be partly open.

## Conventions

| Term | Definition |
|---|---|
| `VREF` | `VREFP − VREFN`. Nominal `VREF = VDD`, so every LSB-referred value scales with supply. |
| `VMID` | `(VREFP + VREFN)/2`, the midpoint of the reference pins. It equals `VREF/2` only when `VREFN` = 0. |
| `VCM` | The voltage driven on the common-mode pin, nominally `VMID`. |
| `LSB` | Differential, `2·VREF/1024`: 2.109 / 2.344 / 2.578 mV at 1.08 / 1.20 / 1.32 V. |
| `SNDR`, `SFDR`, `ENOB` | IEEE Std 1241-2010; `ENOB = (SNDR − 1.76)/6.02`. `SFDR` counts every spur, harmonics included. |
| `DNL`, `INL` | From the 1023 transition levels, against the least-squares best-fit line, so offset and gain error are removed. No missing codes means every `DNL > −1 LSB`. |
| Offset error | Displacement of the mid-scale transition (code 511 to 512) from its ideal input, in mV at the converter input. |
| Gain error | Slope of the best-fit line through the transition levels relative to the ideal slope, expressed in LSB over the full ±`VREF` span. |
| Systematic / mismatch | Systematic: present with all devices matched. Mismatch: the spread added by device-to-device variation. |

## Target table

| Parameter | Target | Stretch | Status |
|---|---|---|---|
| Supply | 1.2 V ± 10 % (`sg13_lv` devices), −40 °C to 125 °C | — | RATIFIED (scope) |
| Resolution and input | 10 bit, fully differential, ±`VREF` full scale at input common mode `VMID`. Span: qualified operation up to `VREF` = `VDD` | — | RATIFIED (scope): resolution and full scale. proposed (design target): span ([#28]) |
| Sampling rate | ≥ 10 MS/s at every PVT point | ≥ 25 MS/s at every PVT point | proposed (design target). Stretch unproven at every point; 2.0 ns decision misses its half bit period ([#28]) |
| ENOB near Nyquist | ≥ 9.0 bit (SNDR ≥ 56.0 dB), post-layout, with independent random jitter | ≥ 9.4 bit with the same jitter model | proposed (design target) |
| SFDR | ≥ 66 dB in every seeded run | ≥ 72 dB in every seeded run | proposed (design target) |
| DNL / INL, no mismatch | \|DNL\| < 0.75 LSB, no missing codes; \|INL\| < 1.0 LSB, at every PVT point | \|DNL\| < 0.5 LSB | proposed (design target) |
| DNL / INL, 3σ mismatch | OPEN: same bounds intended, as totals including the systematic part. DR-0003 calculated the required unit matching with an assumed spread model. Actual spread and the static error split are open | — | OPEN ([#28]) |
| Offset error | \|offset\| ≤ 20 mV at 3σ, untrimmed | ≤ 8 mV | proposed (design target) |
| Gain error, 3σ mismatch | OPEN pending a supported unit spread and converter gain distribution | — | OPEN ([#28]) |
| Gain error, systematic | OPEN pending a bound from converter transition levels at every PVT point | — | OPEN ([#28]) |
| Unit capacitor and array | OPEN. DR-0003 characterized a 16.90 fF nominal MoM unit and a 512-unit segmented array per side. Extracted array loads and matching remain to be qualified | — | OPEN ([#28]) |
| Reference and common-mode pins | External. 0 ≤ `VREFN` < `VREFP` ≤ `VDD`, a pin ceiling that does not claim performance at every span it allows; `VCM` = `VMID` ± 50 mV and within [`VREFN`, `VREFP`]. Span: `VREF = VDD` nominal. At 1.0 V span, DR-0005 tested 5 Ω per reference with 2.5 Ω on `VCM` | — | RATIFIED (scope): pins, ordering, `VREFP` ≤ `VDD` ceiling and `VCM` bounds. proposed (design target): span ([#28]). Impedance OPEN (joint drive and settling/mismatch split [#16], qualification at spec span [#28]) |
| Input drive | External differential source; common mode `VCM` ± 50 mV, each pin within [`VREFN`, `VREFP`] and therefore never above `VDD`, so a differential peak `V_pk` also needs \|common mode − `VMID`\| ≤ (`VREF` − `V_pk`)/2. The sampling fixture tested 200 Ω per input at 1.0 V span | — | RATIFIED (scope): drive levels. Impedance and input capacitance OPEN ([#28]) |
| Comparator requirement | Noise ≤ 0.50 mV rms referred to the converter input; decision ≤ 2.0 ns at 0.1 mV overdrive, and decision plus clock and output routing ≤ 2.29 ns | noise ≤ 0.30 mV rms | proposed (design target). Not qualified over the full pin common-mode range the `VCM` and input rows allow: OPEN ([#28]) |
| Clock | External, synchronous; duty 45–55 %, edges ≤ 2 ns, independent random aperture jitter ≤ 10 ps rms. Ratio OPEN (13 clocks routed, 16 proposed in DR-0002) | independent random jitter ≤ 5 ps rms | proposed (design target); ratio OPEN ([#28]) |
| Active power (`tt`, 10 MS/s, 1.2 V) | ≤ 1.2 mW | ≤ 0.6 mW | proposed (design target) |
| Area | OPEN. DR-0003 estimated capacitor footprint. The converter area requires a layout | — | OPEN ([#28]) |

[#16]: https://github.com/2AMLogic/sg13cmos5l-sar-adc/issues/16
[#28]: https://github.com/2AMLogic/sg13cmos5l-sar-adc/issues/28

## Test conditions

`MOS5` is `mos_tt`, `mos_ss`, `mos_ff`, `mos_sf`, `mos_fs`. `T3` is −40, 27 and
125 °C. `V3` is 1.08, 1.20 and 1.32 V. `MOS5 × T3 × V3` is 45 points. "Both"
means the schematic netlist first and the netlist extracted from the committed
layout for signoff; only the extracted result settles the row.

| Row | Supply | Temperature | Corners | Load | Netlist |
|---|---|---|---|---|---|
| Supply | `V3` | `T3` | `MOS5`, `cap_typ` | per graded row | both |
| Resolution and input | `V3` | `T3` | `MOS5`, `cap_typ` | standard | both |
| Sampling rate | `V3` | `T3` | `MOS5`, `cap_typ` | standard | both |
| ENOB near Nyquist | `V3` | `T3` | `MOS5`, `cap_typ` | standard | extracted |
| SFDR | `V3` | `T3` | `MOS5`, `cap_typ` | standard | extracted |
| DNL / INL, no mismatch | `V3` | `T3` | `MOS5`, `cap_typ` | standard | both |
| DNL / INL, 3σ mismatch | `V3` | `T3` | `MOS5` mismatch sections; capacitor spread OPEN | standard | both |
| Offset error | `V3` | `T3` | `MOS5` `_mismatch` sections, `cap_typ`; ≥ 200 draws per point | standard | both |
| Gain error, 3σ mismatch | `V3` | `T3` | `MOS5` mismatch sections; capacitor spread OPEN | standard | both |
| Gain error, systematic | `V3` | `T3` | `MOS5`, `cap_typ` | standard | both |
| Unit capacitor and array | `V3` | `T3` | `cap_typ` | top plate as connected | both |
| Reference and common-mode pins | `V3` | `T3` | `MOS5`, `cap_typ` | the array switching | both |
| Input drive | `V3` | `T3` | `MOS5`, `cap_typ` | the array sampling | both |
| Comparator requirement | `V3` | `T3` | `MOS5`, `cap_typ` | the array capacitance on each input; its real output load | both |
| Clock | `V3` | `T3` | `MOS5`, `cap_typ` | clock pin as built | both |
| Active power (`tt`, 10 MS/s, 1.2 V) | 1.20 V | 27 °C | `mos_tt`, `cap_typ` | standard | extracted |
| Area | not applicable (geometry) | not applicable | not applicable | not applicable | committed layout |

**Standard load and drive.** `VREFN` = 0 V, `VREFP` = `VDD` and `VCM` = `VDD/2`,
with the tolerances of the rows above. Performance rows are qualified only with
grounded `VREFN`. Each digital output pin is loaded with 20 fF (assumed).
`VREFP`, `VREFN`, `VCM`, `VINP` and `VINN` are driven through a source impedance
that the bench states. [#16] owns the joint reference/VCM drive decision at
1.0 V. [#28] owns the input impedance and capacitance limits and qualification
of the loaded converter at the proposed spans. Runs before those decisions
provide characterization only.

**Input swing and common mode.** With both pins inside the references, the
largest differential magnitude is `VREF − 2·|input common mode − VMID|`, where
the input common mode is `(VINP + VINN)/2`. The `VCM` pin tolerance and the
input's offset from `VCM` do not add freely: ±`VREF` needs the input common mode
at `VMID`. For the −1 dBFS dynamic tone the input common mode may differ from
`VMID` by at most 58.7 / 65.2 / 71.7 mV at `VREF` = 1.08 / 1.20 / 1.32 V.
Dynamic, rate and power runs stay inside that window. Linearity, offset and gain
runs, which approach full scale, hold the input common mode at `VMID`.

**Reference span.** The span is not ratified. DR-0004's sampling-switch
[record](../sim/sampling-switch/records/20261229-062018-8da2249/record.md)
simulates inputs of 0 to 1.0 V. With the input at `VDD` = 1.32 V (`ss`,
−40 °C) one booster cascode reaches 1.67 V `VDS`, over the assumed 1.65 V
screen, and DR-0005's sweep holds `VREF` at 1.0 V. A span above 1.0 V is
unqualified. [#28] tracks resolution of the stress witness and sweeps of the
integrated circuit at the claimed span, with justified terminal limits and
per-corner settling measurements under the specified drive. Performance
signoff requires that evidence at `VREF = VDD`.

**Recorded miss: switch stress.** The 1.672 V `|VDS|` witness exceeds the 1.65 V
screen. The screen is not relaxed to absorb it. [#28] tracks the repair.
The same fixture (record `20261229-062018-8da2249`) also reaches terminal
`|VGB|` = 2.15 V with inputs within 0 to 1.0 V and 2.46 V with the input at
`VDD`, over the 1.65 V that DR-0004 **assumes** as a terminal screen (the process
specification states no `VGB` limit). DR-0004 finds `VGB` within the screen while
the channel is off, argues that the inversion layer screens the oxide otherwise,
and keeps this an open reliability risk.

**Resistors** use `res_typ`; a design that depends on one also runs `res_bcs`
and `res_wcs`.

**Capacitors.** Every section of `cornerCAP.lib` loads the same nominal
models. Circuit runs using `cap_typ` assume **zero capacitor process spread
and zero capacitor mismatch**. DR-0003 separately injects assumed unit errors
to estimate the matching the converter needs. State the spread and its source
beside each linearity or matching figure. Grading the 3σ rows requires a
supported spread model ([#28]).

**Linearity and gain.** Transition levels by bisection, noise off, no trim or
calibration.

**Dynamic rows.** Differential sine at `f_in = (2047/4096)·f_S`, −1 dBFS, 4096
consecutive codes after at least 512 discarded, rectangular window, device
noise on, at least 3 seeded runs per point. For both columns, model independent,
identically distributed aperture errors with zero mean and rms `σ_t`,
independent of input phase and converter error. To first order
the expected jitter error power on the sine is `(2π·f_in·A_rms·σ_t)²`.
For `ENOB`/`SNDR`, simulate with an ideal clock. For each run compute `SNDR_dB = −10·log10(10^(−SNDR_ideal_dB/10) + (2π·f_in·σ_t)²)`.
Grade the mean corrected SNDR in dB and derive ENOB from that mean.
For SFDR, draw an independent Gaussian offset `Δt_n ~ N(0, σ_t²)` for each
sample and apply it to that sample's nominal instant (`n/f_S + Δt_n`). Use
independent clock and device-noise streams. Preselect at least three runs per
point with distinct seeds in each stream. Report each seed pair, `σ_t` and its SFDR.
Include all harmonics in each run's spur search. The point passes if the lowest
unrounded SFDR meets the applicable limit.

| Column | `f_S` | Points | `σ_t` (rms) |
|---|---|---|---|
| Target | 10 MS/s | those of the test-conditions table | 10 ps, the `Clock` target: 0.214 mV rms at `VREF` = 1.08 V |
| Stretch (`ENOB`, `SFDR`) | 25 MS/s | those of the test-conditions table | 5 ps, the `Clock` stretch: 0.267 mV rms at `VREF` = 1.08 V |

Both ENOB/SNDR limits apply to the stated random-clock model. Periodic or
phase-correlated timing errors require grading the sampled waveform with
that clock. Their rms timing error alone does not determine signal error power.

**Offset split.** The 20 mV of the offset row, at the converter input, is 15 mV
for the comparator and 5 mV for the sampling switch and everything else, added
linearly.

**Comparator pins and converter input.** The array and the comparator's input
capacitance divide the signal, so an error at the comparator pins is larger when
referred to the converter input, by `k = (C_s + C_in)/(a·C_top)`. For DR-0003's
segmented array, the ideal-switch study at `tt`, 27 °C and 1.20 V gives
`C_top` = 10.15312 pF and input-to-top-plate gain `a` = 0.851827 before wiring.
At `C_in` = 100 fF per pin, `k` = 1.1855 for the array alone and 1.3991 for
a source capacitance `C_s` of 12 pF including wiring. Grade noise, offset and
residual at the pin limits for each source. Extraction must re-derive the
transfer and load. [Comparator requirement](comparator-requirement.md)

**Comparator pin common mode.** The scope rows allow more than the
[comparator requirement](comparator-requirement.md) covers. With DR-0002's
switching and bottom-plate sampling, every bottom plate is on `VCM` at the first
decision, so each comparator pin has common mode `VCM + a·(VCM − Vin_cm)`, where
`Vin_cm` is the input common mode. With `VCM` = `VMID` ± 50 mV and
`Vin_cm` = `VCM` ± 50 mV this is `VMID` ± (1 + `a`)·50 mV = ± 92.6 mV at
`a` = 0.851827. At the proposed standard reference (`VREFN` = 0 V,
`VREFP` = `VDD`):

| `VDD` | Lowest | Highest |
|---|---|---|
| 1.08 V | 0.447 V | 0.633 V |
| 1.20 V | 0.507 V | 0.693 V |
| 1.32 V | 0.567 V | 0.753 V |

The range is 0.447 to 0.753 V. The comparator rows are requested only from 0.50
to 0.70 V, so they **are not qualified over this range**. Other reference levels
move the range with `VMID`. As later bits switch to the references, the common
mode also moves from its first-decision value by up to `a·|VCM − VMID|`
(42.6 mV). The move after the first bit alone is half that, 21.3 mV, more than
the 20 mV step the comparator requirement grades. These are ideal charge-conservation figures; switch
charge injection and routing are not included. [#28] owns closing the gap. No
converter result covers the full `VCM` and input tolerances until it is closed.

**Sampling rate.** Met at a point when the target values of `ENOB`, `SFDR` and
the no-mismatch `DNL`/`INL` rows pass there at that rate. This also holds for the
25 MS/s stretch rate, with the target column's 10 ps independent random jitter.

**Recorded timing misses.** No converter result exists, so the 25 MS/s stretch
and both `SFDR` columns are unproven at every PVT point. The limits stay; [#28]
tracks the repair.

- At 25 MS/s half a bit period is 1.538 ns (13 clocks) or 1.250 ns (16 clocks).
  The 2.0 ns comparator decision fits neither.
- The 2.29 ns decision-and-routing allowance assumes 50 % duty at 10 MS/s with
  16 clocks. At 55 % duty the strobe moves to 3.438 ns, leaving 1.981 ns, short
  of the 2.0 ns decision before any routing delay.
- At 45 % duty that strobe moves earlier, to 2.8125 ns. CDAC settling is graded
  only at 3.125 ns (50 % duty), so the 45 % case is open: neither a pass nor a
  miss ([DR-0003](decision-records/DR-0003-unit-capacitor-and-array.md)).

**Power.** `VDD` times the average supply current over at least 1024
conversions with the dynamic-row stimulus. External reference and clock sources
are excluded.

**Comparator noise** is referred to the converter input, so the attenuation of
top-plate parasitics counts against it. Noise is measured by transient noise on
the whole comparator; decision time with noise off, both polarities.

## Not rows of this specification

Walden figure of merit (it follows from the `ENOB` and power rows), comparator
kickback and input common-mode range (comparator requirement; coverage gap above,
[#28]), area efficiency, absolute maximum ratings, switch overvoltage stress
(unresolved: DR-0004's witness exceeds its assumed screen, [#28]), ESD and latch-up,
on-die decoupling, an internal reference, calibration and a serial interface.
None may be inferred from the rows above.
