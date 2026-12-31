# Behavioral SAR converter model

Ten bit trials on a differential capacitor DAC, with a comparator that can be
ideal or have input-referred noise, offset and decision time. It needs only
Python 3: no PDK, ngspice, comparator netlist or third-party package. It is a
model of the converter, not evidence about any circuit.

```sh
python3 sim/adc-model/run.py --noise-mv 0.5 --offset-mv 5 --delay-ns 1.7
python3 sim/adc-model/run.py --record            # fixed cases, new record file
python3 -m unittest discover -s sim/adc-model
python3 sim/adc-model/budget.py --write          # regenerate spec/error-budget.md
```

`run.py` digitizes one coherent near-Nyquist tone (ENOB, SNDR, SFDR) and one
static ramp (DNL, INL, missing codes). Each record states its settings and
conventions. Records are append-only.

**Linearity reference.** The model's `DNL` and `INL` use an end-point line. The
signoff definition in `spec/target-spec.md` uses a least-squares best-fit line,
so the two differ: a symmetric bow reads higher end-point than best-fit. Do not
compare an `INL` figure in a record with the spec bound.

**Late decisions.** A decision slower than the window (`params.T_WINDOW`, strobe to latest capture) is
taken as the comparator's reset state: the bit is 0, later trials continue
without that weight, and `convert()` returns the late bit numbers. The code
stays in the metrics, and the report counts late conversions. A real capture
flop may resolve either way or go metastable; the model does not show that.
`--tau-ps` adds `tau * ln(0.1 mV / overdrive)` below 0.1 mV.

Every input in `params.py` is provisional. There is no capacitor mismatch in
the model; the one weight error in the records is planted to test the graders.
