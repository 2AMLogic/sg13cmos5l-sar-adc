# cdac-switching (issue #16)

The CDAC reference switches (VREFP, VREFN, VCM), the switch-drive decode and the
sampling clock sequence, with the input switches of DR-0004 split per element.
Decision, drive logic and limits:
[DR-0005](../../spec/decision-records/DR-0005-reference-switches-and-decode.md).

**State: the 45-point grid passes the 0.1 LSB band at 3.125 ns and 3.5 ns**,
with ideal sources and with 10 ohm per reference and 5 ohm on `VCM`
([record](records/20261230-fanout-sized-grid/record.md)). Open: gate-to-bulk and gate-to-source
voltages over the assumed 1.65 V, and review of the drive limits. See
[DR-0005](../../spec/decision-records/DR-0005-reference-switches-and-decode.md).

```bash
(cd sim/cdac-switching && PDK_ROOT=... python3 probe.py /tmp/probe)   # one corner
python3 sim/cdac-switching/make_testbench.py     # testbench/*.spice, *.request.json
python3 sim/cdac-switching/test_decode.py        # decode only; no PDK, needs numpy
python3 sim/cdac-switching/test_grade.py         # grader and monitor controls; no PDK
python3 sim/cdac-switching/test_sizing_probe.py  # probe generator and grader; no PDK
python3 sim/cdac-switching/test_locate.py        # waveform probe, fan-out, stress pins; no PDK
python3 sim/cdac-switching/stress.py generate /tmp/st   # switch pin voltages, 45 points
python3 sim/cdac-switching/stress.py grade <stress-record-dir>
PDK_ROOT=... python3 sim/cdac-switching/handover.py generate /tmp/ho # vcm50, one point
python3 sim/cdac-switching/locate.py run /tmp/ho
python3 sim/cdac-switching/handover.py grade /tmp/ho
python3 sim/cdac-switching/sizing_probe.py generate /tmp/pg --variant boost --grid  # 45-point probe
python3 sim/cdac-switching/subset.py /tmp/sub    # full benches at ten points
python3 sim/cdac-switching/overlap.py /tmp/ov    # which paths overlap, on which plate, how long
# one bench at one point, with waveforms; optional rref= rcm= cref= ccm=
PDK_ROOT=... python3 sim/cdac-switching/locate.py deck /tmp/w ref0 ss -40 1.08
python3 sim/cdac-switching/locate.py run /tmp/w
python3 sim/cdac-switching/locate.py report /tmp/w <slow.report.json.gz>
PDK_ROOT=... python3 sim/cdac-switching/msb_ron.py /tmp/msb   # MSB switch resistance, DC
PDK_ROOT=... python3 sim/cdac-switching/vcm_ron.py /tmp/ron   # VCM switch resistance, mos_ss
cd sim/cdac-switching/testbench
klt sim --batch-set *.request.json --backend batch \
    --wait-for-capacity 600 --capacity-retries 3 -o ../_build/grid
# gzip each ../_build/grid/<bench>/report.json to ../records/<id>/<bench>.report.json.gz
python3 ../grade.py ../records/<id> --write      # records/<id>/record.md
```

| File | What it is |
|---|---|
| `logic.py` | the gate list: clock sequence, trial flag, decode, break-before-make drivers. The netlist and the decode test both come from it |
| `make_testbench.py` | switch sizes, gate cells as transistors, stimulus, measurements, requests |
| `testbench/core.spice` | the generated circuit, both sides |
| `testbench/<bench>.spice` | stimulus and source resistances; includes `core.spice` |
| `grade.py` | reports to record |
| `probe.py` | staged waveform debug probe at one nominal point |
| `sizing_probe.py` | sizing and startup request generator, sizing-report grader |
| `subset.py` | the full benches cut to ten points, one fleet job each |
| `locate.py` | one-point waveform probe: double conduction by plate and time, extra drive pulses, errors |
| `stress.py` | direct terminal voltages for parking, reference and VCM switches, and first-trial handover gaps |
| `handover.py` | the flagged entries to DONE under `vcm50`, plate by plate |
| `msb_ron.py` | DC resistance of the MSB group's switches |
| `overlap.py` | per-path overlap requests (boosted and unboosted) and their grader |
| `vcm_ron.py` | `VCM` switch on-resistance without boost, DC |
| `records/` | probe, subset, overlap and grid records |

`grade.py` drops a corner that `klt sim` did not pass or that lacks a finite
value, and reports no settling error where the `slow` run does not sit at the
intended plate levels (within 0.5 LSB + 1 %, with the decision's sign). The
trial gate is checked edge by edge; a sentinel edge after the last IDLE cycle
exposes any extra pulse. The input switch and clamp count as off only when the
gate is off to both channel terminals.

| Bench | VREFP, VREFN source (ohm each) | VCM source (ohm) | Clock |
|---|---|---|---|
| `slow` | ideal | ideal | 12.5 ns (settled reference) |
| `ref0` | ideal | ideal | 6.25 ns |
| `ref400` | 400 | ideal | 6.25 ns |
| `ref1000` | 1000 | ideal | 6.25 ns (control: must fail) |
| `vcm50` | ideal | 50 | 6.25 ns |
| `drive` | 10 | 5 | 6.25 ns (passing drive condition) |

Each runs a start-up conversion and then codes 1023, 512 and 341 (input at the
bin centre, 200 ohm per side), so that the largest steps are covered: all plates
from a full-scale input to VCM, 8 of 16 element groups switching at once, groups
returning from VREF to VCM (code 512), and alternating decisions (code 341).

## What this does not cover

Controller outputs and clock are ideal, and the reference and `VCM` sources are
resistors (table above), with an assumed
0.25 ns clock-to-output delay and no skew between `dac` bits. No reference
decoupling. No comparator input capacitance or kickback, no layout parasitics,
mismatch, noise or capacitor spread (the PDK has none). Negative full scale
(code 0) is the mirror of code 1023 and is not simulated. Junction voltages are
not graded.
