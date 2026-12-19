| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| h01-mean | 78 | 100 | 0.78 | ok | ok | 1 | 1 |
| h02-big-div | 56 | 89 | 0.63 | ok | ok | 1 | 1 |
| h03-paragraphs | 113 | 122 | 0.93 | ok | ok | 1 | 1 |
| h04-subtree | 199 | 212 | 0.94 | ok | ok | 1 | 1 |
| h05-ranking | 150 | 162 | 0.93 | ok | ok | 1 | 1 |
| h06-grid-ops | 380 | 414 | 0.92 | ok | ok | 1 | 1 |
| h07-dates | 122 | 140 | 0.87 | ok | ok | 1 | 1 |
| h08-csv | 250 | 275 | 0.91 | ok | ok | 1 | 1 |
| h09-meetings | 79 | 96 | 0.82 | ok | ok | 1 | 1 |
| h10-fib-mod | 120 | 138 | 0.87 | ok | ok | 1 | 1 |
| h11-path-count | 235 | 250 | 0.94 | ok | ok | 1 | 1 |
| h12-justify | 273 | 285 | 0.96 | ok | ok | 1 | 1 |
| h13-window-max | 110 | 151 | 0.73 | ok | ok | 1 | 1 |
| h14-roman | 225 | 263 | 0.86 | ok | ok | 1 | 1 |
| h15-bellman-ford | 241 | 264 | 0.91 | ok | ok | 1 | 1 |

Notes: tokens = legacy Claude BPE, comments and blank lines removed. Output tokens are the proxy for
generation time (decode time is roughly linear in output tokens). write_gap_median_s = median seconds between
consecutive attempt-1 file writes (includes thinking; noisy). breakeven = spec tokens / tokens saved per problem.
tokens_all_attempts_total and tokens_to_first_pass_total count a file only in attempts where it changed.
runtime_final_total_s = sum over problems of the slowest test's wall time in the final attempt.

```
{
 "tern": {
  "problems": 15,
  "first_try_pass": 15,
  "final_pass": 15,
  "mean_attempts_to_pass": 1.0,
  "tokens_first_total": 2631,
  "tokens_final_total": 2631,
  "tokens_all_attempts_total": 2631,
  "runtime_final_total_s": 0.78,
  "tokens_to_first_pass_total": 2631,
  "write_gap_median_s": 0.1,
  "tokens_final_plus_spec": 4151
 },
 "py": {
  "problems": 15,
  "first_try_pass": 15,
  "final_pass": 15,
  "mean_attempts_to_pass": 1.0,
  "tokens_first_total": 2961,
  "tokens_final_total": 2961,
  "tokens_all_attempts_total": 2961,
  "runtime_final_total_s": 1.64,
  "tokens_to_first_pass_total": 2961,
  "write_gap_median_s": 0.1
 },
 "spec_tokens": 1520,
 "breakeven_problems_per_context": 69.1
}
```
