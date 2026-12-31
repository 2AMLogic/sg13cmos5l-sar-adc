# CDAC operating-grid completion

This record adds the 54 bench/corner tuples that
[`remaining.tsv`](../20261230-isolated-well-grid/remaining.tsv) listed as outstanding. Together
with the [isolated-well record](../20261230-isolated-well-grid/README.md), which is unchanged,
`slow`, `ref0` and `drive5` now each have 45/45 points.

- [Settling and decision signs](settling.md), graded over both records.
- [Direct switch pins, timing, charge and drive edges](switches.md), graded over both records.
- `slow.report.json.gz`, `ref0.report.json.gz`, `drive5.report.json.gz`: the 15, 30 and 9 new
  points only, as arrays of the original `klt sim` report envelopes.
- `replicates.report.json.gz`: three already-measured points run again on the fleet.

All 54 points returned `pass` from `klt sim`, meaning the requested measurements completed. The
electrical requirements are graded in the two tables. No new point is failed, invalid or missing.
The `drive` (10 / 5 Ω), `ref400`, `ref1000` and `vcm50` rows in `settling.md` come from the earlier
record and remain partial (6, 1, 1 and 1 points). They are a superseded drive condition and
failing controls. `ref1000` therefore has one measured point, `ss`, 1.08 V, −40 °C, which fails.

## Identity

Circuit SHA-256 `aa71bf28d152c69505bd1aeaf427d8390f379bce6f00afa06daaef7886e267e1`. The `slow`,
`ref0` and `drive5` deck hashes equal those in the earlier reports. Clocks are 6.25 ns (fast) and
12.5 ns (`slow`). PDK commit `f7bca32694fe3d58be0cc7d9df4b9f5db7161a14`; the `cornerMOSlv.lib` and
`cornerCAP.lib` hashes on the runner equal the earlier ones.

The new points ran on the Spot batch fleet (runner klt 0.10.0, client
0.10.17.dev599+ge04fb861d590). The earlier points ran locally. Both report ngspice 47, but the
binaries and the OSDI objects are different builds. Each envelope records their hashes and the job
id.

## Cross-check between the two engines

`sf`, 1.32 V, −40 °C was run again for `slow`, `ref0` and `drive5` and compared over every
measurement with the archived local result:

| Bench | Largest voltage difference | Largest edge or crossing time difference | Crossing counts |
|---|---:|---:|---|
| slow | 0.59 nV | not measured | not measured |
| ref0 | 1.19 mV (booster internal node) | 31 fs | identical |
| drive5 | 0.27 µV | below 0.1 fs | identical |

This is one corner. It does not bound the difference at every point. Run `python3 compare.py` here
to reproduce the comparison.

## Warnings

`dc_homotopy_recovery` appears on all 54 new points and `singular_matrix` on 28 of them (`slow` 6,
`ref0` 15, `drive5` 7). The envelopes keep the messages.

## Regrade

From the repository root:

```bash
base=sim/cdac-switching/records
old=$base/20261230-isolated-well-grid
new=$base/20261231-operating-grid-completion
work=sim/build/20261231-operating-grid-completion
mkdir -p "$work"
for bench in slow ref0 drive5; do
    { gzip -dc "$old/$bench.report.json.gz"; gzip -dc "$new/$bench.report.json.gz"; } |
        jq -cs '[.[] | if type == "array" then .[] else . end]' | gzip -n > "$work/$bench.report.json.gz"
done
cp "$old"/{drive,ref400,ref1000,vcm50}.report.json.gz "$work/"
python3 sim/cdac-switching/grade.py "$work"
python3 sim/cdac-switching/switch_grid.py grade "$work" --benches ref0 drive5
```

## Repeat the fleet runs

Generate the decks with `switch_grid.py generate <dir>`. For each missing set, copy the bench's
request in that directory and restrict `corners.process`, `corners.temperature_c` and
`corners.supply_v.vdd` to a rectangle of the tuples in `remaining.tsv`. Set
`options.timeout_s` to 3300 and `batch` to
`{"capacity_wait_s": 600, "job_timeout_s": 3600, "max_units_per_job": 8}`, then:

```bash
klt sim --batch-set rem-*.request.json --backend batch --wait-for-capacity 600 \
    --capacity-retries 4 --retry-interrupted 2 --max-in-flight 6 -o <outdir>
```

The observed run time was 370–682 s per corner.
