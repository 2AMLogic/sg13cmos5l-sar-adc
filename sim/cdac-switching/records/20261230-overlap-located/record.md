# CDAC switching record 20261230-overlap-located

Locates the two-paths-on-one-plate flag of `../20261229-boost-subset/` and
follows it through the fix. Schematic simulation, `ref0` stimulus (ideal
sources, codes 1023, 512, 341 after the start-up conversion, all back to back),
with per-plate and per-path-pair monitors (`overlap.py`). A path conducts while
its gate overdrive to either channel terminal exceeds **0.25 V** (assumed, as
in the benches). Durations are integrals on the transient's own time steps
(maximum step 200 ps), so tens of picoseconds are approximate. Times in the
`.txt` tables are `conversion, code, clock cycle + offset from its clock edge`.

| Report (`.report.json.gz`, table in `.txt`) | Circuit | Job | Result |
|---|---|---|---|
| `before-noboost` | as merged, `VCM` gates driven by the logic (control) | klt-sim-71b2710c0870 | overlaps at all 5 points |
| `before-boost-ss125` | as merged (boosted), `ss` 125 C 1.08 V only | local | `n_t01` `cm`+`rn`, 23 ps |
| `first-trial-mask` | plus the `armed` mask | klt-sim-220e2783ca57 | first-trial overlap on `t01` gone; `t07` overlaps in trial 5 of code 341 |
| `request-blocking` | plus `pre` blocking between a plate's paths, `dly_short` at 0.15 um | klt-sim-c8add950b4e6 | 0 at 4 points; `n_dum` `in`+`cm` 19.5 ps at `ff` 125 C |

## Findings

1. **First trial.** The controller holds the previous result on `dac` through
   the sample window and changes it on the edge that starts the trials. The
   thermometer count settles after `trial` has risen, so after code 1023 the
   decode still selects `t01` for `VREFP`/`VREFN` for a moment in trial 1 of
   code 512: `p_t01` `cm`+`rp`, `n_t01` `cm`+`rn`, up to 174 ps in the control.
   The control shows it too, so **the boost is not the cause**. This is the
   trial that missed by 1.0 LSB at 3.125 ns (`ss` -40 C 1.08 V).
2. **Later trials.** `t07` stays on `VCM` over trials 4 and 5 of code 341, yet
   overlapped: a decode glitch. `free` sensed only the other paths' `fb`, three
   stages behind the request, so the outgoing path could re-assert before the
   incoming one showed.
3. **Dummy.** Its `cm` request was `trial` itself, two gates earlier than every
   other element's, ahead of the input path turning off (`in`+`cm`). A longer
   `ck` mask delay (0.15 um) did not help and was reverted.

The control also shows many `in`+`cm` overlaps at `ff` 125 C without boost
(21 plates at once); the boost's later turn-on removes most of them.

The diagnostics ran at five points (those flagged before), not the grid. The
netlists of the three intermediate circuits are not checked in.
