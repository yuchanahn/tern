# v5-run1-b5 feedback (Tern-only evaluator session)

## Setup
- One session, Tern only. Python baseline = copy of `eval/v4-run1-b5/py` (made after Tern attempt 1 was frozen), so the
  Python token counts and timings come from another session, and the Python `write_gap_median_s` (0.1 s) is meaningless.
- Installed libgc-dev and libgmp-dev (user approved), built with `sh compiler/build.sh` (fixed point reached).

## Results
- Tern first try 10/10, final 10/10. Python baseline 10/10.
- Tokens: Tern 11,378 (1,138/problem) vs Python 11,561 (1,156/problem); spec 1,781; Tern + spec 13,159; break-even 97 problems.
- Warm run time (second run, slowest test each): Tern 1.98 s vs Python 1.64 s. Tern is faster on 9 of 10; the total is
  dominated by m05 (Tern 1.24 s vs 0.34 s), where the algorithms differ: Python packs each row into a big int and
  works bit-parallel, my Tern solution loops over cells with column sums. m04 also differs a little (I precompute
  all occurrences as day numbers with `days()`; Python uses generators over `date` ordinals).

## What was hard or ambiguous in the spec
- "A name you define (function, variable, method) replaces a builtin or Tern function of that name." I was not sure
  whether a global *variable* called `lines` would change what `IN.lines` means, so I renamed it to `plines` before
  running (m02, m04; logged as a pre-run edit). Same worry for locals named `last`, `first`, `count`, `out`. One
  sentence saying whether a non-function variable shadows a dot-call builtin would remove the doubt.
- `json` is listed as "loads dumps" and `tojson(x, indent=nil, sort_keys=false)`, with no word on `ensure_ascii`.
  m10 needs `ensure_ascii=False` output, so I wrote my own serializer (~150 tokens) instead of trusting `json.dumps`.
- "Unknown escapes keep the backslash" without listing the known ones: I used `chr(8)`/`chr(12)` instead of `"\b"`/`"\f"`.
- `re` "as in Python, match objects too": it was not clear that `re.compile(p).match(s, pos)` (pos argument) works.
  It did (m10).
- "No recursion limit" was the key line for m01 (recursive Tarjan, recursive evaluation) and m02 (100,000-deep calls
  through a recursive tree-walker). Both worked without any stack tricks.

## Python habits that leaked
- Almost everything. Because the spec says "Python code works as written" and "Write Python where unsure", I wrote
  plain Python (classes for parsers, `return`, `isinstance`, `if ...:` with colons) and used few short forms
  (`IN.lines`, `days`/`ymd`). That is why Tern tokens per problem rose from 892 in v4 to 1,138 here and are now
  roughly equal to Python. The short forms are not hard; the spec simply makes Python the safe default.

## What I wished for
- m10: a stated `ensure_ascii` default for `tojson`/`json.dumps`.
- m09: nothing; `Fraction` was exactly what was needed.
- m04: `days`/`ymd` were handy; a month-length builtin (or a statement that `calendar.monthrange` works) would have
  saved a helper.

## Where Tern helped or hurt
- Helped: no recursion limit (m01, m02), native speed (m02, m07, m08 about 2x faster than Python), big ints and
  Fraction as in Python.
- Hurt: only the uncertainty about name shadowing and json escaping, which cost tokens rather than correctness.

## Confidence
- Tern: 4/5 before running (the doubts above), 5/5 after. Python: not written in this session.

## Protocol notes
- Copying the v4 Python baseline makes the Python side a fixed reference; the token comparison then mostly measures
  how much the Tern writer uses short forms, which the v5 spec makes optional.
- `runtime_final_total_s` changed from 2.49 s (first run, cold machine) to 1.98 s (second run) for Tern, so a warm
  rerun matters; the numbers above are from the second run of both languages.
