# DR-0004: Input sampling method, switches and drive limits

- **Status**: proposed
- **Date**: 2026-12-29
- **Decided by**: Builder agent, issue #5; to be ratified by the route in
  `CLAUDE.md` (it sets drive limits, so it needs an EE and a market review)
- **Supersedes**: none
- **Related**: #1 (spec), DR-0002 (schedule and switching), DR-0003 (array),
  #6 (comparator requirement)
- **Evidence**: `sim/sampling-switch/records/20261229-062018-8da2249/record.md` (schematic
  level; "Limits of the evidence" below)

## Decision (proposed)

1. **Bottom-plate sampling.** The top plates are clamped to `VCM`; every bottom
   plate, dummy included, takes the input; the clamp opens first and the input
   switch 0.3 ns later. This is DR-0002's sampling state.
2. **Bootstrapped NMOS for the input switch and for the top-plate clamp**, one
   booster each per side (circuit and sizes: `BOOT` in
   `sim/sampling-switch/make_testbench.py`; 40 um switch and clamp, booster
   capacitor of 64 `cap_cmomi` units, about 1.08 pF).
3. **`VCM` = 0.5 V** (`VREF`/2), inside the 0.50 to 0.70 V range of
   `spec/comparator-requirement.md`; its 0.600 V nominal is not used.
