# DR-0003: Unit capacitor and CDAC array

- **Status**: proposed
- **Date**: 2026-12-28
- **Decided by**: Builder agent, issue #3; to be ratified by the route in
  `CLAUDE.md` (it sets the unit-capacitor row, so it needs an EE and a market
  review)
- **Supersedes**: none
- **Related**: #1 (spec), #4 and DR-0002 (switching), #5 (switches), #6
  (comparator requirement)

## Decision (proposed)

1. **Unit:** `cap_cmomi`, `l` = 4.2 um, `w` = 3.56 um, Metal1 to Metal4,
   `feed='double'`. Model 16.90 fF; drawn metal 6.0 x 4.2 um.
2. **Array:** 512 units per side, upper 4 bits thermometer (15 elements of 32
   units), lower 5 bits binary (16, 8, 4, 2, 1) and a 1-unit dummy. Switching
   is DR-0002's merged-capacitor scheme, unchanged in its levels.
3. **Proposed requirement at the budget's 1.08 V reference**, conditional on
   the settling reservation (measured only at the 50 % duty strobe, 3.125 ns;
   the allowed 45 % duty is open) and assumed matching model below: local random
   mismatch of this unit **sigma(C)/C <= 0.76 % (1 sigma)**. On its
   15 µm² active area that is a single-device area coefficient
   **A_C ≤ 2.9 %·µm**, rounded down using `sigma_u = A_C / sqrt(area)`.
   For a difference between two identical, independently varying units, the
   pair-referred coefficient is `sqrt(2) * A_C`. The derivation is below.
   Meeting this requirement still needs process or silicon evidence.
4. **No trim and no redundancy in the first design.** See "If matching is worse".

## Capacitor evidence

| Question | Result | Record |
|---|---|---|
| Model against size, metals, feed, temperature | Equals the Verilog-A formulas; no temperature dependence; no corner or mismatch data | `sim/mom-cap/model-table.md` |
| PDK DRC deck (not density, not antenna) | All 13 units clean, including the PCell's 2 x 2 um floor for both types | `layout/cap-units/drc_pdk.json` |
| Smallest gap between two units | 0.21 um between metal boxes (`Mn.b` for `cap_cmomi`, `Vn.b` for `cap_cmomf`). Abutting `cap_cmomi` units pass DRC only because their feed pads merge, which shorts them | same |
| Drawn unit against model | `cap_cmomi` mid unit: 16.93 fF at the finest grid and still falling slowly (about 16.3 fF extrapolated), against 16.90; other sizes and stacks 1.00 to 1.05 of model on a coarser grid. `cap_cmomf`: 0.63 to 0.79 of model up to 3.6 um square (mid unit 12.0 against 16.68 fF), 0.90 at 8.6 um | `layout/cap-units/comparison.md` |

Small `cap_cmomf` cells extract well below their model in both extractors (the
gap shrinks with size, as an edge effect would), so at unit size that model is
not a safe basis for a schematic design. `cap_cmomi` agrees with its
model within the solver's grid uncertainty of a few percent. Magic reads
`cap_cmomi` far lower (9.8 fF): it has no via walls, which carry much of this
cell's coupling.

`cap_cmomf` has the better footprint (14.5 against 27.4 um2 per unit with the
minimum gap, about 0.8 against 0.6 fF/um2 extracted). Revisit the choice if its
model is corrected or silicon favours it.

Both rest on an assumed stack: heights from the PDK's `d25` file, one
dielectric with eps_r = 4.1, ideal substrate plane, no TopMetal1, fill or
neighbours. The substrate figures of the field solve and Magic differ by about
a factor of two, so treat them as that uncertain.

The curated `klt drc --deck sg13cmos5l` also passed the units. It was not used
as the sign-off.

One candidate of each type (the mid units) was drawn, with other sizes and
stacks beside them.

### Wiring must not be counted twice

The `cap_cmomi` model's capacitance already covers the drawn cell, feed pads
included. Post-layout, keep the model for each unit and extract only the wiring
outside the recognition marker. Two present tool behaviours break this:

