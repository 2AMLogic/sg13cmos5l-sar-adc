# MoM unit capacitors

Unit cells of `cap_cmomi` and `cap_cmomf`, their DRC run and their extraction
(issue #3; conclusions in `spec/decision-records/DR-0003-unit-capacitor-and-array.md`).
From the repo root, with `PDK_ROOT` holding the pinned PDK:

```bash
klayout -b -r layout/cap-units/make_units.py \
  -rd pdk=$PDK_ROOT/ihp-sg13cmos5l -rd out=layout/cap-units/gds
python3 -m venv sim/build/venv
sim/build/venv/bin/pip install klayout==0.30.12 numpy scipy pyamg docopt
sim/build/venv/bin/python -m unittest layout/cap-units/test_cap_units.py
sim/build/venv/bin/python layout/cap-units/drc.py          # PDK deck -> drc_pdk.json
sim/build/venv/bin/python layout/cap-units/extract.py --self-test
OMP_NUM_THREADS=1 sim/build/venv/bin/python layout/cap-units/extract.py          # solves every row; --resume finishes a cut-off run
python3 layout/cap-units/magic_extract.py                  # second extractor
python3 sim/mom-cap/tables.py                              # -> comparison.md
```
