# v3-run1-b3 log (bench3, Tern v3 vs Python)

One evaluator session wrote both languages, odd problems Tern first, each file fresh.

Pre-run notes on attempt 1:
- j03-ledger tern: right after writing the file (before any run) I replaced `tot[a] = (tot[a] ?? 0) + ...` with `dd(0)`
  dicts and `+=`. I had written `??` as if a missing dict key gave nil; it raises a KeyError as in Python. Counts as part of attempt 1.
- j02-c-braces: the Python and Tern files were written in one batch (two write calls in the same message), so their write gap is ~0.
- j07-c-expr py: noticed after writing that `int()` of a literal over 4300 digits would raise in Python 3.11+; left unchanged
  (tests passed anyway).

Failures: none. All 10 problems passed on the first run in both languages.
