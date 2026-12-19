# v5-run1-b5 log (Tern-only session)

Python baseline: copy of eval/v4-run1-b5/py, made after Tern attempt 1 was frozen (no Python session in this run).

## Pre-run edits to attempt 1
- m02-mini, m04-recur: renamed a global variable `lines` to `plines` before any run, because the spec says a name you
  define replaces a builtin of that name and `IN.lines` is a builtin dot call. Done while writing, not from feedback.

## Failures
None. Tern attempt 1: 10/10.
