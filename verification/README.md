# verification

cocotb testbenches. Recorded results are append-only evidence.

`run.py`, `sar_ctrl_cocotb.py`, `sar_ctrl_tb.v`, `negative_controls.py` and
`test_negative_controls.py` are vendored unchanged from the sibling (see
[`reuse.lock.json`](../reuse.lock.json)); the sibling's `verification/README.md`
at that commit describes them. Comments in them that mention `sim/tests/` or CI
refer to the sibling.

Needs `iverilog` and cocotb (2.1.0 was used here) in a virtual environment:

```sh
uv venv .venv && uv pip install --python .venv/bin/python cocotb==2.1.0
.venv/bin/python verification/run.py --require-tools
.venv/bin/python verification/negative_controls.py
PDK_ROOT=<dir> .venv/bin/python verification/run_gate_level.py flow/records/<id>/sar_ctrl.v
python3 -m unittest discover -s verification     # no tools: pin and switching scheme
```

Local additions: `run_gate_level.py` (the same tests on a routed netlist, zero
delay), `check_mcs_drive.py` (DR-0002 switching, by charge conservation), `test_reuse.py`,
and `check_comparator_bench.py` with `test_comparator_bench.py` (the arithmetic of
[the comparator bench readings](../spec/comparator-requirement-interpretation.md):
ideal array and ideal source, R7 strobe timeline and threshold brackets, and
illustrative VDD/2 crossing estimates). These checks simulate no comparator.
