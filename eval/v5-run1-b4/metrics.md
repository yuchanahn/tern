| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| k01-bank | 686 | 713 | 0.96 | ok | ok | 1 | 1 |
| k02-calc | 1128 | 962 | 1.17 | ok | ok | 1 | 1 |
| k03-justify | 477 | 433 | 1.10 | ok | ok | 1 | 1 |
| k04-rooms | 313 | 319 | 0.98 | ok | ok | 1 | 1 |
| k05-fuel | 411 | 436 | 0.94 | ok | ok | 1 | 1 |
| k06-cache | 408 | 407 | 1.00 | ok | ok | 1 | 1 |
| k07-diff | 398 | 428 | 0.93 | ok | ok | 1 | 1 |
| k08-vm | 1475 | 1343 | 1.10 | ok | ok | 1 | 1 |
| k09-linsolve | 379 | 386 | 0.98 | ok | ok | 1 | 1 |
| k10-config | 1116 | 1145 | 0.97 | FAIL | FAIL | 2 | 2 |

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
  "mean_attempts_to_pass": 1.1,
  "tokens_first_total": 6755,
  "tokens_final_total": 6791,
  "tokens_all_attempts_total": 7871,
  "runtime_final_total_s": 1.56,
  "tokens_to_first_pass_total": 7871,
  "write_gap_median_s": 9.1,
  "tokens_final_plus_spec": 8572
 },
 "py": {
  "problems": 10,
  "first_try_pass": 9,
  "final_pass": 10,
  "mean_attempts_to_pass": 1.1,
  "tokens_first_total": 6576,
  "tokens_final_total": 6572,
  "tokens_all_attempts_total": 7721,
  "runtime_final_total_s": 1.99,
  "tokens_to_first_pass_total": 7721,
  "write_gap_median_s": 0.1
 },
 "spec_tokens": 1781,
 "breakeven_problems_per_context": null
}
```
