# Five-trial probe of the boosted VCM switch over 45 points, 2026-12-29

Five MOS corners x -40 / 27 / 125 C x 1.08 / 1.20 / 1.32 V on the batch fleet,
one job (`klt-sim-8787c7c496f1`, ngspice 47), production solver settings.
[`report.json.gz`](report.json.gz) is the `klt sim` report and
[`graded.txt`](graded.txt) is `sizing_probe.py report` on it.

**This is not the settling grid of the issue.** It is one conversion with a
near-full-scale input held from t = 0, the first five trials (code 512's trial
words), ideal VREFP, VREFN and VCM, no checker sources, and each trial compared
with itself just before the next DAC update, not with a slow run.

| Result, all 45 points | Value |
|---|---|
| Points that completed | 45 of 45 |
| Largest residual at 3.125 ns (DR-0002) | 0.01 LSB |
| Largest residual at 3.5 ns (error budget) | 0.01 LSB |
| Trial gate rise minus positive-leg input switch off | 0 to 170 ps |
| Clamp off to positive-leg input switch off | 160 to 350 ps |

The values are rounded to 0.01 LSB and are below the probe's effective
resolution. The 0 ps separation is at `ff`, 125 C, 1.32 V. The two events are
measured with different thresholds (input VGS below 0.25 V; trial net at half
supply), so it does not show whether two paths conduct at once. The overlap
monitor of the full benches does.

```bash
python3 sim/cdac-switching/sizing_probe.py generate sim/build/pg --variant boost --grid
klt sim sim/build/pg/boost/boost.request.json --backend batch --max-units-per-job 45 \
    --wait-for-capacity 600 --format json > sim/build/pg/report.json
python3 sim/cdac-switching/sizing_probe.py report sim/build/pg/report.json
```
