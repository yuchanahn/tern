# FEEDBACK — eval/v1-run1-bench (bench v0 set, Tern v1 vs Python)

Done by the same session right after eval/v1-run1 (bench2). The full feedback, including this run's numbers,
is in ../v1-run1/FEEDBACK.md. Short version for this set:

- Tokens: Tern 3359 vs Python 4160 (0.81). With the 1490-token spec Tern is 4849; break-even 46.5 problems.
- First try: Tern 24/25, Python 25/25. Final: 25/25 both.
- The one Tern failure (22-expr-eval) was naming a parser helper `take`, which is a builtin (category: syntax).
- Biggest savings on text/collection problems (02 0.44, 11 0.56, 07 0.59); smallest on state-heavy ones
  (25-ledger 0.94, 09 0.93, 23 0.92).
- Runtime: Tern 1.0x to 3.1x slower than Python on the largest tests; all far under 10 s.
- I did not read eval/v0-run1, so the v0 vs v1 comparison is left to whoever is allowed to read both.
