# Bootstrap sizing before the integrated grid

At 1.08 V, −40 °C, `mos_ss`, four input-stage candidates used the DR-0004 near-Nyquist tone with 200 Ω per side. These screening decks use the lumped input switch. Each result uses the 64 settled readouts in the archive. The proposed distortion allocation calls for SFDR ≥ 68.53 dB and THD ≤ −68.53 dB.

| Deck | Change from the grounded input stage | SFDR (dBc) | THD (dB) |
|---|---|---:|---:|
| base | Original DR-0004 front end | 86.879 | −86.878 |
| fixed | Precharge to VREFP, switch the boost capacitor's lower node to VCM, add a 60 µm parallel input PMOS | 55.036 | −54.091 |
| ballast | Grounded input well, add capacitors to the upper boost nodes and a 60 µm parallel input PMOS | 38.897 | −38.620 |
| isocm | Switch the input well with the lower boost node, add 38 capacitor units to the clamp upper node | 93.692 | −93.680 |

The fixed-precharge and grounded-well capacitive dividers failed distortion. For the switched-well candidate, the **opposite full-scale acquisition step** limited the clamp load. A split input switch and a 38-unit clamp load met the 0.25 LSB (0.488281 mV) error limit at 42/45 points. The three misses were all `ss`, 1.08 V. At −40, 27 and 125 °C the larger of the two polarity errors was 0.559, 0.490 and 0.544 mV respectively. The integrated design uses 20 clamp units. The capacitors on the two minimum-size VCM paths are separate from the acquisition bench. Both this step test and the final sampling regression assume 614 array units (+20% load) and 200 Ω per input. The capacitance increase is an engineering assumption.

## Reproduce

From the repository root, with the pinned PDK and OSDI-enabled ngspice on the path:

```bash
record=sim/cdac-switching/records/20261230-bootstrap-sizing
work=sim/build/size-replay
mkdir -p "$work"
gzip -dc "$record/tone-screen.json.gz" | jq -r '.fixed.deck' |
    sed "s|@PDK_ROOT@|$PDK_ROOT|g" > "$work/fixed.spice"
ngspice -b "$work/fixed.spice"
cp "$record/clamp38-step.spice" "$work/step.spice"
cp "$record/clamp38-step.request.json" "$work/step.request.json"
klt sim "$work/step.request.json" --report-out "$work/step.report.json"
```

Select `base`, `ballast` or `isocm` in the same JSON archive to repeat the other tone screens. Apply `sim/sampling-switch/grade.py`'s `tone_of` to each deck's `samples` object. The step error for each polarity is `abs((step - ref) / ref) × 1 V`; the per-polarity reference is the corresponding long sample. The native step report and its exact request and deck are adjacent.

## Which VCM drivers need the load?

Both integrated pilot circuits below use the switched input wells, 38 clamp units, a 6.25 ns clock and 10 Ω / 5 Ω joint source drive. Both 12.5 ns references pass the independent ideal-level and sign checks for all 30 graded trials. The archive retains the electrical core, both full waveform decks, simulation hashes and differential top-plate readouts at each strobe. Each row is a one-corner witness.

| Circuit | VCM load, from upper boost node to ground | Corner | Largest absolute error at 3.125 / 3.5 ns (LSB) |
|---|---|---|---:|
| isocm | 60% of each VCM flying capacitor, rounded to at least one unit | ss, 1.08 V, −40 °C | 5.340 / 0.462 |
| isoends | One unit on each b1 and dummy booster, per side | ss, 1.08 V, 27 °C | 0.110 / 0.037 |

Uniform VCM loading delayed code 341 trial 5. The final circuit retains the load on the two smallest VCM elements per side. For example, to repeat the first waveform pair:

```bash
for bench in slow drive; do
    mkdir -p "$work/isocm-$bench"
    gzip -dc "$record/cdac-sizing.json.gz" | jq -jr '.isocm.core' > "$work/isocm-$bench/core.spice"
    gzip -dc "$record/cdac-sizing.json.gz" | jq -jr --arg b "$bench" '.isocm[$b].deck' |
        sed "s|@PDK_ROOT@|$PDK_ROOT|g" > "$work/isocm-$bench/deck.spice"
    (cd "$work/isocm-$bench" && ngspice -b deck.spice)
done
PYTHONPATH=sim/cdac-switching python3 - "$record/cdac-sizing.json.gz" <<'PY'
import gzip, json, sys
import grade
for name, case in json.load(gzip.open(sys.argv[1])).items():
    slow = case["slow"]["readings"]
    assert grade.baseline_fault(slow) is None
    for strobe in grade.mt.STROBE:
        errors = grade.errors(case["drive"]["readings"], slow, strobe)
        print(name, strobe, max(map(abs, errors.values())))
PY
```
