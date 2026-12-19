# 16-merge-intervals

Read all of standard input; write to standard output.

Input: N, then N lines `l r` (l <= r, integers) describing closed intervals [l, r].
Merge every pair of intervals that share at least one point (so [1,4] and [4,5] merge, [1,2] and [3,4] do not), repeatedly, until no two overlap.
Output: the resulting intervals sorted by start, one per line as `l r`.
