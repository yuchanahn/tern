| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| h01-mean | 80 | 100 | 0.80 | ok | ok | 1 | 1 |
| h02-big-div | 72 | 89 | 0.81 | ok | ok | 1 | 1 |
| h03-paragraphs | 90 | 144 | 0.62 | ok | ok | 1 | 1 |
| h04-subtree | 198 | 225 | 0.88 | ok | ok | 1 | 1 |
| h05-ranking | 155 | 163 | 0.95 | ok | ok | 1 | 1 |
| h06-grid-ops | 317 | 361 | 0.88 | ok | ok | 1 | 1 |
| h07-dates | 240 | 157 | 1.53 | ok | ok | 1 | 1 |
| h08-csv | 244 | 312 | 0.78 | FAIL | FAIL | 2 | 2 |
| h09-meetings | 79 | 97 | 0.81 | ok | ok | 1 | 1 |
| h10-fib-mod | 124 | 141 | 0.88 | ok | ok | 1 | 1 |
| h11-path-count | 230 | 265 | 0.87 | ok | ok | 1 | 1 |
| h12-justify | 220 | 240 | 0.92 | ok | ok | 1 | 1 |
| h13-window-max | 111 | 159 | 0.70 | ok | ok | 1 | 1 |
| h14-roman | 233 | 258 | 0.90 | ok | ok | 1 | 1 |
| h15-bellman-ford | 202 | 242 | 0.83 | ok | ok | 1 | 1 |

Notes: tokens = legacy Claude BPE, comments and blank lines removed. Output tokens are the proxy for
generation time (decode time is roughly linear in output tokens). write_gap_median_s = median seconds between
consecutive attempt-1 file writes (includes thinking; noisy). breakeven = spec tokens / tokens saved per problem.

```
{
 "tern": {
  "problems": 15,
  "first_try_pass": 14,
  "final_pass": 15,
  "mean_attempts_to_pass": 1.07,
  "tokens_first_total": 2594,
  "tokens_final_total": 2595,
  "tokens_all_attempts_total": 5189,
  "tokens_to_first_pass_total": 2838,
  "write_gap_median_s": 0.1,
  "tokens_final_plus_spec": 4085
 },
 "py": {
  "problems": 15,
  "first_try_pass": 14,
  "final_pass": 15,
  "mean_attempts_to_pass": 1.07,
  "tokens_first_total": 2952,
  "tokens_final_total": 2953,
  "tokens_all_attempts_total": 5905,
  "tokens_to_first_pass_total": 3264,
  "write_gap_median_s": 0.1
 },
 "spec_tokens": 1490,
 "breakeven_problems_per_context": 62.4
}
```
