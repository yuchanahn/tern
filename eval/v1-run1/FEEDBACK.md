# FEEDBACK — eval/v1-run1 (bench2, Tern v1 vs Python)

Also covers the comparison run eval/v1-run1-bench (v0 set, 25 problems), done afterwards by the same session.

## Numbers (tools/metrics.py)

| | bench2 Tern | bench2 Py | bench Tern | bench Py |
|---|---|---|---|---|
| tokens, final total | 2595 | 2953 | 3359 | 4160 |
| ratio Tern/Py | 0.88 | | 0.81 | |
| total incl. spec (1490) | 4085 | 2953 | 4849 | 4160 |
| break-even problems per context | 62.4 | | 46.5 | |
| output tokens to first pass | 2838 | 3264 | 3640 | 4160 |
| first-try pass | 14/15 | 14/15 | 24/25 | 25/25 |
| final pass | 15/15 | 15/15 | 25/25 | 25/25 |
| fix rounds used | 1 | 1 | 1 | 0 |

Failure categories: bench2 h08-csv in BOTH languages = spec misread (problem statement: output `n [f]` has literal
brackets). bench 22-expr-eval Tern only = syntax (named a helper `take`, a builtin). No algorithm, API or
performance failures in either language.

Runtime (largest test, wall clock): Tern 1.0x to 3.4x slower than Python (h13 window-max 0.29 s vs 0.09 s,
14-prime-count 0.69 vs 0.22, h04 subtree 1.07 vs 0.49). Everything stays far under the 10 s limit.

## What was hard or ambiguous in the spec

1. "Your function names must not be Tern builtin names." The builtin list is long and full of ordinary helper names
   (`take`, `drop`, `first`, `last`, `count`, `group`, `window`, `pairs`, `fill`, `grid`, `push`, `heap`). My only
   Tern-specific failure in 40 problems was a recursive-descent parser helper `take()` (22-expr-eval). The error
   message was excellent and the fix took one rename, but this will recur. Suggestion: let user definitions shadow
   builtins (local wins, maybe with a warning), or prefix-free names for the rarely used ones.
2. "`{expr}` interpolates ... write a literal brace as `\{` `\}`" applies to every string, including single-quoted.
   09-balanced needed `"\{"` in three places; it is easy to forget on any task with braces (brackets, JSON, C code).
   Suggestion: make `'...'` raw (no interpolation), so there is an escape hatch that needs no thought.
3. "`fill(n, v)` n copies" vs "`grid(r, c, v=0)` ... containers are copied, rows independent". Does `fill(n, [])`
   give n independent lists? Not stated, so I wrote `[[] for _ in 0..=n]` (h04, h11, 17, 19) to be safe.
4. "`join(xs, sep="")`" does not say whether non-strings are converted. I stored strings on purpose (h14 `str(i)`)
   or printed lists instead (h06). One sentence would settle it.
5. "`ints(s)` all integers in s" does not say that a `-` is read as a sign. "2020-01-05" would give
   [2020, -1, -5]; I split on "-" instead (h07). Worth one example, since dates and ranges like 3-7 are common.
6. Not stated but needed: precedence of `..` against arithmetic (`0..n - 1` worked as hoped), whether
   `while h` works on a `heap` (it did), whether `all(gen)` still works given `all(xs, f?)` (avoided),
   whether `print` takes `sep=`.

## Python habits that leaked
None caused a failure. Tern accepts Python forms I wrote by reflex (chained comparisons `0 <= a < R`,
comprehensions with `..` ranges, tuple assignment without parentheses, `.items()`, `.ljust`, slices), which is
a strength of "Python with differences only". The one reflex that hurt was naming a helper `take`.

## What I wished for (with the problem)
- Dates (h07-dates): Python had `datetime`; Tern has no import, so I hand-wrote days_from_civil.
  Tern 240 tokens vs Python 157 (1.53x, the only problem where Tern was longer) and more risk of a subtle bug.
  A small `date`/`days(y, m, d)` builtin, or allowing a few stdlib modules, would remove this.
- Failure handling (25-ledger): no `try`, so "is this a valid integer" became a regex check
  `x.findall("[+-]?[0-9]+") == [x]`. A `toint(s)` returning nil on failure would be natural.
- Multi-line output: I wrote `print(out.join("\n"))` about 15 times across 40 problems, because `print(list)`
  joins with spaces. A builtin or `print(xs, sep="\n")` documented would save tokens on almost every problem.

## Where Tern helped / hurt
- Helped most on text and collection wrangling: 02-word-freq 0.44, 11-anagram-groups 0.56, 07-rle 0.59,
  05-running-max 0.61, h03-paragraphs 0.62 (`findall`, `tally`, `group`, `runs`, `scan`, `IN.ints`, list printing).
- Helped little on state-heavy or control-flow code: 25-ledger 0.94, 09-balanced 0.93, 23-lru 0.92,
  24-nqueens 0.91, h12-justify 0.92. Savings come from I/O and collection helpers, not from control flow.
- Hurt: missing stdlib (h07), slower runtime (up to 3.4x), and the spec's fixed cost: on bench2 alone Tern plus
  spec (4085 tokens) is larger than Python (2953). It pays off only past roughly 46 to 62 problems per context.
- Accuracy: no measurable difference. Both languages were near the ceiling (39/40 vs 38/40 first try overall).

## Confidence (how sure I was that attempt 1 was right)
Tern 4/5, Python 5/5. The Tern doubts were all about unstated details (points 3 to 6), not the core syntax.

## Problems with this protocol / tools
1. `tokens_all_attempts_total` counts every file in every attempt dir. The protocol says to copy the whole dir to
   attemptN+1, so unchanged files are counted again: Python on bench needed no fix and still shows 8320 = 2 x 4160.
   `tokens_to_first_pass_total` looks right. Suggest counting only files that differ from the previous attempt.
2. `metrics.py -h` treats `-h` as the run dir and crashes writing `-h/metrics.json` (harmless, no file written).
3. One session wrote both languages (no second session available). I alternated order as required, but the
   algorithm was decided once, so first-try pass compares notation, not problem solving.
4. Files were written in quick bursts after planning, so `write_gap_median_s` (0.1 s) means nothing here.
5. Ceiling effect: bench2's traps were reading traps that hit both languages equally (h08). To separate the
   languages on accuracy, the set needs problems where the language itself is a risk (heavy string escaping,
   parsing, error handling, dates, big output), or a weaker model as the writer.
