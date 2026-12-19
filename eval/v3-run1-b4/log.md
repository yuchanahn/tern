# v3-run1-b4 log (bench4, Tern v3 vs Python)

One evaluator session wrote both languages, odd problems Tern first, each file fresh.

Pre-run notes on attempt 1:
- k02-calc py: while writing attempt 1 (before any run) I added `sys.set_int_max_str_digits(0)` after realising big powers exceed Python's 4300-digit str limit. Counts as part of attempt 1.
- k05-fuel: the Tern and Python files were written in one batch (two write calls in the same message), so their write gap is ~0.

Failures:
| problem | lang | attempt | category | cause |
|---|---|---|---|---|
| k10-config | tern | 1 | syntax | used `memo` as a variable name (`memo = {}`); `memo` is a keyword for cached functions, so the program did not compile |
| k10-config | tern | 2 | spec misread | line continuation: treated the joining space as part of the next line's text, so a following `\`-only line stripped it (`' z'` instead of `'  z'`) |
| k10-config | py | 1 | spec misread | same continuation misreading as Tern attempt 2 |

Tern attempt 2 fixed only the compile error (so as not to carry over the Python fix); the continuation fix was applied in attempt 3 after the same failure showed up.
