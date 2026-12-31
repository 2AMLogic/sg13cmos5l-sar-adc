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

**Just opened, specification phase.** Nothing is designed yet, nothing has been
taped out, and nothing has been measured.

**Not here yet, and not being built yet:**

- **Everything.** There is no design schematic, RTL, netlist, layout or
  simulation result in this repo. `sim/smoke-pdk` and `layout/smoke` only
  check that the simulator and DRC deck run on the PDK.
- **The comparator.** This repo will not design one. It plans to use
  `sg13cmos5l-comparator`, a separate block being opened at the same time, by
  pinned reference. That block has no design yet either, so until it does this
  repo works against an ideal comparator and a written requirement.
- **A capacitor-mismatch result.** SG13CMOS5L has no MIM capacitor. Its two
  metal-oxide-metal capacitors have no corner or mismatch model in the PDK
  ([`cap_cmomi`](https://github.com/IHP-GmbH/IHP-Open-PDK/blob/dev/ihp-sg13cmos5l/libs.tech/ngspice/models/cap_cmomi.lib) says so itself). A 3-sigma linearity claim therefore cannot be made
  from this PDK today. Every linearity result will say what it assumed.
- **Calibration, an on-chip reference and a reference buffer.** `VREF` and the
  common-mode voltage come from outside. Trim or digital correction is
  considered only if the capacitor study (issue #3) shows it is needed.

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
