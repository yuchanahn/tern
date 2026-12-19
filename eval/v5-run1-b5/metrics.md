| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| m01-sheet | 1636 | 1990 | 0.82 | ok | ok | 1 | 1 |
| m02-mini | 2046 | 2180 | 0.94 | ok | ok | 1 | 1 |
| m03-parens | 949 | 738 | 1.29 | ok | ok | 1 | 1 |
| m04-recur | 1458 | 1333 | 1.09 | ok | ok | 1 | 1 |
| m05-life | 384 | 547 | 0.70 | ok | ok | 1 | 1 |
| m06-words | 808 | 774 | 1.04 | ok | ok | 1 | 1 |
| m07-trains | 771 | 556 | 1.39 | ok | ok | 1 | 1 |
| m08-elevator | 827 | 882 | 0.94 | ok | ok | 1 | 1 |
| m09-decimal | 1052 | 1052 | 1.00 | ok | ok | 1 | 1 |
| m10-jsonq | 1447 | 1509 | 0.96 | ok | ok | 1 | 1 |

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
  "tokens_first_total": 11378,
  "tokens_final_total": 11378,
  "tokens_all_attempts_total": 11378,
  "runtime_final_total_s": 1.98,
  "tokens_to_first_pass_total": 11378,
  "write_gap_median_s": 11.6,
  "tokens_final_plus_spec": 13159
 },
 "py": {
  "problems": 10,
  "first_try_pass": 10,
  "final_pass": 10,
  "mean_attempts_to_pass": 1.0,
  "tokens_first_total": 11561,
  "tokens_final_total": 11561,
  "tokens_all_attempts_total": 11561,
  "runtime_final_total_s": 1.64,
  "tokens_to_first_pass_total": 11561,
  "write_gap_median_s": 0.1
 },
 "spec_tokens": 1781,
 "breakeven_problems_per_context": 97.3
}
```
