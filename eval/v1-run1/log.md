# eval/v1-run1 log (set: bench2, spec: v1/SPEC.md)

Evaluator: one fresh session for both languages (no separate sessions available). Order alternated:
odd problems Tern first, even problems Python first. Each file written fresh with its own write call, no translation.
No pre-run edits to attempt-1 files.

Timing note: the 30 attempt-1 files were written in two quick bursts of tool calls after thinking all
problems through up front, so file timestamps / write_gap_median_s are NOT a meaningful timing proxy for this run.

## Failures

| problem | lang | attempt | category | cause |
|---|---|---|---|---|
| h08-csv | tern | 1 | spec misread | problem says output `n [f]`; I printed `n f` without the literal brackets |
| h08-csv | py | 1 | spec misread | same misread as Tern (problem statement, not the language) |

attempt2: both fixed by adding the brackets; 15/15 in both languages.
