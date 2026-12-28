# layout

Physical verification (DRC/LVS) and its tooling. Where the artifacts land is decided by the flow this repo adopts.

## Curated-deck DRC smoke

`smoke/drc_smoke.drc.json` is the recorded run of `klt`'s curated `sg13cmos5l`
deck at the commit in `toolchain.json` (klt 0.10.14, klayout 0.30.14; deck and
input hashes are in the report's `provenance`). It is `clean`, and the negative
control (a too-narrow Metal1 wire) trips `metal1.width.1`. Reproduce from the
repo root:

```bash
KLT="git+https://github.com/2AMLogic/klayout-tools@06e558f074904665748c3c4c62f544a0a5dba083"
uvx --from "$KLT" klt drc layout/smoke/drc_smoke.gds --deck sg13cmos5l \
  --negative-control layout/smoke/drc_smoke_bad.gds --portable-paths \
  --format json -o layout/smoke/drc_smoke.drc.json
```

The cells come from `smoke/make_cells.py`. This proves the tool and deck run.
The deck is a curated subset (the report lists unmodelled rules), and the cells
hold only Activ and Metal1 shapes; native-rule validation of capacitor layouts
is issue #3.
