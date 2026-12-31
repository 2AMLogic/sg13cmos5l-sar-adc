# DR-0002: Conversion schedule, clock ratio and CDAC switching

- **Status**: proposed
- **Date**: 2026-12-28
- **Decided by**: Builder agent, issue #4; to be ratified by the route in
  `CLAUDE.md` (it sets the Clock row, so it needs an EE and a market review)
- **Supersedes**: none
- **Related**: #1 (target spec), #28 (qualification of the proposed clock ratio),
  #3 (array), #5 (switches), #6 (comparator requirement);
  [sg13g2-sar-adc#36](https://github.com/2AMLogic/sg13g2-sar-adc/issues/36)

## Decision

### 1. Sixteen clocks per conversion

| Clock | Cycles | Controller outputs | What happens |
|---|---|---|---|
| 0 to 3 | 4 | `sample_en` = 1 | the array tracks the input; sampled as `sample_en` falls |
| 4 to 13 | 10 | `dac` = trial word, MSB first | one bit per clock; `cmp` is captured at the edge that ends the cycle |
| 14 | 1 | `valid` = 1, `data` = result | output; `ready` must be high |
| 15 | 1 | idle | `start` is taken; next conversion opens |

`start` and `ready` are held high for continuous conversion. The clock is
16 × the sample rate: **160 MHz at the proposed 10 MS/s target**. A bit
cycle is 6.25 ns. The comparator strobe is
assumed to be the falling edge (50 % duty), so switching and settling get the
first half and the decision, routing and capture the second.

**The pinned RTL does not implement this yet.** At `dbcd809` `sample_en` lasts
one clock and a back-to-back conversion takes 13. The missing piece is a
sample-length parameter, filed as
[sg13g2-sar-adc#36](https://github.com/2AMLogic/sg13g2-sar-adc/issues/36).
When it lands, the pin moves and `flow/run.py` is re-run into a new record.

### 2. Merged-capacitor (`VCM`-based) switching, both sides every trial

Differential array of capacitors 256, 128, ... 1 units plus a 1-unit dummy per
side (512 units). Call the capacitor of weight 2^(i-1) capacitor `i`,
i = 1 to 9. While `sample_en` is high both top plates are on `VCM`, every P-bank
bottom plate (dummy included) is on `VINP` and every N-bank bottom plate is on
`VINN`. During the trials every bottom plate starts at `VCM`; the dummies stay
there.

**The comparator connection is crossed:** its non-inverting input is the N-bank
top plate and its inverting input is the P-bank top plate, so
`cmp = (VtopN > VtopP)`. Bottom-plate sampling inverts the input on the top
plates: `VtopP - VtopN = -(VINP - VINN) + sum(w_i (VbotP_i - VbotN_i)) / 512`.
The crossover removes that inversion, and the DAC level is the sum term.
Full scale is a differential input of -VREF to +VREF, with VREF =
`VREFP - VREFN`, and one code is VREF/512.

The switch drivers read only `dac`, gated by the trial phase:

| Condition for capacitor `i` | P side | N side |
|---|---|---|
| `dac[i-1:0] == 0` (not yet decided) | `VCM` | `VCM` |
| some bit of `dac[i-1:0]` set and `dac[i] == 1` | `VREFP` | `VREFN` |
| some bit of `dac[i-1:0]` set and `dac[i] == 0` | `VREFN` | `VREFP` |

During a trial the lowest set bit of `dac` is the bit under trial, so "a lower
bit is set" means "bit `i` is already decided". `dac[0]` drives no capacitor:
the last decision switches nothing. `cmp` = 1 means the input is above the DAC
level, as in `rtl/models/comparator_ideal.v`.
`verification/check_mcs_drive.py` runs the binary search with each comparison
taken from the top-plate voltages that the sampled charge and these switch states
make, and recovers all 1024 codes. That is ideal charge conservation, not a
circuit result.

The decode is switch-driver logic outside the synthesized sequencer. DR-0005
implements the trial gate and records checks for non-overlap and extra edges
when `dac` changes (#16).

## Why

- **Four sample clocks.** One clock at 160 MHz is 6.25 ns, and at 13 clocks and
  130 MHz it is 7.7 ns. Settling to half an LSB needs about 7.6 time constants.
  The sibling's draft
  ([sg13g2-sar-adc PR #5](https://github.com/2AMLogic/sg13g2-sar-adc/pull/5),
  not merged) estimates 21.8 ns for a 7.16 pF array behind 400 Ω, on a MIM
  process. The array here is not chosen (#3) and nothing has been simulated
  (#5), so this is an **assumed** load, used only to choose the longer window.
- **Both sides every trial.** The input common mode of the comparator stays at
  `VCM` when `VCM` = `VMID` and the input common mode equals `VCM`. Otherwise it
  is offset at the first decision and moves toward the value set by `VMID` as
  bits switch ([derivation and limits](../target-spec.md#test-conditions),
  [#28](https://github.com/2AMLogic/sg13cmos5l-sar-adc/issues/28)). One-side-at-a-time switching moves it, and
  [sky130-sar-adc DR-021](https://github.com/2AMLogic/sky130-sar-adc/blob/main/spec/decision-records/DR-021-near-full-scale-common-mode-droop-resolution.md)
  (proposed) records the droop near full scale.
- **Merged-capacitor rather than complementary switching.** Driving P from
  `dac` and N from its inverse would also hold the common mode, with no decode
  and no `VCM` switches, but needs twice the units per side. With no capacitor
  matching data, the area and input load of that are the larger risk. #3 may
  overturn this.

## Alternatives not chosen

- **13 clocks (the RTL as pinned), 130 MHz.** No RTL change, but a one-clock
  sample window.
- **Widen the window outside the controller** by decoding `sample_en`, `busy`
  and `valid`. A combinational decode of state bits can glitch after the
  sampling instant.
- **Asynchronous bit timing.** Not the controller being reused.

## What the timing evidence covers

`flow/records/20261228-dbcd809` analyses the **pinned 13-clock controller** at
6.25 ns, at the three 1.2 V library corners, with assumed boundary delays:
1.5 ns on every input but `cmp` and on every output, and `cmp` arriving 1.5 to
4.825 ns after the rising edge (3.125 ns strobe plus the 1.7 ns decision draft).
Setup and hold pass at all three. The `cmp` arrival is the sensitive number:

| Latest `cmp` arrival | Setup slack slow / typ / fast (ns) |
|---|---|
| 4.825 ns | 0.594 / 0.870 / 1.044 |
| 5.125 ns (2.0 ns decision) | 0.294 / 0.570 / 0.744 |
| 5.575 ns (2.0 ns plus 0.45 ns routing, as in PR #10's budget) | **-0.156** / 0.120 / 0.294 |

So the comparator decision plus the routing to the controller must fit in about
2.29 ns after the strobe at the slow corner. The comparator requirement from
#6 uses this limit. No 400 MHz (25 MS/s stretch) claim is
made: the slow-corner fmax in this record is 176.8 MHz.

## Consequences

- The integrator supplies a 160 MHz clock and `VREFP`, `VREFN` and `VCM`.
- Issue #4 characterized the pinned controller. Issue #28 tracks adopting
  the required sample length and rerunning synthesis, routing and timing to
  qualify the implemented clock ratio.
