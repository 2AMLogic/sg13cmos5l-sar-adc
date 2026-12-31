# Direct pin stress and CDAC handover

For logic-driven switches, the settling grid estimated stress using gates
bounded by the supply rails. This follow-up measures the parking NMOS and PMOS, VREFP, VREFN, VCM
and top-plate park switches at their actual drain, gate, source and bulk nodes.
The settling grid already contains direct measurements for the input switches
and boosters. Both runs use the same generated circuit. [Settling grid](../20261230-fanout-sized-grid/record.md#device-voltages-all-benches-all-points)

The stress reports beside this record contain the local ngspice 47 results
using IHP Open PDK commit `f7bca32694fe3d58be0cc7d9df4b9f5db7161a14`. Each
compressed file holds the individual `klt sim` reports for one bench. This
archive covers six of the 180 bench and corner combinations. The grader
checks each process, supply and temperature tuple and lists all 174 missing
points. The first-trial gap starts at the input
path's falling 0.5 crossing and ends at the VCM path's rising 0.5 crossing.
Both crossings must occur within the same first trial. [Graded stress and gap results](graded.md)

The handover probe uses the full `vcm50` transient at `ff`, −40 °C, 1.32 V.
It reports the entry to DONE for each selected conversion and calculates both
path overdrives from the same flagged sample. Flagged sample spans are lower
bounds on duration. A single flagged sample leaves the duration unresolved.
[DONE handover measurements](handover.md)

## Parking PMOS gate-to-source witness

At `vcm50`, `ff`, −40 °C and 1.32 V, the parking PMOS `XMpkp_p_b4` exceeds
the 1.65 V gate-to-source limit. The gate is `enb_in_b4` and the source is
`bp_p_b4`. The finer timestep reproduces the exceedance.

| Conversion | Maximum timestep (ps) | Time (ns) | Gate (V) | Source (V) | Magnitude of VGS (V) |
|---|---|---|---|---|---|
| 0 | 200 | 96.24085 | +1.44003 | −0.27027 | 1.71030 |
| 0 | 50 | 96.23782 | +1.42409 | −0.27381 | 1.69790 |
| 2 | 200 | 296.24080 | +1.43995 | −0.27025 | 1.71020 |

## Reproduce

Run from `sim/cdac-switching/`, with the pinned PDK, ngspice 47 and `klt`
available as described in the [simulation setup](../../../README.md#setup-linux-x86_64).

```bash
python3 stress.py generate /tmp/cdac-pin-stress
(cd /tmp/cdac-pin-stress && klt sim --batch-set *.request.json --backend batch -o out)
# Compress each out/<bench>/report.json as <bench>.report.json.gz in the record directory.
python3 stress.py grade records/20261230-pin-stress
python3 handover.py generate /tmp/cdac-done-handover
python3 locate.py run /tmp/cdac-done-handover
python3 handover.py grade /tmp/cdac-done-handover
```
For the 50 ps timestep check, generate the same handover deck and change the
transient command to `tran 200p 105n 0 50p`. Run `ngspice -b deck.spice` in
the work directory and load `waves.raw` with `locate.read` to subtract the
saved source voltage from the gate voltage at each sample.
