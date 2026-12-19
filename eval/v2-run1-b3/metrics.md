| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| j01-json-pretty | 937 | 323 | 2.90 | ok | ok | 1 | 1 |
| j02-c-braces | 346 | 369 | 0.94 | ok | ok | 1 | 1 |
| j03-ledger | 473 | 583 | 0.81 | ok | ok | 1 | 1 |
| j04-recur | 511 | 521 | 0.98 | ok | ok | 1 | 1 |
| j05-template | 412 | 384 | 1.07 | ok | ok | 1 | 1 |
| j06-sales-table | 289 | 321 | 0.90 | ok | ok | 1 | 1 |
| j07-c-expr | 674 | 646 | 1.04 | ok | ok | 1 | 1 |
| j08-csv-multiline | 272 | 329 | 0.83 | ok | ok | 1 | 1 |
| j09-log-hours | 480 | 853 | 0.56 | ok | ok | 1 | 1 |
| j10-escapes | 539 | 587 | 0.92 | ok | ok | 1 | 1 |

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
  "tokens_first_total": 4933,
  "tokens_final_total": 4933,
  "tokens_all_attempts_total": 4933,
  "runtime_final_total_s": 0.64,
  "tokens_to_first_pass_total": 4933,
  "write_gap_median_s": 0.1,
  "tokens_final_plus_spec": 6453
 },
 "py": {
  "problems": 10,
  "first_try_pass": 10,
  "final_pass": 10,
  "mean_attempts_to_pass": 1.0,
  "tokens_first_total": 4916,
  "tokens_final_total": 4916,
  "tokens_all_attempts_total": 4916,
  "runtime_final_total_s": 0.69,
  "tokens_to_first_pass_total": 4916,
  "write_gap_median_s": 7.8
 },
 "spec_tokens": 1520,
 "breakeven_problems_per_context": null
}
```
