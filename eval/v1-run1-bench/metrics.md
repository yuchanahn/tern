| problem | Tern tok | Py tok | ratio | Tern 1st | Py 1st | Tern tries | Py tries |
|---|---|---|---|---|---|---|---|
| 01-sum-even | 32 | 51 | 0.63 | ok | ok | 1 | 1 |
| 02-word-freq | 38 | 87 | 0.44 | ok | ok | 1 | 1 |
| 03-fizzbuzz | 99 | 121 | 0.82 | ok | ok | 1 | 1 |
| 04-palindromes | 94 | 112 | 0.84 | ok | ok | 1 | 1 |
| 05-running-max | 37 | 61 | 0.61 | ok | ok | 1 | 1 |
| 06-caesar | 107 | 132 | 0.81 | ok | ok | 1 | 1 |
| 07-rle | 26 | 44 | 0.59 | ok | ok | 1 | 1 |
| 08-transpose | 57 | 88 | 0.65 | ok | ok | 1 | 1 |
| 09-balanced | 148 | 160 | 0.93 | ok | ok | 1 | 1 |
| 10-two-sum | 109 | 135 | 0.81 | ok | ok | 1 | 1 |
| 11-anagram-groups | 66 | 117 | 0.56 | ok | ok | 1 | 1 |
| 12-lis | 64 | 95 | 0.67 | ok | ok | 1 | 1 |
| 13-edit-distance | 148 | 165 | 0.90 | ok | ok | 1 | 1 |
| 14-prime-count | 144 | 191 | 0.75 | ok | ok | 1 | 1 |
| 15-spiral | 193 | 214 | 0.90 | ok | ok | 1 | 1 |
| 16-merge-intervals | 101 | 134 | 0.75 | ok | ok | 1 | 1 |
| 17-dijkstra | 170 | 214 | 0.79 | ok | ok | 1 | 1 |
| 18-grid-bfs | 211 | 291 | 0.73 | ok | ok | 1 | 1 |
| 19-toposort | 182 | 237 | 0.77 | ok | ok | 1 | 1 |
| 20-components | 146 | 210 | 0.70 | ok | ok | 1 | 1 |
| 21-knapsack | 110 | 128 | 0.86 | ok | ok | 1 | 1 |
| 22-expr-eval | 281 | 318 | 0.88 | FAIL | ok | 2 | 1 |
| 23-lru | 168 | 183 | 0.92 | ok | ok | 1 | 1 |
| 24-nqueens | 115 | 127 | 0.91 | ok | ok | 1 | 1 |
| 25-ledger | 513 | 545 | 0.94 | ok | ok | 1 | 1 |

Notes: tokens = legacy Claude BPE, comments and blank lines removed. Output tokens are the proxy for
generation time (decode time is roughly linear in output tokens). write_gap_median_s = median seconds between
consecutive attempt-1 file writes (includes thinking; noisy). breakeven = spec tokens / tokens saved per problem.
tokens_all_attempts_total and tokens_to_first_pass_total count a file only in attempts where it changed.
runtime_final_total_s = sum over problems of the slowest test's wall time in the final attempt.

```
{
 "tern": {
  "problems": 25,
  "first_try_pass": 24,
  "final_pass": 25,
  "mean_attempts_to_pass": 1.04,
  "tokens_first_total": 3359,
  "tokens_final_total": 3359,
  "tokens_all_attempts_total": 3640,
  "runtime_final_total_s": 5.34,
  "tokens_to_first_pass_total": 3640,
  "write_gap_median_s": 0.1,
  "tokens_final_plus_spec": 4849
 },
 "py": {
  "problems": 25,
  "first_try_pass": 25,
  "final_pass": 25,
  "mean_attempts_to_pass": 1.0,
  "tokens_first_total": 4160,
  "tokens_final_total": 4160,
  "tokens_all_attempts_total": 4160,
  "runtime_final_total_s": 2.92,
  "tokens_to_first_pass_total": 4160,
  "write_gap_median_s": 0.1
 },
 "spec_tokens": 1490,
 "breakeven_problems_per_context": 46.5
}
```
