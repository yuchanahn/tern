# v5-run1-b4 log (Tern-only session)

Python baseline: copy of eval/v4-run1-b4/py (attempt1 and attempt2), made after Tern attempt 1 was frozen
(no Python session in this run).

## Pre-run edits to attempt 1
None.

## Failures
- k10-config, Tern, attempt 1, spec misread: on a continuation line that is only `\`, I stripped the spaces before the
  `\` across the joining space added for the previous line, so `y = \` / `\` / `z` gave ` z` instead of `  z`. Fixed in
  attempt 2 by stripping trailing spaces only within the current physical line. (The copied Python baseline failed the
  same test the same way in its attempt 1.)
