# v2-run1-b3 log (bench3, Tern v2 vs Python)

Setup: one evaluator session wrote both languages, alternating (odd problems Tern first), each file fresh, no translation.
Attempt 1 for bench3 (and then bench2) was written cold before the compiler was built (it needed libgc-dev and libgmp-dev,
installed with the user's approval), so no code was executed before freezing.

Pre-run edits to attempt 1 (count as attempt 1):
- j01-json-pretty, py: added `sys.set_int_max_str_digits(0)` right after writing (integers "of any size"; Python 3.11+ limits int<->str to 4300 digits).

Failures: none. All 10 Tern and 10 Python solutions passed on attempt 1, so no fix rounds were run.

Runtime note: the first test run of each Tern program includes the C compile (cache miss), so the first metrics run reported
Tern 2.45 s vs Python 0.79 s. After re-running the tests with a warm cache the stored totals are Tern 0.64 s vs Python 0.69 s.
