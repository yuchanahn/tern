| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| k01-bank | 645 | 715 | 0.90 | ok | ok | 1 | 1 |
| k02-calc | 674 | 1148 | 0.59 | ok | ok | 1 | 1 |
| k03-justify | 399 | 451 | 0.88 | ok | ok | 1 | 1 |
| k04-rooms | 264 | 329 | 0.80 | ok | ok | 1 | 1 |
| k05-fuel | 347 | 446 | 0.78 | ok | ok | 1 | 1 |
| k06-cache | 428 | 431 | 0.99 | ok | ok | 1 | 1 |
| k07-diff | 326 | 402 | 0.81 | ok | ok | 1 | 1 |
| k08-vm | 1232 | 1365 | 0.90 | ok | ok | 1 | 1 |
| k09-linsolve | 371 | 382 | 0.97 | ok | ok | 1 | 1 |
| k10-config | 1022 | 1224 | 0.83 | FAIL | FAIL | 3 | 2 |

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
  "mean_attempts_to_pass": 1.2,
  "tokens_first_total": 5703,
  "tokens_final_total": 5708,
  "tokens_all_attempts_total": 7742,
  "runtime_final_total_s": 1.28,
  "tokens_to_first_pass_total": 7742,
  "write_gap_median_s": 8.0,
  "tokens_final_plus_spec": 7515
 },
 "py": {
  "problems": 10,
  "first_try_pass": 9,
  "final_pass": 10,
  "mean_attempts_to_pass": 1.1,
  "tokens_first_total": 6887,
  "tokens_final_total": 6893,
  "tokens_all_attempts_total": 8111,
  "runtime_final_total_s": 1.74,
  "tokens_to_first_pass_total": 8111,
  "write_gap_median_s": 8.3
 },
 "spec_tokens": 1807,
 "breakeven_problems_per_context": 15.2
}
```
