# v5-run1-b4 feedback (Tern-only evaluator session)

## Setup
- One session, Tern only (same session that did bench5 just before). Python baseline = copy of `eval/v4-run1-b4/py`
  (attempt1 and attempt2), made after Tern attempt 1 was frozen; Python token counts and timings come from another
  session and its `write_gap_median_s` is meaningless.

## Results
- Tern first try 9/10, final 10/10 (k10-config needed one fix). Python baseline: 9/10, final 10/10 (it failed the same
  k10 test the same way).
- Tokens (final): Tern 6,791 (679/problem) vs Python 6,572 (657/problem); spec 1,781; Tern + spec 8,572. Tern is longer
  here, so there is no break-even.
- Warm run time (second run, slowest test each): Tern 1.56 s vs Python 1.99 s. Same algorithms on both sides as far as
  I checked (heaps for k04/k05, OrderedDict + expiry heap for k06, Fraction elimination for k09, suffix-LCS table for k07).
  Tern is slower only on k10 (0.10 s vs 0.03 s, small input; compile-cached start-up dominates).

## What was hard or ambiguous
- k10 (problem text, not the language): "a `\` that is the last non-space character before the end of the line ... is
  removed together with the spaces before it" did not say whether the joining space from the previous line counts as
  "spaces before it" when a continuation line is only `\`. I stripped it; the test keeps it.
- Spec: `IN.ints` was the natural reader for k05/k09 and worked; it was not stated what happens with `-` at the start
  of a line after a newline (treated as a sign, as I assumed for k09's negative coefficients).
- Spec: `OrderedDict` "with `move_to_end`, `popitem(last=)`" was exactly the line I needed for k06.
- Spec: `heapq`, `Fraction` and `str.partition` behaved as in Python; no surprises.

## Python habits that leaked
- As in bench5, I wrote plain Python almost everywhere (classes with explicit `return`, colons, `range` loops) and
  used Tern forms only for input (`IN.lines`, `IN.ints`). With the v5 promise that Python works as written, short forms
  felt like a risk with no correctness benefit, so tokens per problem rose from 561 in v4 to 679 and are now above
  Python's 657.

## What I wished for
- k08: a 32-bit wrap helper would have removed `wrap()`; minor.
- k10: nothing from the language.

## Where Tern helped or hurt
- Helped: speed on k07 (3x), k08, k09 (2x); Fraction and OrderedDict as in Python.
- Hurt: nothing at run time; only token count, because I did not use short forms.

## Confidence
- Tern: 4/5 before running, 5/5 after. Python: not written in this session.

## Protocol notes
- With a copied Python baseline, the Tern-vs-Python token ratio mainly measures the Tern writer's style. A v5 writer
  told "Write Python where unsure" can land at or above Python, which is what happened in both sets.
