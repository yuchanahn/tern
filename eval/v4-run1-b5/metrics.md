| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| m01-sheet | 1358 | 1990 | 0.68 | ok | ok | 1 | 1 |
| m02-mini | 1466 | 2180 | 0.67 | ok | ok | 1 | 1 |
| m03-parens | 563 | 738 | 0.76 | ok | ok | 1 | 1 |
| m04-recur | 1110 | 1333 | 0.83 | ok | ok | 1 | 1 |
| m05-life | 282 | 547 | 0.52 | ok | ok | 1 | 1 |
| m06-words | 603 | 774 | 0.78 | ok | ok | 1 | 1 |
| m07-trains | 417 | 556 | 0.75 | ok | ok | 1 | 1 |
| m08-elevator | 708 | 882 | 0.80 | ok | ok | 1 | 1 |
| m09-decimal | 1081 | 1052 | 1.03 | ok | ok | 1 | 1 |
| m10-jsonq | 1329 | 1509 | 0.88 | ok | ok | 1 | 1 |

Notes: tokens = legacy Claude BPE, comments and blank lines removed. Output tokens are the proxy for
generation time (decode time is roughly linear in output tokens). write_gap_median_s = median seconds between
consecutive attempt-1 file writes (includes thinking; noisy). breakeven = spec tokens / tokens saved per problem.
tokens_all_attempts_total and tokens_to_first_pass_total count a file only in attempts where it changed.
runtime_final_total_s = sum over problems of the slowest test's wall time in the final attempt.

```
{
 "tern": {
  "problems": 10,
  "first_try_pass": 10,
  "final_pass": 10,
  "mean_attempts_to_pass": 1.0,
  "tokens_first_total": 8917,
  "tokens_final_total": 8917,
  "tokens_all_attempts_total": 8917,
  "runtime_final_total_s": 3.52,
  "tokens_to_first_pass_total": 8917,
  "write_gap_median_s": 25.5,
  "tokens_final_plus_spec": 10609
 },
 "py": {
  "problems": 10,
  "first_try_pass": 10,
  "final_pass": 10,
  "mean_attempts_to_pass": 1.0,
  "tokens_first_total": 11561,
  "tokens_final_total": 11561,
  "tokens_all_attempts_total": 11561,
  "runtime_final_total_s": 1.36,
  "tokens_to_first_pass_total": 11561,
  "write_gap_median_s": 20.6
 },
 "spec_tokens": 1692,
 "breakeven_problems_per_context": 6.4
}
```
