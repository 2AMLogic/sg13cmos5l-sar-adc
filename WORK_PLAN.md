# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The `_Generated:` stamp at the top of the generated region dates the snapshot. Use `git log -1 -- WORK_PLAN.md` to find the commit that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-30T07:13:26Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

- **#9**: docs: take the target specification to review (DR-0001, proposed) *(held: champion merge-risk hold)*

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

_None._

## Important

`loom:important`; taken before unlabelled work.

- **#1**: Take the draft target spec through EE and market review
- **#16**: Design the CDAC reference switches and the switch-drive decode (DR-0002)

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

- **#16**: Design the CDAC reference switches and the switch-drive decode (DR-0002)

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#1**: Take the draft target spec through EE and market review

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

_None._

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides), and PRs marked `*(draft: not queued)*` are drafts the Champion queue skips.

- **#9**: docs: take the target specification to review (DR-0001, proposed) — closes #1 *(held: champion merge-risk hold)*

## Proposed

Issues carrying `loom:curated`.

- **#1**: Take the draft target spec through EE and market review *(curated)*
- **#16**: Design the CDAC reference switches and the switch-drive decode (DR-0002) *(curated)*

## Proposed (Architect / Hermit)

- **#8**: Remove duplicate result storage in simulation run_grid *(hermit)*
- **#12**: Remove unused tone grading from the ADC noise repeat check *(hermit)*
- **#14**: Remove the uncalled corner registration hooks from the simulation harness *(hermit)*
- **#20**: Remove the CDAC waveform debug probe that the sizing probe mostly covers *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 1 |
| Very important | 0 |
| Important | 2 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 1 |
| In Progress (`loom:building`) | 1 |
| Held, no other bucket | 0 |
| PRs awaiting review | 0 |
| Approved PRs awaiting merge | 1 |
| Curated | 2 |
| Architect / Hermit proposals | 4 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
