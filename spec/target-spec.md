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
| Resolution and input | 10 bit, fully differential, ±`VREF` full scale at input common mode `VMID`. Span: `VREF` ≤ `VDD` | — | RATIFIED (scope): resolution and full scale. proposed (design target): span, with the reference row (#5) |
| Sampling rate | ≥ 10 MS/s at every PVT point | ≥ 25 MS/s at `tt`, 27 °C, 1.2 V | proposed (design target) |
| ENOB near Nyquist | ≥ 9.0 bit (SNDR ≥ 56.0 dB), post-layout | ≥ 9.4 bit | proposed (design target) |
| SFDR | ≥ 66 dB | ≥ 72 dB | proposed (design target) |
| DNL / INL, no mismatch | \|DNL\| < 0.75 LSB, no missing codes; \|INL\| < 1.0 LSB, at every PVT point | \|DNL\| < 0.5 LSB | proposed (design target) |
| DNL / INL, 3σ mismatch | OPEN: same bounds intended, as totals including the systematic part; no capacitor mismatch model exists to grade them | — | OPEN (#3) |
| Offset error | \|offset\| ≤ 20 mV at 3σ, untrimmed | ≤ 8 mV | proposed (design target) |
| Gain error, 3σ mismatch | OPEN | — | OPEN (#3) |
| Gain error, systematic | OPEN; measured and reported at every PVT point | — | OPEN (#5) |
| Unit capacitor and array | OPEN. No MIM sizing carries over | — | OPEN (#3) |
| Reference and common-mode pins | External. 0 ≤ `VREFN` < `VREFP`; `VCM` = `VMID` ± 50 mV and within [`VREFN`, `VREFP`]. Span: `VREFP` ≤ `VDD`, `VREF = VDD` nominal. Source impedance OPEN | — | RATIFIED (scope): pins, ordering and `VCM` bounds. proposed (design target): span (#5). Impedance OPEN (#3, #5) |
| Input drive | External differential source; common mode `VCM` ± 50 mV, each pin within [`VREFN`, `VREFP`], so a differential peak `V_pk` also needs \|common mode − `VMID`\| ≤ (`VREF` − `V_pk`)/2. Source impedance and input capacitance OPEN | — | RATIFIED (scope). Impedance and capacitance OPEN (#3, #5) |
| Comparator requirement | Noise ≤ 0.50 mV rms referred to the converter input; decision ≤ 2.0 ns at 0.1 mV overdrive, and decision plus clock and output routing ≤ 2.29 ns | noise ≤ 0.30 mV rms | proposed (design target) |
| Clock | External, synchronous; duty 45–55 %, edges ≤ 2 ns, aperture jitter ≤ 10 ps rms. Ratio to the sampling rate OPEN | jitter ≤ 5 ps rms | proposed (design target); ratio OPEN (#4) |
| Active power (`tt`, 10 MS/s, 1.2 V) | ≤ 1.2 mW | ≤ 0.6 mW | proposed (design target) |
| Area | OPEN. No MIM area figure carries over | — | OPEN (#3) |

## Test conditions

`MOS5` is `mos_tt`, `mos_ss`, `mos_ff`, `mos_sf`, `mos_fs`. `T3` is −40, 27 and
125 °C. `V3` is 1.08, 1.20 and 1.32 V. `MOS5 × T3 × V3` is 45 points. "Both"
means the schematic netlist first and the netlist extracted from the committed
layout for signoff; only the extracted result settles the row.

| Row | Supply | Temperature | Corners | Load | Netlist |
|---|---|---|---|---|---|
| Supply | `V3` | `T3` | `MOS5`, `cap_typ` | per graded row | both |
| Resolution and input | `V3` | `T3` | `MOS5`, `cap_typ` | standard | both |
| Sampling rate | `V3`; stretch 1.20 V | `T3`; stretch 27 °C | `MOS5`; stretch `mos_tt`; `cap_typ` | standard | both |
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
that the bench states. Until #3 and #5 fix the allowed impedance, a
run is characterization and cannot pass a row.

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
unqualified until #5 reconciles this, either in the design or with a justified
terminal limit and a sweep at the claimed span. The performance rows keep
`VREF = VDD` as their proposed test condition and cannot pass before then.

**Resistors** use `res_typ`; a design that depends on one also runs `res_bcs`
and `res_wcs`.

**Capacitors.** Only `cap_typ` is run, because in this PDK every section of
`cornerCAP.lib` loads the same nominal models. Every result therefore assumes
**zero capacitor process spread and zero capacitor mismatch**, and says so
beside each linearity or matching figure. This is an absence of data, not a
demonstrated insensitivity.

**Linearity and gain.** Transition levels by bisection, noise off, no trim or
calibration.

**Dynamic rows.** Differential sine at `f_in = (2047/4096)·f_S`, −1 dBFS, 4096
consecutive codes after at least 512 discarded, rectangular window, device
noise on, at least 3 seeded runs per point, with an ideal clock. `SNDR` and
`ENOB` are graded on the mean `SNDR` after adding, in power, the error of a
jittery clock on the test tone (`2π·f_in·A_rms·σ_t`). `SFDR` is graded on the
simulated spectrum, so **the `SFDR` rows are ideal-clock characterization**:
they say nothing about spurs from clock jitter, whose spectrum is not defined.
The rate, points and jitter depend on the column graded:

| Column | `f_S` | Points | `σ_t` (rms) |
|---|---|---|---|
| Target | 10 MS/s | those of the test-conditions table | 10 ps, the `Clock` target: 0.214 mV rms at `VREF` = 1.08 V |
| Stretch (`ENOB`, `SFDR`) | 25 MS/s | `mos_tt`, `cap_typ`, 27 °C, 1.20 V | 5 ps, the `Clock` stretch: 0.297 mV rms at `VREF` = 1.20 V |

A part that passes a column still passes its `ENOB`/`SNDR` with the worst rms
jitter that column permits. This does not extend to `SFDR`.

**Offset split.** The 20 mV of the offset row, at the converter input, is 15 mV
for the comparator and 5 mV for the sampling switch and everything else, added
linearly.

**Comparator pins and converter input.** The array and the comparator's input
capacitance divide the signal, so an error at the comparator pins is larger when
referred to the converter input, by `k = (C_top + C_in)/(a·C_top)`, where `a` is
the array's transfer from input to top plate. For DR-0003's segmented array,
the ideal-switch study at `tt`, 27 °C and 1.20 V gives `C_top` = 10.15 pF
before routing and `a` = 0.851827. At `C_in` = 100 fF, `k` = 1.186.
[`comparator-requirement.md`](comparator-requirement.md) states its
noise, offset and residual bounds at the pins, divided by `k`. Extraction must
re-derive it.

**Sampling rate.** Met at a point when the target values of `ENOB`, `SFDR` and
the no-mismatch `DNL`/`INL` rows pass there at that rate. This also holds for the
25 MS/s stretch rate, with the target column's 10 ps.

**Power.** `VDD` times the average supply current over at least 1024
conversions with the dynamic-row stimulus. External reference and clock sources
are excluded.

**Comparator noise** is referred to the converter input, so the attenuation of
top-plate parasitics counts against it. Noise is measured by transient noise on
the whole comparator; decision time with noise off, both polarities.

## Not rows of this specification

Walden figure of merit (it follows from the `ENOB` and power rows), comparator
kickback and input common-mode range (#6 writes them), area efficiency,
absolute maximum ratings, switch overvoltage stress (#5), ESD and latch-up,
on-die decoupling, an internal reference, calibration and a serial interface.
None may be inferred from the rows above.
