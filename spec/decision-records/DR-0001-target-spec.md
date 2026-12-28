# DR-0001: Target specification of the ten-bit SAR ADC on IHP SG13CMOS5L

- **Status**: proposed
- **Date**: 2026-12-28
- **Decided by**: Builder agent, issue #1. Ratification follows `CLAUDE.md`: an
  EE review and a market review on the PR head (this record changes spec rows),
  then the operator. The author performs none of these.
- **Supersedes**: none
- **Superseded by**: none
- **Related**: [`spec/target-spec.md`](../target-spec.md),
  [`calc.py`](../dr-0001-support/calc.py), issues #2 to #6

## Context

`README.md` held a 13-row DRAFT table, much of it taken from
`sg13g2-sar-adc`, whose draft
([PR #5](https://github.com/2AMLogic/sg13g2-sar-adc/pull/5), head `a5228a1`,
unmerged when read) uses a MIM capacitor. SG13CMOS5L has no MIM capacitor.

## Decision

Propose the table in [`spec/target-spec.md`](../target-spec.md), mirrored in
`README.md`. No row is ratified by this text. Rows marked `proposed (scope)`
are offered for ratification, including the stated parts of the two rows that
still have an open impedance. Design targets and OPEN rows are not.

## Evidence

### Arithmetic

`python3 spec/dr-0001-support/calc.py` prints every derived figure used below.
No capacitor figure from any process enters it.

**Noise and distortion budget.** Taken at the smallest LSB (`VREF` = 1.08 V,
2.109 mV) with the −1 dBFS stimulus (322.7 LSB rms). `SNDR ≥ 56.0 dB` allows
0.422 LSB (0.890 mV) rms beyond ideal quantization. Combined root-sum-square,
which treats the terms as independent; a spur is deterministic, so this is an
allocation, not a prediction.

| Term | Target (56.0 dB, 10 MS/s) | Stretch (58.35 dB, 25 MS/s) |
|---|---|---|
| Total | 0.422 LSB | 0.263 LSB |
| Comparator | 0.50 mV = 0.237 LSB | 0.30 mV = 0.142 LSB |
| Jitter at `f_in` = `f_S`/2 | 20 ps = 0.203 LSB | 5 ps = 0.127 LSB |
| One spur at the `SFDR` value | 66 dB = 0.162 LSB | 72 dB = 0.081 LSB |
| Left for kT/C, reference and other distortion | 0.234 LSB | 0.162 LSB |

kT/C stays within 0.05 LSB if the array is at least 988 fF per side. That is a
requirement #3 should check, not an array choice.

### Public sources

| Source | Figures used |
|---|---|
| [TI ADS7884 datasheet](https://www.ti.com/lit/ds/symlink/ads7884.pdf) (10 bit, 3 MS/s, SLAS567, read 2026-12-28) | DNL, INL ±0.8 LSB max, no missing codes; offset and gain error ±1 LSB max; SINAD 60 dB min, SFDR 81 dB typ, both at 100 kHz |
| [TI ADC10040 datasheet](https://www.ti.com/lit/ds/symlink/adc10040.pdf) (10 bit, 40 MS/s, SNAS224M, read 2026-12-28) | DNL ±0.9, INL ±1.0 LSB max; SINAD 57.8 dB min at 19 MHz; SFDR −74.3 dBc limit excluding HD2 and HD3, HD3 −66.7 dBc limit |
| Liu et al., "A 10-bit 50-MS/s SAR ADC with a monotonic capacitor switching procedure", JSSC 45(4), 2010, [doi](https://doi.org/10.1109/JSSC.2010.2042254) | 0.13 µm, 1.2 V, SNDR 57.0 dB, 0.826 mW at 50 MS/s. Figures as tabulated in the sibling's DR-0001; the paper was not re-read for this record |

These show what has been built, on other processes and mostly other
capacitors. None shows that this design can do it on SG13CMOS5L.

### PDK

Read at IHP-Open-PDK `266cbed6` (`v.0.4.0`); #2 fixes the pin.
[`cornerCAP.lib`](https://github.com/IHP-GmbH/IHP-Open-PDK/blob/266cbed6138836b16a0e19f3728d1f515007870a/ihp-sg13cmos5l/libs.tech/ngspice/models/cornerCAP.lib)
states that neither `cap_cmomi` nor `cap_cmomf` has a characterised corner or
mismatch spread and that every section maps to the same nominal models.
`cornerMOSlv.lib` is a link to the SG13G2 file, with `mos_tt`, `mos_ss`,
`mos_ff`, `mos_sf`, `mos_fs` and a `_mismatch` form of each.

## The 13 draft rows

| Draft row | Outcome | Reason |
|---|---|---|
| Supply | kept | Scope choice; the `sg13_lv` devices are the 1.2 V core devices. The [process specification](https://github.com/IHP-GmbH/IHP-Open-PDK/blob/266cbed6138836b16a0e19f3728d1f515007870a/ihp-sg13cmos5l/libs.doc/doc/SG13CMOS5L_os_process_spec.pdf) limit of `VGS` ≤ 1.65 V at 125 °C (as quoted in #5) is above 1.32 V. |
| Resolution and input | kept | Scope choice. |
| Sampling rate | kept; stretch changed | ≥ 10 MS/s is a design target (published 10 bit SARs run faster, above). Settling with a MoM array is not derived (#4, #5). The stretch is now stated at `tt`, 27 °C, 1.2 V, as the sibling draft does. An unqualified 25 MS/s had no basis. It also does not fit a 2.0 ns decision (below). |
| ENOB near Nyquist | kept | 1 dB under the Liu figure and 1.8 dB under the ADC10040 minimum. Stretch 9.4 bit (58.35 dB) is above Liu. |
| SFDR | kept | A 66 dB spur takes 15 % of the error power. The ADC10040's HD3 limit is 66.7 dBc; the ADS7884's 81 dB is at 100 kHz and not comparable. |
| DNL / INL, no mismatch | kept | Inside the ±0.8 to ±1.0 LSB datasheet limits for DNL; INL 1.0 matches the ADC10040 and trails the ADS7884. |
| DNL / INL, 3σ mismatch | kept OPEN | No mismatch data (#3). |
| Unit capacitor and array | kept OPEN | The MIM sizing does not apply (#3). |
| Reference and common-mode pins | changed | Levels now stated (sibling draft's conditions). Impedance stays OPEN: it depends on the array. |
| Comparator requirement | changed | See below. |
| Clock | changed | Jitter, duty and edge added; ratio stays OPEN (#4). Jitter 20 ps is the budget term above; duty and edge values are assumed, from the sibling draft. |
| Active power | kept | 234 fJ/conversion-step at ENOB 9.0, far above Liu's part, so it is loose on purpose. The array's switching energy is unknown until #3. |
| Area | kept OPEN | Depends on capacitor and array (#3). |

**The two linearity rows.** The no-mismatch bounds equal the intended totals.
Passing that row at its limit leaves no room for mismatch, so it is a necessary
gate, not evidence of margin. #3 must split each bound into a systematic and a
mismatch share. The sibling draft's split (0.25 and 0.30 LSB systematic for DNL
and INL) is a starting point, not adopted here.

## Added rows

| Row | Value and reason |
|---|---|
| Offset error | ≤ 15 mV 3σ untrimmed, stretch 8 mV: the [comparator draft](https://github.com/2AMLogic/sg13cmos5l-comparator/blob/6934c0f6deb740b660665e6f09937ad609ea0be9/README.md)'s own offset figures, on the assumption that comparator offset dominates the converter's. That is 7.1 LSB at 1.08 V, far looser than the ADS7884's ±1 LSB: a user needs system calibration. It does not clip a −1 dBFS tone (117 mV headroom). Sampling-switch residual must fit inside the same 15 mV. |
| Gain error, 3σ mismatch | OPEN (#3). It depends on the array topology (a split or bridge array adds a ratio a binary array does not have) and on mismatch data that does not exist. |
| Gain error, systematic | OPEN (#5). It depends on the sampling method and the top-plate parasitics. No bound is derived yet. The ADS7884's ±1 LSB total is a market reference only. A separate row follows [gf180 DR-0012](https://github.com/2AMLogic/gf180-sar-adc/blob/main/spec/decision-records/DR-0012-gain-error-deterministic-vs-mismatch.md) (proposed), which found a mismatch-only gain row leaves the deterministic term unbounded. |
| Input drive | Levels from the sibling draft. Impedance and capacitance OPEN. |

**Stretch values.** 25 MS/s, SFDR 72 dB, DNL 0.5 LSB, 0.30 mV rms, 0.6 mW and
9.4 bit carry over from the draft table (sibling draft). The arithmetic above
covers 9.4 bit, 72 dB, 0.30 mV and the 5 ps jitter that goes with them. A
stretch value binds nothing.

## Comparator figures

Two drafts disagree: this README had 0.50 mV rms and 1.7 ns (from the sg13g2
ADC draft); `sg13cmos5l-comparator` drafts 1.0 mV rms and 2.0 ns.

**Noise: this block asks for 0.50 mV rms.** The comparator draft's 1.0 mV does
not meet this block's ENOB target even with every other term zero: it alone
gives 55.29 dB at `VREF` = 1.08 V and 55.94 dB at 1.20 V, under 56.0 dB.
0.50 mV is one allocation that closes the table above, not the only one; the
ceiling with nothing else present is 0.890 mV. The sibling comparator design
reports 1.305 mV rms grid mean (as quoted by the comparator README), so this is
a known risk. #6 files the requirement and may re-allocate by a new record.

**Decision time: this block takes 2.0 ns, looser than the previous 1.7 ns.**
At 10 MS/s half a bit period is 3.125 ns with 16 clocks per conversion and
3.846 ns with 13, leaving 1.1 to 1.8 ns for logic after 2.0 ns. The 1.7 ns
figure was borrowed and nothing here requires it. Neither value fits a
half-period at 25 MS/s, so the stretch rate needs a faster comparator or a
different schedule. Half-period DAC settling and the logic delay are
assumptions until #4 and #5.

## Alternatives considered

- **Ratify the DRAFT table as it stood**: it had no test conditions and no
  offset or gain rows.
- **Adopt the comparator draft's 1.0 mV**: does not close the ENOB budget.
- **Relax ENOB to suit 1.0 mV**: 9.0 bit is what the published parts support
  as a floor; relaxing it to fit an unbuilt comparator is premature.
- **Borrow the MIM unit capacitor or a `cap_cmim` mismatch constant**: another
  process's device.
- **A provisional assumed MoM mismatch spread for the 3σ row**: no cited source
  for one yet. #3 may propose it, labelled assumed.

## Consequences

- The table can guide #3 to #6 before any performance row is ratified.
- No 3σ linearity or mismatch gain claim is possible until #3.
- No dynamic or rate row can pass until the drive impedances are fixed.
- The comparator sibling is asked for twice its drafted noise performance.
