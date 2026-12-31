# Reproduce the sizing probes

`probes.txt` is the archived fleet output. The three original job IDs are in
that file. Six of the 24 rows report an operating-point abort, including one
`v2` point at `mos_ss`, 1.08 V and 27 °C. The original request JSON and raw
reports are unavailable in the repository. `sizing_probe.py` recreates the documented geometries, corner set,
stimulus and solver settings. The commands below generate fresh decks and
reports. The [rerun record](../20261229-sizing-probe-reruns/record.md) compares
selected local results.

Use ngspice 47 and the [pinned PDK and OSDI setup](../../../README.md). Run from
the repository root with the `klt sim` batch fleet configured. The three
requests cover two MOS sections, two temperatures and two supplies each.

```bash
work=sim/build/sizing-historical
python3 sim/cdac-switching/sizing_probe.py generate "$work" --variant all --historical
klt sim --batch-set "$work"/v[123]/v[123].request.json \
    --wait-for-capacity 600 --capacity-retries 3 --format json \
    -o "$work/reports" > "$work/set.json"
python3 sim/cdac-switching/sizing_probe.py report "$work"/reports/v[123].request/report.json
```

The batch envelope `set.json` lists each request, including any fleet refusal.

The input is held at 0.99902 V and 0.00098 V, with 200 Ω per side. The driver
sees code 512's sequence of trial words. The sources for `VREFP`, `VREFN` and
`VCM` each have 1 mΩ resistance. `--historical` uses `reltol=1e-3` and omits
`rshunt`. The default uses the production solver settings `reltol=5e-4` and
`rshunt=1e12`. The decks omit the production checkers and run only the first
five trials. For local debugging of a single point, generate one request.

```bash
work=sim/build/sizing-one
python3 sim/cdac-switching/sizing_probe.py generate "$work" \
    --variant v2 --corner mos_ss --vdd 1.08 --temp -40
klt sim "$work/v2/v2.request.json" --backend local --format json > "$work/v2/report.json"
python3 sim/cdac-switching/sizing_probe.py report "$work/v2/report.json"
```

`a` and `b` sample the comparator differential `d` 3.125 ns and 3.5 ns after
each trial clock edge. Following the staged waveform probe, the reference
sample is 0.15 ns after the next clock edge, 0.10 ns before the scheduled DAC
update. This sampling time reproduces the archived cold-corner residuals. The grader divides each residual by the nominal
`VREF / 512` LSB and by the sample-to-comparator gain estimated from trial 1's
reference sample and the ideal bin-centre differential of code 1023. Event
times are relative to the first trial clock edge, including the `t01` VREF
switch gate on trial 2. Clamp and input off times use the positive leg's
0.25 V gate-to-source crossings. The other crossings use half the supply.
Failed corners and missing samples produce partial or errored report entries.
The display rounds to two decimals. Treat the smallest residuals as below
the probe's effective resolution.