4. **Sample window 25 ns** (DR-0002's four clocks at 160 MHz, 10 MS/s).

## Why bottom-plate

With the top plate as the sampling node, everything on it is part of the sampled
charge: switch junction capacitance, the comparator input and the array's own
parasitic, some of it voltage dependent, and the channel charge of a switch
whose source follows the input. The CDAC does not cancel the nonlinear part.
With bottom-plate sampling the clamp always opens at the same voltage (`VCM`),
so its charge does not depend on the input, and the top node returns to `VCM` by
the end of the conversion, so capacitance on it scales input and DAC alike (the
model's substrate shunt gives a gain of 0.85). The sibling `gf180-sar-adc`
moved from top-plate to bottom-plate sampling after its first converter run
missed INL, ENOB and SFDR
([DR-0014](https://github.com/2AMLogic/gf180-sar-adc/blob/main/spec/decision-records/DR-0014-bottom-plate-sampling.md)).
Top-plate sampling was **not** simulated here.

## Why bootstrapped

The transmission gate compared against it (40 um NMOS, 80 um PMOS) settles,
but distorts. Its on-resistance at -40 C and 1.08 V runs to 932 ohm (`ss`) near
0.6 V and varies 53 to 1 over the input range; the bootstrapped switch is at
most 41 ohm at any point and varies at most 1.8 to 1.

| Near-Nyquist tone, 50 ohm, 8.65 pF, all 45 points | Worst SFDR | Worst THD | Points meeting the 68.5 dB allocation |
|---|---|---|---|
| bootstrapped | 88.7 dB | -88.7 dB | 45 of 45 |
| transmission gate | 27.6 dB | -25.6 dB | 0 of 45 |

The allocation is the 0.25 mV rms that `spec/error-budget.md` (proposed) gives
sampling-switch distortion. At 200 ohm with 10.4 pF the bootstrapped switch
gives 84.3 dB SFDR and -83.7 dB THD at worst, also 45 of 45. A wider
transmission gate was not studied.

The clamp is bootstrapped because a plain NMOS to 0.5 V from a 1.08 V supply at
-40 C has almost no gate drive: in a single-corner debug probe (not a record)
the top node was still 0.25 V from `VCM` at the end of the window.

## Settling

Limit chosen here: residual <= **0.25 LSB** differential (0.488 mV) for a 2 V
differential step, at the end of the 25 ns window. Array capacitance range:
8.65 pF per side (DR-0003, model) +/- 20 %, that is 410 to 614 units. The
+/-20 % is **assumed**: the PDK gives no capacitor spread.

| Source ohm / units per side | Worst residual, bootstrapped | Points within 0.25 LSB |
|---|---|---|
| 50 / 410, 512, 614 | 0.012 mV | 45 of 45 each |
| 200 / 614 | 0.311 mV (`ss`, 1.08 V, 125 C) | 45 of 45 |
| 250 / 614 | 1.22 mV | **4 of 45** |
| 300 / 614 | 3.33 mV | **0 of 45** |
| 400 / 614 | 13.0 mV | **0 of 45** |

## Drive limits

| Pin | Limit | Basis |
|---|---|---|
| `VINP`, `VINN` | resistive source <= **200 ohm** per side, with up to 10.4 pF of array behind it | simulated; 250 ohm misses the settling limit |
| `VREFP` - `VREFN` | <= **1.0 V** (the range simulated); with `VREF` = `VDD` = 1.32 V one booster device exceeds the assumed 1.65 V `VDS` limit | simulated |
| `VREFP`, `VREFN` | total series resistance of source plus reference switch <= **580 ohm** for the MSB trial | **not simulated here**: DR-0003's 3 ns settling budget and `sim/cdac-settling`'s ideal resistive switches |
| `VCM` | no limit derived; assumed an ideal source | not simulated |

The input limit assumes the driver is a resistance with no capacitor at the
pin. A driver with a large capacitor at the pin and charge kickback from the
array is a different problem and was not analysed. The reference figure leaves
out reference charge draw between trials and decoupling. The split between the
reference source and its switch is open until the reference switches are sized.

## Device voltages

`|VGS|` against the 1.65 V of the process specification (Rev. 0.2, 2.1.1 and
2.1.2, at 125 C). That document gives no operating limit for `VGD`, `VDS` or
`VGB`; 1.65 V is **assumed** for all three.

Every booster device, both boosters, from a supply ramped from 0 V through ten
cycles, inputs 0 V, 1.0 V, a full-scale sine, and `VDD`:

| Quantity | Largest, inputs within 0 to 1.0 V | Largest, input = `VDD` | Against 1.65 V |
|---|---|---|---|
| `VGS` | 1.51 V | 1.50 V | **within the process limit**, all devices |
| `VGD` | 1.50 V | 1.48 V | within |
| `VDS` | 1.50 V | 1.67 V (cascode `n6`) | **over** only with input = `VDD` = 1.32 V |
| `VGB`, terminal | 2.15 V | 2.46 V | **over** on the switch, `n4`, `n8` of both boosters |
| `VGB` while the channel is off | 1.32 V | 1.39 V | within |

The terminal `VGB` miss is inherent: an NMOS passing an input above ground with a
grounded bulk has `VGB` = `VIN` + `VGS`. It occurs while the channel is
inverted, when the inversion layer screens the gate from the bulk and the oxide
sees about `VGS` or `VGD`. That is an argument, **not** a process rule: the
specification states no `VGB` limit. It is an **open reliability risk** to
resolve with the foundry's rules before tapeout. The sibling draft records the
same risk.

## Alternatives not chosen

- **Transmission gate input switch.** See "Why bootstrapped".
- **Top-plate sampling.** See above.
- **Cascode sized like the other booster devices (5 um against 5 um).** A
  single-corner probe gave 1.82 V of `VDS` on the cascode at turn-off. It is
  now 20 um, and the device that turns the gate off 1.5 um, so the gate and the
  cascode's source fall together.

## Limits of the evidence

Schematic simulation with ideal clock edges behind 200 ohm. Not included: a
non-overlap and timing generator; one input switch per array element (lumped
here); the reference and DAC switches and DR-0002's decode, which DR-0002
assigned to #5 and which **remain open**; comparator input capacitance and
kickback; layout and routing parasitics; mismatch and noise (so the kT/C and
jitter terms are not tested); junction voltages of drains and sources to bulk
(the booster's high nodes reach about VREF + VDD above a grounded substrate);
silicon reliability. The `cap_cmomi` model is unvalidated on this process.
