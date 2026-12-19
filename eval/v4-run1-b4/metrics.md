| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| k01-bank | 612 | 713 | 0.86 | ok | ok | 1 | 1 |
| k02-calc | 820 | 962 | 0.85 | ok | ok | 1 | 1 |
| k03-justify | 372 | 433 | 0.86 | ok | ok | 1 | 1 |
| k04-rooms | 249 | 319 | 0.78 | ok | ok | 1 | 1 |
| k05-fuel | 374 | 436 | 0.86 | ok | ok | 1 | 1 |
| k06-cache | 391 | 407 | 0.96 | ok | ok | 1 | 1 |
| k07-diff | 286 | 428 | 0.67 | ok | ok | 1 | 1 |
| k08-vm | 1226 | 1343 | 0.91 | ok | ok | 1 | 1 |
| k09-linsolve | 380 | 386 | 0.98 | ok | ok | 1 | 1 |
| k10-config | 904 | 1145 | 0.79 | FAIL | FAIL | 4 | 2 |

Notes: tokens = legacy Claude BPE, comments and blank lines removed. Output tokens are the proxy for
generation time (decode time is roughly linear in output tokens). write_gap_median_s = median seconds between
consecutive attempt-1 file writes (includes thinking; noisy). breakeven = spec tokens / tokens saved per problem.
tokens_all_attempts_total and tokens_to_first_pass_total count a file only in attempts where it changed.
runtime_final_total_s = sum over problems of the slowest test's wall time in the final attempt.

```
{
 "tern": {
  "problems": 10,
  "first_try_pass": 9,
  "final_pass": 10,
  "mean_attempts_to_pass": 1.3,
  "tokens_first_total": 5593,
  "tokens_final_total": 5614,
  "tokens_all_attempts_total": 8269,
  "runtime_final_total_s": 1.64,
  "tokens_to_first_pass_total": 8269,
  "write_gap_median_s": 13.8,
  "tokens_final_plus_spec": 7306
 },
 "py": {
  "problems": 10,
  "first_try_pass": 9,
  "final_pass": 10,
  "mean_attempts_to_pass": 1.1,
  "tokens_first_total": 6576,
  "tokens_final_total": 6572,
  "tokens_all_attempts_total": 7721,
  "runtime_final_total_s": 2.1,
  "tokens_to_first_pass_total": 7721,
  "write_gap_median_s": 10.0
 },
 "spec_tokens": 1692,
 "breakeven_problems_per_context": 17.7
}
```
