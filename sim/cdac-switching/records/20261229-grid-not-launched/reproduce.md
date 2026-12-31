# Reproduce the submitted job shape

`submission.txt` describes the 2026-12-29 attempt with a 23-point shard cap.
Each of the five 45-point requests generated two shards. The generator now
uses the prior 16-point cap. To reproduce the recorded ten-job plan on a
configured fleet, pass `--max-units-per-job 23` explicitly.

```bash
cd sim/cdac-switching/testbench
klt sim --batch-set *.request.json --max-units-per-job 23 \
    --wait-for-capacity 600 --capacity-retries 3 -o ../_build/grid
```
