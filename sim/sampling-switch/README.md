# sampling-switch (issue #5)

The input sampling front end: on-resistance, settling, sampled-tone distortion
and device voltages, each over five MOS corners x -40 / 27 / 125 C x
1.08 / 1.20 / 1.32 V. Decision and limits:
[DR-0004](../../spec/decision-records/DR-0004-input-sampling.md).

```bash
python3 sim/sampling-switch/make_testbench.py          # testbench/*.spice, *.request.json
cd sim/sampling-switch
klt sim --batch-set testbench/*.request.json --backend batch \
    --wait-for-capacity 600 --capacity-retries 3 --portable-paths -o _build/batch
# gzip each _build/batch/<bench>/report.json to records/<id>/<bench>.report.json.gz
python3 grade.py records/<id> --write                  # records/<id>/record.md
```

These run through `klt sim`, not `sim/harness/`, so the grid goes to the batch
fleet. The requests name the PDK as `ihp-sg13cmos5l` and load `psp103` and
`cap_cmomi` OSDI objects from `$PDK_ROOT`; the revision that ran is in each
report's `provenance.pdk` / `environment`. A single point can be run with
`--backend local` after narrowing `corners`.

| Bench | What it is |
|---|---|
| `ron` | booster + NMOS and transmission gate, DC input staircase 0 to 1.0 V |
| `settle_boot`, `settle_tg` | differential front end; 2 V differential step against an already-settled reference, over source resistance and array size |
| `tone_boot`, `tone_boot_r200`, `tone_tg` | 64 coherent samples near Nyquist |
| `stress` | every booster device, supply ramped from 0 V, four inputs |

## Circuit

Per side: source resistance, input switch to the bottom plates, 512
`cap_cmomi` units (lumped), and a top-plate clamp to `VCM` = 0.5 V. Both
switches are NMOS with their own booster (`BOOT` in `make_testbench.py`, sizes
in um at L = 0.13 um). The transmission-gate benches replace only the input
switch. After both switches open, ideal switches put the bottom plates on `VCM`
and the differential top-plate voltage is read 7 ns after the clamp opened.
Between samples ideal switches put the top plates on `VCM` and the bottom plates
on the previous sample, which stands for the end of the previous conversion.

## What this does not cover

Ideal clock edges behind 200 ohm and no clock generator; one booster per side
drives a lumped input switch (not one switch per array element); no reference or
DAC switches, comparator input capacitance or kickback; no layout parasitics; no
mismatch or noise; no capacitor spread (the PDK has none, so +/-20 % is assumed
in the settling bench); junction (drain/source to bulk) voltages are not graded.
