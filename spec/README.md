# spec

Specification and decision records.

- [`target-spec.md`](target-spec.md): the target specification. Status:
  proposed (issue #1). It governs: where another document here disagrees with
  it, that document is wrong.
- [`error-budget.md`](error-budget.md): input-referred error budget, the one
  split of the SNDR row between error sources. Status: proposed.
- [`comparator-requirement.md`](comparator-requirement.md): what this block asks
  of the comparator. Status: proposed.
- [`decision-records/`](decision-records/): why each row says what it says.
  [DR-0003](decision-records/DR-0003-unit-capacitor-and-array.md) (proposed)
  holds the unit capacitor, the array and the matching requirement.
  [DR-0004](decision-records/DR-0004-input-sampling.md) (proposed) holds the
  sampling method, the input switches and the input and reference drive limits.
  [DR-0005](decision-records/DR-0005-reference-switches-and-decode.md)
  (proposed, not ready for ratification: no PVT evidence) holds the reference
  switches, the decode and the clock sequence.
- `dr-NNNN-support/`: scripts that reproduce a record's arithmetic.
