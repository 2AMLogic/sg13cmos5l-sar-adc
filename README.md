# sg13cmos5l-sar-adc

A SAR analog-to-digital converter on the [IHP SG13CMOS5L](https://github.com/IHP-GmbH/IHP-Open-PDK/tree/dev/ihp-sg13cmos5l) open PDK,
designed by AI agents driving
[klayout-tools](https://github.com/2AMLogic/klayout-tools) and the open-source
flow — cocotb + Icarus and Yosys/OpenROAD on the digital side, xschem + ngspice
on the analog side.

It measures an analog voltage and returns a digital number, by comparing the
input against a capacitor array one bit at a time.

## Status

```
Area (measured, post-layout): not yet measured
Design stage: spec
```

<!-- The two fields above are correct as they stand for a repo where nothing is
     built yet, so there is nothing to fill in here — only to keep current. They
     are a fixed-location summary a chip-level integrator reads without parsing
     the prose below, so the keys, their spelling, and their order do not change.

     Area (measured, post-layout): the as-built area of a DRC-clean,
     LVS-matched layout, as a number with units (e.g. 1.059 mm²), taken from
     this repo's own committed measurement. Never a target, a plan, or an
     estimate — the ratified bound is the AREA row of the target-specification
     table below. Until a layout exists, the literal "not yet measured".

     Design stage: exactly one token, from this ladder, in order —
     spec | schematic-sim | layout-DRC-LVS-clean | extracted-verified | silicon
     — describing what this repo has produced and recorded evidence for, never
     what it is aiming at. One token; not a range, not a hedge, not prose. -->

The converter specification is under review. DR-0002 through DR-0005 record
the routed controller, capacitor study, sampling-switch characterization and
schematic CDAC switching results. Converter-level signoff is open.

**Integration status**

- **The comparator.** The design calls for a pinned `sg13cmos5l-comparator`.
  The converter model uses the input-referred requirements in
  [the comparator specification](spec/comparator-requirement.md).
- **A capacitor-mismatch result.** SG13CMOS5L has no MIM capacitor. Its two
  metal-oxide-metal capacitors have no corner or mismatch model in the PDK
  ([`cap_cmomi`](https://github.com/IHP-GmbH/IHP-Open-PDK/blob/dev/ihp-sg13cmos5l/libs.tech/ngspice/models/cap_cmomi.lib) says so itself). A 3-sigma linearity claim therefore cannot be made
  from this PDK today. Every linearity result will say what it assumed.
- **Calibration, an on-chip reference and a reference buffer.** `VREF` and the
  common-mode voltage come from outside. Trim or digital correction is
  considered if the capacitor matching evidence calls for it ([#28]).

## Built agent-native

Every specification, decision record, testbench, and line of documentation in
this repo is produced by AI agents working from a ratified spec and an
append-only evidence trail — not human-authored work that agents merely
assisted with. Verification is the product: every claim traces to a recorded
result. Where the agents hit friction with the open-source tooling — most often
[klayout-tools](https://github.com/2AMLogic/klayout-tools) — that friction gets
filed as a public issue against the tool itself, so the fix benefits everyone
using IHP SG13CMOS5L, not just this repo.

## Target specification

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

The rows mirror [`spec/target-spec.md`](spec/target-spec.md), which defines the
test conditions. Scope ratification takes effect on merge. `OPEN` identifies
requirements still to be set. [DR-0001](spec/decision-records/DR-0001-target-spec.md)
records the sources, arithmetic and review history.

Issue #1 takes this target spec through review. A separate EE reviewer and a
separate market reviewer, neither the author of the PR or of the design, read centrally pinned
instructions and record their reviews against the PR's current head; the
operator then ratifies, and the `2am/ratification` status turns green. The
review instructions are not stored in this repo, and a new push to the PR
starts the reviews over.

## Repo layout

```
design/        schematics (xschem)
flow/          synthesis + place-and-route (Yosys, OpenROAD)
layout/        physical verification (DRC/LVS) + its tooling; artifact locations set by the adopted flow
measurements/  silicon characterization (empty until tape-out)
rtl/           Verilog sources
sim/           analog testbenches + PVT corner results
spec/          ratified spec + decision records
verification/  cocotb testbenches
WORK_PLAN.md   snapshot of the current backlog
WORK_LOG.md    merged pull requests and closed issues
```

## License

Apache License 2.0 — see [LICENSE](LICENSE).
