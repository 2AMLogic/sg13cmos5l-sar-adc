# Refined first-trial handover

At `ff`, 1.32 V, 125 °C, the 5 Ω / 2.5 Ω bench has a small input-off to VCM-on gap in the first trial of code 1023. This follow-up repeats startup and conversion 1 through the end of its first trial at 139.25 ns. An independent, unloaded PWL branch forces solver breakpoints 1 ps apart from +750 to +1100 ps after the trial edge. The conduction criterion is 0.25 V of gate overdrive to either channel terminal.

| Measurement | Operating-grid transient | Refined prefix |
|---|---:|---:|
| Smallest gap across 42 plates (ps) | 19.38 (n dum, conv 1) | 1.18 (n dum, conv 1) |
| N dummy input off (ns) | 133.89657 | 133.90412 |
| N dummy VCM on (ns) | 133.91595 | 133.90529 |
| Maximum concurrent plates within the simulated interval | 0 | 0 |

Both decks include circuit SHA-256 `aa71bf28d152c69505bd1aeaf427d8390f379bce6f00afa06daaef7886e267e1`. The prefix is an additional timing check. Only the full 410 ns operating-grid transient supplies comparator residuals and full-conversion switching results.

To replay, use the variables and pinned PDK from [the record](README.md). The archive contains the diagnostic deck and request. The native result is `gap-probe.report.json.gz`.

```bash
gzip -dc "$record/gap-probe.json.gz" | jq -jr .deck > "$work/drive5-gap.spice"
gzip -dc "$record/gap-probe.json.gz" | jq .request > "$work/gap-request.json"
klt sim "$work/gap-request.json" --report-out "$work/gap-probe.report.json.gz"
```

## Sub-picosecond threshold measurements

The two 0.2 ps runs repeat the complete startup through the same first trial with breakpoints from 133.750 to 134.100 ns. In addition to the Boolean conduction monitors on all 42 plates, unloaded readout sources measure the largest actual gate overdrive to either terminal of each N-dummy path. The input reading includes the split sampling NMOS and both devices of its parking transmission gate. The continuous gap subtracts the interpolated input falling crossing of 0.25 V from the VCM rising crossing of 0.25 V. The weaker-path peak is the largest simultaneous minimum of the two overdrives in the fine window.

| Source | Minimum Boolean gap, all plates (ps) | N-dummy input off (ns) | N-dummy VCM on (ns) | Continuous N-dummy gap (ps) | Weaker-path peak (V) | Max flagged plates through trial 1 |
|---|---:|---:|---:|---:|---:|---:|
| ref0 | 1.547 (n dum, conv 1) | 133.903726 | 133.905275 | 1.549 | 0.246048 | 0 |
| drive5 | 1.035 (n dum, conv 1) | 133.904149 | 133.905205 | 1.056 | 0.247283 | 0 |

The archive includes the two diagnostic decks, requests and native reports. With the grid's generated `core.spice` and pinned PDK in place, replay each bench in its own directory.

```bash
for bench in ref0 drive5; do
    dest="$work/fine-gap-$bench"
    mkdir -p "$dest"
    cp "$work/core.spice" "$dest/core.spice"
    gzip -dc "$record/gap-resolution.json.gz" | jq -jr --arg b "$bench" '.[$b].deck' > "$dest/hot-gap.spice"
    gzip -dc "$record/gap-resolution.json.gz" | jq --arg b "$bench" '.[$b].request' > "$dest/request.json"
    klt sim "$dest/request.json" --timeout-s 3600 --report-out "$dest/report.json.gz"
done
```
