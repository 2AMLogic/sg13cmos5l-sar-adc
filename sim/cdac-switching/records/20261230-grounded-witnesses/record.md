# Grounded-bulk regression witnesses

These runs repeat three points of the circuit at `3654816`, before changing the input-device wells. Its `core.spice` SHA-256 is `e5708ec43b27d36be11b9775e64addcc69aa1b65fd2a2f7ec06a5ffbf9888af4`. All three local ngspice 47 transients completed the startup and the three graded conversions at a 6.25 ns clock. All include the split input devices, VCM boosters, parking switches, reference switches and clamps.

| Bench | Corner | Input switch P t01 peak ∣VGB∣ (V) | Input booster P n8 peak ∣VGB∣ (V) | Parking PMOS P b4 peak ∣VGS∣ (V) | Max plates with simultaneous paths |
|---|---|---:|---:|---:|---:|
| drive | ff, 1.32 V, −40 °C | 2.12078 | 2.12078 | 1.55828 | 0 |
| drive | ss, 1.32 V, 125 °C | 2.13002 | 2.13002 | 1.50391 | 0 |
| vcm50 | ff, 1.32 V, −40 °C | 2.12140 | 2.12140 | 1.71030 | 34 |

The source resistances are 10 Ω per reference with 5 Ω on VCM for `drive`, and nominally ideal references (1 mΩ) with 50 Ω on VCM for `vcm50`. The conduction monitor uses 0.25 V overdrive to either channel terminal. The complete set of repeated tuples is listed above. All other tuples are absent from this regression subset. The [prior settling grid](../20261230-fanout-sized-grid/record.md) holds the 45-corner results for these benches and their 12.5 ns settled reference.

## Reproduce

Use the [pinned PDK and compiled OSDI modules](../../../README.md#setup-linux-x86_64). Run from the repository root with `PDK_ROOT` set. Each archived request selects exactly one corner.

```bash
record=sim/cdac-switching/records/20261230-grounded-witnesses
work=sim/build/grounded-witnesses
mkdir -p "$work"
for deck in core drive vcm50; do
    git show "3654816:sim/cdac-switching/testbench/$deck.spice" > "$work/$deck.spice"
done
for point in drive-ff--40-1.32 drive-ss-125-1.32 vcm50-ff--40-1.32; do
    gzip -dc "$record/requests.json.gz" | jq --arg p "$point" '.[$p]' > "$work/$point.json"
    klt sim "$work/$point.json" --report-out "$work/$point.report.json"
done
python3 "$record/witnesses.py"
```

The [refined DONE probe](handover.md) adds 1 ps PWL breakpoints 300 to 1100 ps after entry to DONE for codes 512 and 341. Each table reports the span between flagged samples and the separation of their enclosing clear samples. The two overdrives and both channel terminals are evaluated at the same witness sample.

After code 512, the refined simulation still flags 34 unique plates. On P b4 the input/VREFN pair spans 123.53 ps of flagged samples at a plate potential of −0.289 V, bracketed by clear samples 123.94 ps apart. After code 341, the finer sampling resolves 18 unique plates (nine in the earlier probe). The P t06 input/VCM flag spans 15.71 ps across 80 samples, with clear samples 16.29 ps apart. At its witness both paths have 0.329 V of overdrive and the plate is at +0.208 V. The enclosing clear samples bound the interval containing that excursion. The span measures only the separation of observed flagged samples. The largest P b4 parking-PMOS |VGS| is 1.71947 V on the refined run. All three resolutions put that control over the 1.65 V rating.

```bash
python3 sim/cdac-switching/handover.py generate "$work/fine" --refine
cp "$work/core.spice" "$work/fine/core.spice"
python3 sim/cdac-switching/locate.py run "$work/fine"
python3 sim/cdac-switching/handover.py grade "$work/fine"
```
