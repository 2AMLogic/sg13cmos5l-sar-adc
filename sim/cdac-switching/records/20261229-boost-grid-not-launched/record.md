# Settling grid of the boosted circuit: not launched, 2026-12-29

`klt sim --batch-set` of the five benches (45 points each, `--max-units-per-job
8`, 30 jobs, `--wait-for-capacity 600 --capacity-retries 3`), submitted
22:44 UTC and stopped about 23:35 UTC. **No job launched, so there are no
results.** Refusals were `batch_no_capacity` (`shared_vcpu_budget`) and
`batch_concurrency_cap` (`instance_cap`). The `ref0` and `vcm50` members ended
with all six shards never launched; the other three were stopped while
retrying. All 30 job ids were cancelled.

A second attempt used [`subset.py`](../../subset.py): one job per bench at ten
points. Its first launch timed out in the fleet's provisioning script. A
relaunch of `slow` and `ref0` ran
([record](../20261229-boost-subset/record.md)); `ref400`, `ref1000` and
`vcm50` were cancelled and not run.
