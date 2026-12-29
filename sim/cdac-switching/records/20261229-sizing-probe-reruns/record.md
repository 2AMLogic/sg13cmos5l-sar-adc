# CDAC sizing and startup reruns, 2026-12-29

Local `klt sim` 0.9.2.dev111+g978f7464fae1, ngspice 47 with KLU, and
IHP-Open-PDK `f7bca32694fe3d58be0cc7d9df4b9f5db7161a14` with the repository's
OSDI build. [PDK setup](../../../README.md).

## Startup at `mos_ss`, 1.08 V, 27 °C

Each pair uses the same generated netlist and `reltol=5e-4`. The shunt case
adds `rshunt=1e12`. The analysis stops at 2 ns and samples `vdd`, `top_p` and
`top_n` at 1.9 ns. The two `ref0` runs include the full bench's checker
sources and stimulus. The probe runs use the full-scale debug stimulus.

| Deck | Shunt | klt status and ngspice result | `vdd` (V) | `top_p` (V) | `top_n` (V) |
|---|---|---|---:|---:|---:|
| Probe | off | Pass after singular-matrix recovery | 1.08 | 0.49999703407 | 0.49999703383 |
| Probe | on | Pass | 1.08 | 0.49999679301 | 0.49999678901 |
| `ref0` | off | Error at transient operating point, `timestep_too_small` | — | — | — |
| `ref0` | on | Pass | 1.08 | 0.49999679614 | 0.49999679592 |

For `ref0` with the shunt off, the engine log reports `Error: Transient op
failed, timestep too small`. The setup samples precede the first clock edge
at 8 ns. They verify startup at this corner. Drive limits, settling over the
grid and the switching monitors still need the full bench runs.

```bash
work=sim/build/sizing-startup
python3 sim/cdac-switching/sizing_probe.py startup "$work"
for request in "$work"/*/*.request.json; do
    klt sim "$request" --backend local --format json > "${request%.request.json}.report.json"
done
```

## Selected five-trial probes

The requests run the first five trials with a constant near-full-scale input
and ideal reference sources. The production-setting runs use the chosen `v2`
transistors and simulation options. They omit the production checker sources
and use the reference timing defined in the [reproduction notes](../20261229-sizing-probes/reproduce.md).

From the repository root, generate the four nominal points and one cold
low-supply point. Run each request and grade its JSON output.

```bash
work=sim/build/sizing-rerun
python3 sim/cdac-switching/sizing_probe.py generate "$work/nominal" --vdd 1.2
python3 sim/cdac-switching/sizing_probe.py generate "$work/cold" \
    --corner mos_ss --vdd 1.08 --temp -40
klt sim "$work/nominal/v2/v2.request.json" --backend local-parallel --max-workers 2 \
    --format json > "$work/nominal/v2/report.json"
klt sim "$work/cold/v2/v2.request.json" --backend local --format json > "$work/cold/v2/report.json"
python3 sim/cdac-switching/sizing_probe.py report "$work"/*/v2/report.json
```

At the four 1.2 V points (`tt` and `ss` at −40 and 27 °C), the largest
residuals at 3.125 ns round to 0.02 LSB. The 3.5 ns residuals are below the
probe's effective resolution. `tt` at 27 °C and `ss` at −40 °C had a recovered
singular-matrix warning. These short probes compare with a same-trial
reference and leave the full settling and convergence checks to the grid.

For the cold historical comparison, generate the three variants at the same
point with `--historical`. To replay the historical nominal or failed
startup point, select `v2` and change the corner, supply and temperature.

```bash
work=sim/build/sizing-historical-check
python3 sim/cdac-switching/sizing_probe.py generate "$work" \
    --variant all --historical --corner mos_ss --vdd 1.08 --temp -40
for request in "$work"/v[123]/v[123].request.json; do
    klt sim "$request" --backend local --format json > "${request%.request.json}.report.json"
done
python3 sim/cdac-switching/sizing_probe.py report "$work"/v[123]/v[123].report.json
```

At `mos_ss`, 1.08 V and −40 °C, the replay agreed with the archived per-trial
residuals within 0.01 LSB and with all five event times within 0.01 ns, at the
archive's display precision.

| Historical replay | Max absolute residual at 3.125 ns (LSB) | At 3.5 ns (LSB) | Max residual difference from archive (LSB) |
|---|---:|---:|---:|
| `v1` | 54.23 | 45.22 | 0.00 |
| `v2` | 48.37 | 37.89 | 0.01 |
| `v3` | 53.57 | 44.04 | 0.00 |

The historical `v2` setup at `mos_ss`, 1.08 V and 27 °C also reproduced
`timestep_too_small` at the transient operating point. With production solver
settings, the cold `v2` run still missed the 0.1 LSB band, with peak
residuals of 46.77 LSB at 3.125 ns and 36.50 LSB at 3.5 ns. Both peaks are
on trial 2.
