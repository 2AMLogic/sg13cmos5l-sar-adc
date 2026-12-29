# CDAC matching study

`matching.py` finds the largest unit-capacitor mismatch each candidate array
tolerates (`matching.json`). The mismatch model is assumed, not PDK data. The
split-array limits are ideal (no internal-node parasitic); `split_nominal`
shows that array failing with the model's shunt and no mismatch. Needs
numpy (see `layout/cap-units/README.md` for the environment):

```bash
sim/build/venv/bin/python -m unittest sim/cdac/test_matching.py
sim/build/venv/bin/python sim/cdac/matching.py
```

The ngspice benches are `../mom-cap` and `../cdac-settling`; each has a
`make_testbench.py` and runs through `python3 -m harness.cli run <name>`.
