| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| j01-json-pretty | 343 | 569 | 0.60 | ok | ok | 1 | 1 |
| j02-c-braces | 354 | 389 | 0.91 | ok | ok | 1 | 1 |
| j03-ledger | 440 | 532 | 0.83 | ok | ok | 1 | 1 |
| j04-recur | 548 | 584 | 0.94 | ok | ok | 1 | 1 |
| j05-template | 401 | 394 | 1.02 | ok | ok | 1 | 1 |
| j06-sales-table | 283 | 318 | 0.89 | ok | ok | 1 | 1 |
| j07-c-expr | 435 | 523 | 0.83 | ok | ok | 1 | 1 |
| j08-csv-multiline | 256 | 323 | 0.79 | ok | ok | 1 | 1 |
| j09-log-hours | 532 | 465 | 1.14 | ok | ok | 1 | 1 |
| j10-escapes | 549 | 662 | 0.83 | ok | ok | 1 | 1 |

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
  "tokens_first_total": 4141,
  "tokens_final_total": 4141,
  "tokens_all_attempts_total": 4141,
  "runtime_final_total_s": 9.41,
  "tokens_to_first_pass_total": 4141,
  "write_gap_median_s": 6.6,
  "tokens_final_plus_spec": 5948
 },
 "py": {
  "problems": 10,
  "first_try_pass": 10,
  "final_pass": 10,
  "mean_attempts_to_pass": 1.0,
  "tokens_first_total": 4759,
  "tokens_final_total": 4759,
  "tokens_all_attempts_total": 4759,
  "runtime_final_total_s": 0.58,
  "tokens_to_first_pass_total": 4759,
  "write_gap_median_s": 6.7
 },
 "spec_tokens": 1807,
 "breakeven_problems_per_context": 29.2
}
```
