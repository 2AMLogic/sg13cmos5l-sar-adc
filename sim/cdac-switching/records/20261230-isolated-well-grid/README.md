# Reproducing the isolated-well CDAC measurements

The [settling record](settling.md), [direct switch and drive measurements](switches.md), [refined hot dummy timing](gap-probe.md), [refined DONE waveform readings](handover.md), [MSB switch resistances](msb-ron.txt) and [input step and tone regression](input/graded.md) use the proposed isolated-well input and limited clamp and VCM boost. Source impedances are resistors with no external decoupling. Both references share their respective source with every element and both sides of the array. VCM is also shared with the clamps and the VCM boosters.

Circuit SHA-256 `aa71bf28d152c69505bd1aeaf427d8390f379bce6f00afa06daaef7886e267e1`. Each compressed CDAC report contains the original KLT report envelopes for the measured PVT tuples. Every envelope identifies the top deck, included circuit, PDK/model section, OSDI modules and engine. The analog measurements were made with local KLT 0.9.2.dev111+g978f7464fae1 and ngspice 47. Local dispatch under CPU contention allowed up to 3600 seconds wall time per corner. The bench clocks, integration settings, strobe times and electrical grading limits were identical across the shards. The run tables enumerate the available tuples and name every missing or invalid point. The [interrupted attempts](interrupted.md) retain native error reports and identify completed retries. The clock period is 6.25 ns in the fast decks and 12.5 ns in the same-circuit ideal-source reference. Both use a 0.25 ns controller delay. VREF is 1.0 V with VCM at 0.5 V. Ideal sources use 1 mΩ for numerical purposes.

The pinned SG13CMOS5L `cornerMOSlv.lib` links to the shared low-voltage MOS library, so KLT reports its resolved path under `ihp-sg13g2`. Its SHA-256 is `03d505847c880d233b341be115a1e5460edf4d8e9b3e8a7df791a52fa4455d67`. The capacitors use the SG13CMOS5L `cornerCAP.lib` (SHA-256 `6813c423f6669bf03f0e7fddda5f032ba6ec7e94b6ed1c4bf117311ed0cdb1d1`) and the `cap_cmomi` OSDI model.

## Regrade the archived results

From the repository root:

```bash
cdac=sim/cdac-switching
record=$cdac/records/20261230-isolated-well-grid
python3 "$cdac/grade.py" "$record"
python3 "$cdac/switch_grid.py" grade "$record" --benches ref0 drive5 drive ref400 ref1000 vcm50
python3 "$cdac/input_probe.py" grade "$record/input"
```

The input regression retains the original tone report and three native single-corner retry envelopes in `input/tone.retries.json.gz`. The grader accepts a replacement only for a failed tuple on the same generated deck.

The fast requests measure 666 analog switch and booster MOS instances, all four terminal pairs per device and both directions of the 82 active-high per-element drive signals (`en_in`, `en_cm`, `en_hi` and `en_lo`). Maxima cover the whole transient, including startup. The parking monitor sums per-plate violations at reset and in the sample, DONE and IDLE states. The overlap monitor counts plates with multiple conductive paths at each solver step. A path conducts when a MOS gate has more than 0.25 V of overdrive to either channel terminal. The two transistors of the parking transmission gate and the split bootstrapped switch all lead to the same input. The dummy has input and VCM paths. The 126 first-trial measurements cover 42 plates for each of three graded conversions. Positive clamp separation measures each split sampling switch's release after its side's top-plate clamp releases.

## Repeat the simulations

Use the [pinned PDK and OSDI modules](../../../README.md#setup-linux-x86_64), set `PDK_ROOT` to its absolute path, and use an empty work directory. The commands below generate and run the full ideal, finite and settled-reference grids locally. Each fast request includes the same settling, switch and edge measurements. To repeat a control at an individual tuple, select that one member of each of the three corner axes in its generated request and leave the circuit and bench decks unchanged.

```bash
work=sim/build/isolated-well-replay
python3 "$cdac/switch_grid.py" generate "$work"
for bench in slow ref0 drive5; do
    klt sim "$work/$bench.request.json" --backend local-parallel --max-workers 4 --timeout-s 3600 \
        --report-out "$work/$bench.report.json.gz"
done
python3 "$cdac/grade.py" "$work"
python3 "$cdac/switch_grid.py" grade "$work" --benches ref0 drive5

# The measured high-resistance reference controls. Each has ideal VCM.
for bench in ref400 ref1000; do
    jq '.corners.process |= map(select(.name=="ss")) |
        .corners.temperature_c=[-40] | .corners.supply_v.vdd=[1.08]' \
        "$work/$bench.request.json" > "$work/$bench-one.json"
    klt sim "$work/$bench-one.json" --report-out "$work/$bench.report.json.gz"
done

python3 "$cdac/handover.py" generate "$work/fine" --refine
python3 "$cdac/locate.py" run "$work/fine"
python3 "$cdac/handover.py" grade "$work/fine"
python3 "$cdac/msb_ron.py" "$work/msb"

python3 "$cdac/input_probe.py" generate "$work/input"
for bench in step tone; do
    klt sim "$work/input/$bench.request.json" --backend local-parallel --max-workers 4 \
        --report-out "$work/input/$bench.report.json.gz"
done
python3 "$cdac/input_probe.py" grade "$work/input"
```

## Repeat just the outstanding operating-grid points

`remaining.tsv` lists the exact outstanding tuples for the settled reference, ideal and proposed finite-source grids. After generating the decks in `$work`, the following Bash loop runs those tuples individually. The reports keep the same generated circuit and measurement identities. A bench archive can contain a JSON array of individual native report envelopes. Duplicate PVT tuples are rejected during grading.

```bash
mkdir -p "$work/remaining"
tail -n +2 "$record/remaining.tsv" |
while IFS=$'\t' read -r bench process temperature vdd reason; do
    point="$bench-$process-$temperature-$vdd"
    jq --arg p "$process" --argjson t "$temperature" --argjson v "$vdd" \
       '.corners.process |= map(select(.name==$p)) |
        .corners.temperature_c=[$t] | .corners.supply_v.vdd=[$v]' \
       "$work/$bench.request.json" > "$work/$point.request.json"
    klt sim "$work/$point.request.json" --timeout-s 3600 \
        --report-out "$work/remaining/$point.report.json.gz"
done
```

To grade the newly finished tuples alongside this record, assemble the original envelopes and the missing-point reports in the replay directory. Keep the archived files as the baseline. The graders check for duplicate and missing PVT tuples.

```bash
for bench in slow ref0 drive5; do
    {
        gzip -dc "$record/$bench.report.json.gz"
        for file in "$work/remaining/$bench-"*.report.json.gz; do
            if [[ -f $file ]]; then gzip -dc "$file"; fi
        done
    } | jq -cs '.[0] + .[1:]' | gzip -n > "$work/$bench.report.json.gz"
done
python3 "$cdac/grade.py" "$work"
python3 "$cdac/switch_grid.py" grade "$work" --benches ref0 drive5
```
