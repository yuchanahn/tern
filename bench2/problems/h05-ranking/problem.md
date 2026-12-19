# h05-ranking

Read all of standard input; write to standard output.

Input: N, then N lines `name score time` (name has no spaces; score and time are integers).
Order competitors by score descending, then time ascending. Competitors with the same score AND time are tied: they share the same rank and keep their input order relative to each other. Ranks use competition style: after k competitors tied at rank r, the next rank is r + k (e.g. 1 1 3).
Output: N lines `rank name` in that order.
