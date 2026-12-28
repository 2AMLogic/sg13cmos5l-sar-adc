# flow

Synthesis and place-and-route recipes (Yosys, OpenROAD), driven through klt.

## Structural power delivery (T1 item 11)

**Every `klt place-and-route` request in this directory carries a `power`
block, and every digital claim built on one is gated on three reads, not
one.** Without `request.power`, `klt place-and-route` still reaches
`target_stage: "route"` and reports `status: "ok"` having run no `tapcell`,
no `global_connect`, no `pdngen` and no filler placement — the routed DEF
has no `SPECIALNETS` section at all, and gate-level LVS still reports
`match`, because a signal-only compare has nothing to say about power. That
is the exact shape `sky130-fpga#41` and `sky130-usb2-phy#59` shipped with.

**`power.row_rail.emitted: true` in a response is not evidence of a PDN
either.** It is a `sky130_fd_sc_hd`-only routing-obstruction fallback
(klayout-tools issue #1442): a real, drawn row-rail shape that keeps the
router from treating a standard cell's own `VPWR`/`VGND` rail as open space
even when `request.power` was omitted entirely. It draws no strap grid, runs
no `tapcell`, and inserts no filler — `emitted: true` only means the
fallback fired, never that a PDN exists.

The three gates, and where each is read:

1. **`power.pdn: true`** in the P&R response, with a named tapcell master or,
   for a library without tap cells, `power.tapless: true`.
2. **`power_connectivity.status: "match"`** in a `klt lvs` response — which
   requires `reference.form: "gate-level-verilog"`, the only reference form
   for which `klt lvs` runs the power/ground half of the compare at all.
   Gate on **both** `status` and `power_connectivity.status`; the exit code
   reflects the signal verdict only.
3. **A `klt erc` supply read** declaring `power_net`/`ground_net` as
   `"kind": "supply"` over every strap layer, reporting one electrical
   island per supply and zero `missing_tie`.

Two facts about this PDK shape the P&R request (`par/request-par.json`):

- `sg13cmos5l_stdcell` has no well-tap and no end-cap cells (stated in the PDK's
  own `libs.tech/librelane/sg13cmos5l_stdcell/config.tcl`). Gate 1 is then
  `power.pdn: true` with `power.tapless: true` and a null tapcell master, not a
  named master.
- `klt place-and-route` ships a `sg13cmos5l` power preset, transcribed from the
  PDK's LibreLane settings: Metal1 rails, Metal4 and TopMetal1 straps. It is
  present in klayout-tools v0.10.14 and absent in v0.10.9.

## Running it

```sh
PDK_ROOT=<dir holding ihp-sg13cmos5l> python3 flow/run.py <record-id>
```

`synthesize-request.json` and `par/request-*.json` are the requests;
`par/erc-spec.json` is the supply and tie read. `par/request-lvs.json` names the
rail each supply pin must reach (`expected_nets`); without that, `klt lvs`
reports a match with VDD and VSS swapped on every cell.

`run.py` exits 1 when any of the three gates fails, or when the negative control
reports no `erc.missing_tie` on `nwell_vdd`. The record is still written, with
the reasons in `summary.json` under `gate_failures`. Timing and DRC are recorded
and do not set the status. A record is staged and renamed into place, and one
run at a time holds `flow/build/`. `python3 -m unittest discover -s flow` tests
the gating, the publishing and the LVS supply swap (the last needs `klt`). The clock is 6.25 ns. The I/O
delays are assumptions, stated in
[DR-0002](../spec/decision-records/DR-0002-conversion-schedule-and-switching.md).

## Results: `records/20261228-dbcd809-r2`

Pinned controller (13-clock sequence, **not** the 16-clock one DR-0002 asks for)
at `sg13g2-sar-adc` `dbcd809`. klt `0.10.15.dev615+ga14b44f11295`
(commit `a14b44f1`), OpenROAD `26Q3-1510-g6cb3f2b704`, Yosys 0.67, PDK
`IHP-Open-PDK` `f7bca32694fe3d58be0cc7d9df4b9f5db7161a14` (the fleet PDK store
bundle, the commit `sim/pdk.json` pins). `summary.json` has the verdicts.

This record supersedes `records/20261228-dbcd809`, whose LVS request did not
name the rail for each supply pin, so its gate 2 `match` could not have caught a
swap. The routed DEF, GDS and netlists are byte-identical between the two, and
the verdicts and slacks are the same. The two `cmp`-arrival sensitivity reports
remain in the earlier record.

| Read | Result |
|---|---|
| Gate 1, P&R power | `pdn: true`, `tapless: true`, tapcell master null |
| Gate 2, `klt lvs` | `status: match`, `power_connectivity.status: match` |
| Gate 3, `klt erc` | clean; one island each for `VDD` and `VSS`, no `missing_tie`. Negative control (an impossible n-well tap) gives 10 findings |
| DRC, curated `klt` deck | 0 violations. This is not the PDK's own deck |
| Setup / hold slack, slow 1.08 V 125 °C | 0.594 / 0.519 ns |
| Setup / hold slack, typ 1.20 V 25 °C | 0.870 / 0.328 ns |
| Setup / hold slack, fast 1.32 V -40 °C | 1.044 / 0.218 ns |
| Gate-level regression (`gate-level-sim.txt`) | 7 of 7 pass, zero delay |

No setup or hold violation at 4.825 ns latest `cmp` arrival.
`records/20261228-dbcd809/sta-cmp-arrival-5.575ns.json` shows a slow-corner violation (-0.156 ns, 5
endpoints) when `cmp` arrives at 5.575 ns; see DR-0002. The gate 2 reference is
the P&R run's own as-built netlist, and LVS abstracts the standard cells, so it
checks the routing, not the cells. Synthesis warns that klt has no tie-cell or
ABC-constraint mapping for `sg13cmos5l_stdcell`; the netlist has no constants.
