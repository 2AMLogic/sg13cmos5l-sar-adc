# cdac-switching (issue #16)

The CDAC reference switches (VREFP, VREFN, VCM), the switch-drive decode and the
sampling clock sequence, with the input switches of DR-0004 split per element.
Decision, drive logic and limits:
[DR-0005](../../spec/decision-records/DR-0005-reference-switches-and-decode.md).

**State: settling grid pending.** The overlap seen at ten points is located and
is a decode problem, not the boost
([record](records/20261230-overlap-located/record.md)); the drivers now mask
the decode in the first trial and block a path while another is requested.
At ten of the 45 points with ideal sources
([record](records/20261230-request-blocking-subset/record.md)) no plate has two
paths conducting, and every point is within 0.026 LSB at 3.5 ns, but **three
points miss at 3.125 ns** (up to 3.9 LSB, `ss` 1.08 V). `ref400` and `vcm50`
both fail.
No drive limit is established. See
[DR-0005](../../spec/decision-records/DR-0005-reference-switches-and-decode.md).

```bash
(cd sim/cdac-switching && PDK_ROOT=... python3 probe.py /tmp/probe)   # one corner
python3 sim/cdac-switching/make_testbench.py     # testbench/*.spice, *.request.json
python3 sim/cdac-switching/test_decode.py        # decode only; no PDK, needs numpy
python3 sim/cdac-switching/test_grade.py         # grader and monitor controls; no PDK
python3 sim/cdac-switching/test_sizing_probe.py  # probe generator and grader; no PDK
python3 sim/cdac-switching/sizing_probe.py generate /tmp/pg --variant boost --grid  # 45-point probe
python3 sim/cdac-switching/subset.py /tmp/sub    # full benches at ten points
python3 sim/cdac-switching/overlap.py /tmp/ov    # which paths overlap, on which plate, how long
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
| `overlap.py` | per-path overlap requests (boosted and unboosted) and their grader |
| `vcm_ron.py` | `VCM` switch on-resistance without boost, DC |
| `records/` | probe, subset and overlap records; no grid record yet |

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

Each runs a start-up conversion and then codes 1023, 512 and 341 (input at the
bin centre, 200 ohm per side), so that the largest steps are covered: all plates
from a full-scale input to VCM, 8 of 16 element groups switching at once, groups
returning from VREF to VCM (code 512), and alternating decisions (code 341).

## What this does not cover

Controller outputs, clock and reference sources are ideal, with an assumed
0.25 ns clock-to-output delay and no skew between `dac` bits. No reference
decoupling. No comparator input capacitance or kickback, no layout parasitics,
mismatch, noise or capacitor spread (the PDK has none). Negative full scale
(code 0) is the mirror of code 1023 and is not simulated. Junction voltages are
not graded.
