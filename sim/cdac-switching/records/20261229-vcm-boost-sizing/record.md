# VCM gate drive: idealised control and booster sizing, 2026-12-29

Single-corner debug probes (`mos_ss`, -40 C, 1.08 V, the worst point of the
[sizing probes](../20261229-sizing-probes/probes.txt)), **not a grid record**.
Local `klt sim`, ngspice 47, production solver settings, the five-trial probe of
`sizing_probe.py` (same-trial reference, ideal sources). Each row changes only
the devices named. Residuals in LSB at strobe `a` (3.125 ns), trials 1 to 5.

| Case | VCM width per side (um) | Boost capacitor units per side | Trial 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| no boost (`v2`, the previous circuit) | 400 | - | +8.21 | +46.77 | +24.68 | +13.56 | +7.51 |
| ideal 1.5 V on the VCM gates | 400 | ideal | -0.03 | -0.00 | +0.00 | -0.00 | +0.00 |
| ideal 1.5 V on the VCM, VREFN and input-park gates | 400 | ideal | -0.03 | -0.01 | -0.00 | +0.00 | +0.01 |
| `a` | 400 | 512 | -0.00 | +0.01 | +0.01 | +0.01 | +0.01 |
| `b` | 200 | 256 | -0.00 | +0.00 | +0.00 | +0.00 | +0.01 |
| `c` | 100 | 128 | +0.00 | +0.01 | +0.10 | +0.46 | +0.18 |
| `d` | 200 | 128 | +0.02 | +0.06 | +0.65 | +2.18 | +0.96 |

The ideal source does not load the driver, so those two rows are an upper bound
on what a boost can do. They show that the miss is VCM gate drive: boosting the
other gates as well changes nothing. `b` is the chosen sizing. `c` and `d` show
that 128 units are too few at this corner; sizes between 128 and 256 were not
tried.

The unit is DR-0004's `cap_cmomi` unit (64 of them are about 1.08 pF), so 256
units are about 4.3 pF per side. The PDK gives this capacitor no spread.

Reproduce from the repository root with `PDK_ROOT` set:

```bash
python3 sim/cdac-switching/sizing_probe.py generate sim/build/p1 \
    --variant v2 --corner mos_ss --vdd 1.08 --temp -40
python3 sim/cdac-switching/records/20261229-vcm-boost-sizing/ideal_gate.py
python3 sim/cdac-switching/records/20261229-vcm-boost-sizing/booster.py \
    a:400:512:25 b:200:256:25 c:100:128:25 d:200:128:25
for n in boost_cm boost_all a b c d; do
    klt sim sim/build/$n/v2.request.json --backend local --format json > sim/build/$n/report.json
done
python3 sim/cdac-switching/sizing_probe.py report sim/build/{boost_cm,boost_all,a,b,c,d}/report.json
```
