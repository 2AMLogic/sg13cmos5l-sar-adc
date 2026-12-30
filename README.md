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

## Target specification (DRAFT — engineering to ratify, see issue #1)

| Parameter | Target | Stretch | Source of the draft |
|---|---|---|---|
| Supply | 1.2 V ± 10 % (`sg13_lv` devices), −40 °C to 125 °C | — | [sg13g2-sar-adc](https://github.com/2AMLogic/sg13g2-sar-adc); the two PDKs share these MOS models |
| Resolution and input | 10 bit, fully differential, ±`VREF` with `VREF` ≤ `VDD` | — | sg13g2-sar-adc |
| Sampling rate | ≥ 10 MS/s at every PVT point | ≥ 25 MS/s | sg13g2-sar-adc draft; settling must be re-derived with the MoM array |
| ENOB near Nyquist | ≥ 9.0 bit (SNDR ≥ 56.0 dB), post-layout | ≥ 9.4 bit | sg13g2-sar-adc draft |
| SFDR | ≥ 66 dB | ≥ 72 dB | sg13g2-sar-adc draft |
| DNL / INL, no mismatch | \|DNL\| < 0.75 LSB, no missing codes; \|INL\| < 1.0 LSB, at every PVT point | \|DNL\| < 0.5 LSB | sg13g2-sar-adc draft |
| DNL / INL, 3σ mismatch | OPEN: same bounds intended, but the PDK has no capacitor mismatch model to grade them with | — | issue #3 |
| Unit capacitor and array | OPEN. The sibling's MIM sizing does not carry over | — | issue #3 |
| Reference and common-mode pins | External. Allowed source impedance OPEN; it follows from the array size | — | issues #3 and #5 |
| Comparator requirement | Input-referred noise ≤ 0.50 mV rms; decision ≤ 1.7 ns at 0.1 mV overdrive | noise ≤ 0.30 mV rms | [sg13g2-sar-adc PR #5](https://github.com/2AMLogic/sg13g2-sar-adc/pull/5), a design target there; re-derive in issue #6 |
| Clock | External. Ratio to the sampling rate OPEN (sibling draft: 16×) | — | sg13g2-sar-adc PR #5; issue #4 |
| Active power (`tt`, 10 MS/s, 1.2 V) | ≤ 1.2 mW | ≤ 0.6 mW | sg13g2-sar-adc draft; excludes the external reference |
| Area | OPEN. The sibling's ≤ 0.08 mm² assumes MIM capacitors | — | issue #3 |

Every row is a draft. A target taken from a sibling block is a starting point, not
a result: no row has been simulated in this repo. `OPEN` means there is no
defensible number yet.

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