- `klt extract --parasitics` adds 7.5 and 6.0 fF to ground on the two terminals
  of the mid unit, from the device's own metal (field solve: 1.26 and 0.63 fF).
  [klayout-tools#11794](https://github.com/2AMLogic/klayout-tools/issues/11794).
- `klt extract` reports the marker box as `W` = 4.2, `L` = 6.0 um, not the
  drawn 3.56 and 4.2. Fed to the model that gives 23.4 fF, 39 % high.
  [klayout-tools#11789](https://github.com/2AMLogic/klayout-tools/issues/11789).

The model puts all substrate capacitance (2.94 fF) on MINUS. The field solve
finds less, on both terminals (PLUS 1.26, MINUS 0.63 fF). Connect MINUS to the
top plate: it is the lower of the two as drawn, and the model then errs high.

## Mismatch requirement: derivation

`sim/cdac/matching.py`, checked by `sim/cdac/test_matching.py`.

A side has N = 512 units. Weight i switches m_i units, so the differential
decision threshold after decisions s_i = +/-1 is, in LSB,
T = 256 * sum_i s_i (C_p,i / C_p,total + C_n,i / C_n,total). Code widths are the
gaps between neighbouring thresholds of the SAR search tree.

**Assumed, not PDK data:** each unit has an independent Gaussian relative error
sigma_u, so m units have sigma_u / sqrt(m). No gradient. To first order the
largest binary carry has sigma(DNL) = sigma_u * sqrt(511 / 2) LSB.

"3 sigma" is read as: at least 99.73 % of converters meet the bound at every
code. 20 000 drawn converters per point. DNL and INL are graded as
[target-spec.md](../target-spec.md) defines them, against the least-squares
best-fit line through the 1023 transitions
([record](../../sim/cdac/records/20261231-133042.json)). It supersedes the
static columns of the [previous record](../../sim/cdac/records/20261231-071157.json),
which used the end-point line: that gave 2.94 % for the segmented array's
INL < 1.0 limit, against 3.59 % on the specified fit.

Largest sigma_u:

The split row is an **ideal limit**: it assumes no capacitance on the internal
node. As drawn, with the model's substrate shunt, that array fails the DNL and
INL bounds with zero mismatch (see "Array comparison"). The binary and
segmented rows have no internal node; capacitance on their top node only scales
the input and the DAC alike.

| Array | Units per side | DNL < 0.75 | INL < 1.0 | DNL < 0.5 (stretch) | First run, superseded: INL <= 0.128 LSB rms |
|---|---|---|---|---|---|
| plain binary | 512 | 1.57 % | 1.81 % | 1.05 % | 0.51 % |
| **segmented 4 + 5** | 512 | 3.58 % | 3.59 % | 2.38 % | 1.05 % |
| split 5 + 4, bridge (ideal limit) | 48.1 | 0.39 % | 0.47 % | 0.26 % | 0.13 % |

The last column is the first run (`sim/cdac/matching.json`): 0.128 LSB rms at
-0.5 dBFS, all of the allocation given to mismatch. It is kept as evidence and
superseded as a limit by the section below. The static DNL and INL bounds alone
would allow 3.5 % (rounded down; DNL < 0.75 limits at 3.58 %).

## Revision at the budget's scale

`spec/error-budget.md` (proposed) gives CDAC mismatch and reference settling
0.25 mV rms together, at `VREF` = 1.08 V (LSB 2.109 mV) and a -1 dBFS tone. The
first run used 0.128 LSB and -0.5 dBFS. At the budget's tone, 1.0 % unit
mismatch in the segmented array gives 0.1197 LSB = 0.2525 mV rms at 99.73 %,
more than the whole allocation before any settling error.

The terms share the allocation linearly because both can depend on the signal.
The [earlier matching run](../../sim/cdac/records/20261229-034336.json)
assumed settling of 0.050 mV rms and left 0.200 mV for mismatch, giving the
segmented array a 0.79 % unit limit. DR-0005's `drive5` bench at 1.0 V
reference reached **0.056772 mV rms** at 3.125 ns in the worst of 45 corners
(`ss`, 1.08 V supply, 125 °C). The earlier split would spend 0.256772 mV
of the shared 0.250 mV.
[Settling reports](../../sim/cdac-switching/records/20261231-operating-grid-completion/README.md)

Reserve **0.0568 mV rms** for settling, rounding up the worst corner. That
leaves **0.1932 mV rms** for mismatch, or 0.09159 LSB at the budget's 1.08 V
reference. Repeating the 20,000-draw study at −1 dBFS with seed 3 gives:

| Array | Largest sigma_u, 0.09159 LSB rms at −1 dBFS |
|---|---|
| plain binary | 0.353 % |
| **segmented 4 + 5** | **0.765 %** |
| split 5 + 4, bridge (ideal limit) | 0.090 % |

The [matching record](../../sim/cdac/records/20261231-133042.json) gives the
conditional 0.76 % unit requirement (rounded down). Issue #16 owns review of
the joint 5 Ω reference / 2.5 Ω VCM drive condition and allocation at 1.0 V.
The reservation comes from the 50 % duty fixture only. The clock row allows
45 to 55 % duty, so at 10 MS/s and 16 clocks the earliest comparator strobe is
`0.45 × 6.25 ns` = **2.8125 ns**, and settling there is not measured (the
archived strobes are 3.125 and 3.5 ns). The 0.1932 mV mismatch share and the
0.76 % unit limit are therefore conditional on the 50 % fixture, with 45 %
open. At each proposed `VREF = VDD` span, #28 must measure the worst per-corner
settling rms at the earliest allowed strobe (and at 3.125 ns) with the
qualified source and extracted load. The mismatch allowance is then what the
limiting duty and corner leave of the 0.250 mV, regraded with that span's LSB.
A different clock ratio moves the earliest strobe to 45 % of its bit period.
The PDK supplies no mismatch distribution for a yield claim.

## Array comparison

| | plain binary | segmented 4 + 5 | split 5 + 4 |
|---|---|---|---|
| Units per side | 512 | 512 | 47 + bridge of 16/15 |
| Unit area per side (27.4 um2 each) | 0.0140 mm2 | 0.0140 mm2 | 0.0013 mm2 |
| Load at VIN, acquisition (model) | 8.65 pF | 8.65 pF | 0.58 pF |
| Load at the top plate, seen by the comparator (model) | 10.15 pF | 10.15 pF | 0.64 pF |
| MSB step to 0.1 LSB input-referred, 1 kohm MSB switch | 5.08 ns | 5.08 ns | 0.46 ns |
| Same, 500 ohm | 2.57 ns | 2.57 ns | 0.29 ns |
| Peak DNL / INL, model shunt, zero mismatch | 0 / 0 LSB | 0 / 0 LSB | **2.10 / 2.16 LSB (fails)** |
| Allowed sigma_u (proposed split at 1.08 V) | 0.35 % | 0.76 % | 0.09 % (ideal limit) |
| Capacitor area needed at equal A_C, relative | 4.7 | 1 | 6.7 (ideal limit) |
| Extra cost | none | thermometer decode in the switch drivers | non-unit bridge, internal-node parasitic |

Settling and input load: `sim/cdac-settling` (ideal resistive switches, no
reference impedance, model substrate capacitance on the top node). Acquisition
is DR-0002's sampling state: top plate clamped to `VCM`, every bottom plate,
dummy included, on `VIN`. DR-0002 defines no split array; its internal node is
taken as unclamped. The 1.5 pF between the two ports is the model's MINUS shunt
over 512 units. It also attenuates the sampled input at the top plate by 0.852,
so the 0.1 LSB settling band is that much narrower there.

**Segmented** wins: it has the binary array's area, load and settling and
accepts about twice the mismatch.

**Split is rejected.** Capacitance to substrate on its internal node shifts the
lower weights, and no gain correction removes it: 1 % of the lower array's
capacitance gives 0.14 LSB INL, 2 % gives 0.28, 5 % gives 0.69, 10 % gives 1.32. The bench's
nominal circuit (16/15 bridge, model shunt of 17.4 % per lower unit) gives
2.103 LSB peak DNL and 2.163 LSB peak INL with no mismatch at all, against
bounds of 0.75 and 1.0. The field solve's smaller figure for the same terminal,
3.7 %, gives 0.50 LSB DNL and 0.52 LSB INL, inside both bounds before
mismatch, so the nominal failure depends on which figure is right. A re-sized bridge could cancel a known
parasitic; that is not studied, and the bridge is not a unit capacitor. Even in
its ideal limit, for the same matching coefficient, the split array needs more
total capacitor area than the segmented array, not less.

## Consequences

- **Input load is large.** The source at `VIN` drives 8.65 pF per side. With
  four sample clocks (25 ns) and 7.6 time constants the whole sampling path
  needs about 380 ohm (#5).
- **The comparator's source capacitance is 10.15 pF**, above the 1 to 8 pF range
  first written in `spec/comparator-requirement.md` (#6). The array's attenuation, 1/0.852 =
  1.17 from input to top plate, also exceeds the "up to 1.1" first assumed
  there. With 100 fF of comparator input the referral is 1.1855 for the
  array alone and 1.3991 with the 12 pF source used to model wiring.
  The comparator requirement gives separate pin limits for each load.
- **Settling:** the ideal-switch estimate for the MSB path is about 580 ohm
  for 3 ns. DR-0005 measures the loaded, shared reference with the decode.
- A smaller unit lowers both, and tightens nothing in sigma terms, but raises
  sigma for the same A_C. The PCell floor (2 x 2 um, 3.6 fF) is the limit.
- DR-0005 implements the decode of DR-0002's upper four bits into 15 elements.

## If matching is worse than assumed

| Actual sigma_u of the unit | Effect | Action |
|---|---|---|
| <= 0.76 % | within proposed mismatch share at 1.08 V in the assumed model | verify settling and unit spread |
| > 0.76 to 3.5 % | outside proposed unit limit, within assumed-model static DNL/INL limits | regrade the shared budget; ENOB may fall short |
| > 3.5 % | approaches or exceeds the assumed-model static limits (DNL 3.58 %, INL 3.59 %) | regrade static linearity and evaluate calibration if it fails |

Four times the unit area would halve sigma_u if the area law holds, but costs
about 36 pF per side, so it is not the remedy. Capacitor trim is not either:
the PCell's smallest unit is 3.6 fF, far coarser than the error to correct. The
remedy would be digital weight calibration with redundancy (an extra trial or a
sub-radix weight), because a missing code cannot be repaired afterwards. DR-0002
has no spare trial, so that is a schedule change (#4).

## What only silicon can settle

- The unit's random mismatch and whether it follows an area law.
- Systematic gradients and edge effects across a 512-unit array, and the
  common-centroid pattern needed. This study models none.
- Absolute density and its die-to-die spread.
- Temperature and voltage coefficients (the models have neither).
- Substrate capacitance and coupling, dielectric absorption, and the effect of
  metal fill and TopMetal1 routing over the array.

## Not done here

No array layout, no array-level DRC or density, no extraction of routing, and no
post-layout linearity. Only TopMetal1 is free over a Metal1 to Metal4 array.
