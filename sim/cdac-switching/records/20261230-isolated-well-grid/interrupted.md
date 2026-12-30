# Interrupted integrated simulation attempts

KLT reported the reason each incomplete attempt stopped. SIGTERM denotes a signal from the host. A timeout denotes the separate 1800 s worker wall-time limit. The operating grid uses only the separately completed transient at a tuple. The native error envelopes are in `interrupted.report.json.gz`. A passing retry indicates that its requested measurements completed. The electrical requirements are graded in the settling and switch tables.

| Bench | Corner | Stop reason | Elapsed (s) | Retry status |
|---|---|---|---:|---|
| drive5 | ff/1.080V/-40C | SIGTERM | 1343 | pass |
| drive5 | ff/1.320V/-40C | SIGTERM | 1076 | pass |
| drive5 | ff/1.080V/27C | SIGTERM | 253 | pass |
| drive5 | fs/1.080V/-40C | SIGTERM | 1250 | pass |
| drive5 | fs/1.320V/-40C | SIGTERM | 258 | pass |
| drive5 | sf/1.320V/-40C | SIGTERM | 1074 | pass |
| drive5 | ss/1.320V/-40C | SIGTERM | 1243 | pass |
| drive5 | tt/1.080V/-40C | SIGTERM | 1247 | pass |
| drive5 | tt/1.320V/-40C | SIGTERM | 255 | pass |
| ref0 | ff/1.080V/-40C | SIGTERM | 1075 | pass |
| ref0 | sf/1.080V/-40C | SIGTERM | 257 | pass |
| slow | ff/1.080V/-40C | SIGTERM | 1245 | pass |
| slow | fs/1.080V/-40C | timeout | 1801 | pass |
| slow | fs/1.320V/-40C | timeout | 1801 | pass |
| slow | sf/1.080V/-40C | SIGTERM | 259 | pass |
| slow | ss/1.320V/-40C | timeout | 1801 | pass |
| slow | tt/1.080V/-40C | timeout | 1801 | pass |
| slow | tt/1.320V/-40C | timeout | 1801 | pass |
| slow | tt/1.320V/125C | SIGTERM | 1339 | pass |

## Warnings in completed integrated transients

The counts are distinct bench/corner tuples per KLT warning code. A tuple may appear in multiple categories. The native envelopes retain the original messages.

| Warning code | Completed tuples |
|---|---:|
| singular_matrix | 35 |
