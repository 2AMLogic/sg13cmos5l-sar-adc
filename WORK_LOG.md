# Work Log

Chronological record of completed work in this repository, maintained by the Guide role.

Entries are grouped by date, newest first. Each entry references the merged PR or closed issue.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

## Archives

## Entries

### 2026-12-31

- **PR #9**: docs: take the target specification to review (DR-0001, proposed)
- **PR #27**: test: complete the CDAC 45-point operating grid (#16)
- **Issue #1** (closed): Take the draft target spec through EE and market review

### 2026-12-30

- **PR #26**: fix: limit CDAC switch stress and verify the joint source drive
- **PR #25**: Meet the DR-0002 strobe over the 45-point CDAC switching grid
- **PR #24**: refactor: collect simulation grid results in input order
- **PR #23**: Remove unused tone grading from the ADC noise repeat check
- **PR #21**: Remove the CDAC switch overlap (#16, partial: 3.125 ns misses at 1.08 V, no grid)
- **PR #19**: Bootstrap the CDAC VCM switch gates (#16, partial: overlap, no grid)
- **Issue #8** (closed): Remove duplicate result storage in simulation run_grid
- **Issue #12** (closed): Remove unused tone grading from the ADC noise repeat check

### 2026-12-29

- **PR #18**: Speed up the CDAC switch drive path (#16, partial: 1.08 V misses, no grid)
- **PR #17**: Add CDAC reference switches and switch-drive decode (#16, partial: no PVT evidence)
- **PR #15**: Design the input sampling switches and prove settling and distortion at 1.2 V
- **PR #13**: Choose the MoM unit capacitor and CDAC array (DR-0003, proposed)
- **Issue #5** (closed): Design the input sampling switches and prove settling and distortion at 1.2 V
- **Issue #3** (closed): Choose the unit capacitor and array for a process with no MIM and no matching data

### 2026-12-28

- **PR #11**: Adopt the sibling SAR controller; synthesize and route it on sg13cmos5l (part of #4)
- **PR #10**: Write the comparator requirement and build the converter model that uses it
- **PR #7**: Run the harness on the real SG13CMOS5L PDK, with a recorded smoke and DRC run
- **Issue #6** (closed): Write the comparator requirement and build the converter model that uses it
- **Issue #4** (closed): Adopt the sibling SAR controller and take it through synthesis and routing on this PDK
- **Issue #2** (closed): Get the harness running with one smoke simulation on the real PDK
