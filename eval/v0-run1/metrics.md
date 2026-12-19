| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| 01-sum-even | 36 | 55 | 0.65 | ok | ok | 1 | 1 |
| 02-word-freq | 107 | 109 | 0.98 | ok | ok | 1 | 1 |
| 03-fizzbuzz | 72 | 129 | 0.56 | ok | ok | 1 | 1 |
| 04-palindromes | 110 | 120 | 0.92 | ok | ok | 1 | 1 |
| 05-running-max | 41 | 59 | 0.69 | ok | ok | 1 | 1 |
| 06-caesar | 110 | 122 | 0.90 | ok | ok | 1 | 1 |
| 07-rle | 71 | 44 | 1.61 | ok | ok | 1 | 1 |
| 08-transpose | 51 | 104 | 0.49 | ok | ok | 1 | 1 |
| 09-balanced | 129 | 169 | 0.76 | ok | ok | 1 | 1 |
| 10-two-sum | 100 | 109 | 0.92 | ok | ok | 1 | 1 |
| 11-anagram-groups | 74 | 121 | 0.61 | ok | ok | 1 | 1 |
| 12-lis | 104 | 95 | 1.09 | ok | ok | 1 | 1 |
| 13-edit-distance | 164 | 177 | 0.93 | ok | ok | 1 | 1 |
| 14-prime-count | 154 | 205 | 0.75 | ok | ok | 1 | 1 |
| 15-spiral | 202 | 218 | 0.93 | ok | ok | 1 | 1 |
| 16-merge-intervals | 100 | 142 | 0.70 | ok | ok | 1 | 1 |
| 17-dijkstra | 208 | 240 | 0.87 | ok | ok | 1 | 1 |
| 18-grid-bfs | 256 | 276 | 0.93 | ok | ok | 1 | 1 |
| 19-toposort | 183 | 232 | 0.79 | ok | ok | 1 | 1 |
| 20-components | 210 | 233 | 0.90 | ok | ok | 1 | 1 |
| 21-knapsack | 101 | 117 | 0.86 | ok | ok | 1 | 1 |
| 22-expr-eval | 365 | 412 | 0.89 | ok | ok | 1 | 1 |
| 23-lru | 183 | 198 | 0.92 | ok | ok | 1 | 1 |
| 24-nqueens | 115 | 127 | 0.91 | ok | ok | 1 | 1 |
| 25-ledger | 501 | 508 | 0.99 | ok | ok | 1 | 1 |

Notes: tokens = legacy Claude BPE, comments and blank lines removed. Output tokens are the proxy for
generation time (decode time is roughly linear in output tokens). write_gap_median_s = median seconds between
consecutive attempt-1 file writes (includes thinking; noisy). breakeven = spec tokens / tokens saved per problem.

```
{
 "tern": {
  "problems": 25,
  "first_try_pass": 25,
  "final_pass": 25,
  "mean_attempts_to_pass": 1.0,
  "tokens_first_total": 3747,
  "tokens_final_total": 3747,
  "tokens_all_attempts_total": 3747,
  "tokens_to_first_pass_total": 3747,
  "write_gap_median_s": 0.1,
  "tokens_final_plus_spec": 6050
 },
 "py": {
  "problems": 25,
  "first_try_pass": 25,
  "final_pass": 25,
  "mean_attempts_to_pass": 1.0,
  "tokens_first_total": 4321,
  "tokens_final_total": 4321,
  "tokens_all_attempts_total": 4321,
  "tokens_to_first_pass_total": 4321,
  "write_gap_median_s": 0.0
 },
 "spec_tokens": 2303,
 "breakeven_problems_per_context": 100.3
}
```
