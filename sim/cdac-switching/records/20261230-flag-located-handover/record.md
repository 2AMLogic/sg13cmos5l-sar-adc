# CDAC switching record 20261230-flag-located-handover

Single-corner waveform probes with `../../locate.py`: one local ngspice 47 run
each of a full bench (all four conversions, the bench's monitors criterion,
0.25 V overdrive assumed), **not a grid record**. Errors are against the `slow`
run of `../20261230-request-blocking-subset/` (the settled levels do not depend
on the drive speed). Intervals are on the transient's own time steps.

| Table | Circuit | Bench, point | Sources changed |
|---|---|---|---|
| `base-ref0.txt` | as merged (`e13a6e2`) | `ref0`, `ss` -40 C 1.08 V | none |
| `base-vcm50.txt` | as merged | `vcm50`, `ff` -40 C 1.32 V | none |
| `v1-ref0.txt` | release path shortened | `ref0`, `ss` -40 C 1.08 V | none |
| `v2-ref0.txt` | plus fan-out sizing (this change) | `ref0`, `ss` -40 C 1.08 V | none |
| `r25.txt`, `c5.txt`, `cdec.txt` | this change | same | 25 ohm references; 5 ohm `VCM`; 50 ohm `VCM` with 1 nF |
| `d10.txt`, `d10ff.txt` | this change | same, and `ff` 125 C 1.32 V | 10 ohm references and 5 ohm `VCM` |
| `vcm50-p_b1-done.csv` | as merged | waveforms of one flagged interval | |

## Findings

1. **Both failures reproduce.** `ref0`: -3.942 LSB at 3.125 ns, code 341 trial
   5. `vcm50`: 34 plates flagged at once.
2. **The miss is decode delay, not only the handover.** At this point the
   `VCM` request of `t06` started 2.0 ns after the clock edge. Merging the
   request into the last gate (`nand3`), so that the release is two gates from
   `pre`, gives -1.358 LSB. Sizing the unit gates by fan-out as well (the count
   bits drive 12 to 15 gates) moves the request to 1.77 ns and gives +0.029 LSB.
3. **The `vcm50` flag is not two drives on at once.** All flags of the
   code 512 conversions (conversions 0 and 2) start about 0.6 ns after the edge
   that enters DONE: `in`+`cm` on 34 plates, `in`+`rn` and `cm`+`rn` on 6,
   each at most 104 ps (not an upper bound: see the correction below). `VCM` dips to about 0.15 V, the top plates and the
   floating bottom plates follow to -0.28 V, and NMOS devices whose gates are
   at 0 V pass the 0.25 V criterion (see the CSV: `g_p_b1v` 4 mV and `en_lo_b1`
   about -30 mV while `cnt` reads 3). This is weak conduction through off
   devices, at a time after the last decision. The code 341 conversion adds a
   single-time-step `in`+`cm` reading as the two hand over.
4. **Extra switching exists.** Five element drives make more pulses over the
   run than the settled logic predicts (`en_hi_t01`..`t03` and `en_lo_b16` +2,
   `en_cm_t07` +1). For example `t01` drops from `VREFP` and returns within
   about 0.3 ns in trial 3 of code 512. These are decode hazards (two `dac` bits
   change on one edge); they cause no overlap but do move charge. They are the
   same before and after this change and are **not fixed**.
5. **Drive at the worst corner.** 25 ohm references fail at 3.125 ns
   (0.270 LSB) and pass at 3.5 ns. 5 ohm on `VCM`, or 50 ohm with 1 nF, passes
   both. 10 ohm references with 5 ohm `VCM` pass both, with 0.005 LSB margin at
   the cold corner.

The 1 nF case starts from a charged capacitor and covers four conversions, so
it says nothing about the average droop of a longer run.

## Correction: 104 ps is not an upper bound on duration

Finding 3's "each at most 104 ps" is **withdrawn**. `locate.py` reported the
span from the first to the last *flagged sample*, which is a lower bound on the
time the criterion is exceeded. Rerun of the as-merged circuit (`e13a6e2`),
`vcm50`, `ff` -40 C 1.32 V, ngspice 47, transient stopped at 105 ns, for the
`cm`+`rn` pair on `p_b2` entering DONE in conversion 0:

| Timestep | First to last flagged sample (ps) | Surrounding clear samples apart (ps) |
|---|---|---|
| 200 ps maximum (as recorded) | 103.59 | 121.23 |
| plus 1 ps breakpoints, 95.9 to 96.5 ns | 109.47 | 110.00 |

The interval on this plate is therefore about 110 ps. The review of this change
measured 108.18 ps between flagged samples with its own 1 ps breakpoints. The
other pairs, plates and conversion 2 were not rerun at the finer step, so their
recorded figures remain lower bounds only.

The breakpoints come from an unconnected source added before `.control` in the
`locate.py deck` output, its points 1 ps apart and alternating 0 and 1 uV:
`Vbrk brk_dummy 0 pwl(0 0 95.900n 0u 95.901n 1u ... 96.500n 0u)` with
`Rbrk brk_dummy 0 1k`.
