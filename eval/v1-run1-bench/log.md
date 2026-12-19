# eval/v1-run1-bench log (set: bench, spec: v1/SPEC.md)

Same evaluator session as eval/v1-run1 (bench2 was done first). Order alternated: odd problems Tern first,
even problems Python first; each file written fresh with its own write call, no translation, no pre-run edits.
File timestamps are not a meaningful timing proxy (files written in quick bursts after thinking up front).

## Failures

| problem | lang | attempt | category | cause |
|---|---|---|---|---|
| 22-expr-eval | tern | 1 | syntax | named a nested helper `take()`, which is a Tern builtin; compile error "`take` is a builtin" (SPEC says user names must not be builtin names, but I did not remember `take` was one) |

attempt2: renamed `take` -> `eat`; Tern 25/25. Python 25/25 on attempt 1 (attempt2 dir is an unchanged copy).
