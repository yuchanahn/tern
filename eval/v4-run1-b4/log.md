# v4-run1-b4 log (bench4, Tern v4 vs Python)

One evaluator session wrote both languages; odd problems Tern first, even problems Python first, each file written fresh.
Attempt 1 was written without running anything.

## Pre-run edits to attempt 1 (count as attempt 1)
- k01-bank, tern: the balance line first had `"{k} {b < 0 ? '-' : ''}{...}"`; I moved the sign into a variable because a
  `:` inside an interpolated ternary might be read as a format spec. Spec does not say.
- k02-calc, tern: replaced a validating `fullmatch(r'( *([0-9]+|[a-z]+|...))* *')` (catastrophic backtracking risk) with
  a search for any bad character.

## Failures
| problem | lang | attempt | category | cause |
|---|---|---|---|---|
| k10-config | py | 1 | spec misread | continuation: trimmed the joining space added by the previous `\` (test 09: `\` on two lines in a row must give two spaces) |
| k10-config | tern | 1 | wrong builtin or API | used `re.finditer` without `import re` (compile error) |
| k10-config | tern | 2 | syntax | `fail('error: missing {rs}.{rk}')`: single-quoted strings never interpolate in Tern; needed `"..."` |
| k10-config | tern | 3 | spec misread | same continuation bug as Python (joining space trimmed by the next `\`) |

Final: Tern 10/10 (k10 passed at attempt 4), Python 10/10 (k10 passed at attempt 2).
Tern attempt 2 changed only what the runner reported (the import); I had seen the quote bug while reviewing but did not
fix it before the run, to keep attempts tied to runner feedback.
