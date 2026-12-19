# 19-toposort

Read all of standard input; write to standard output.

Input: N M, then M lines `u v` meaning u must come before v. Nodes are 1..N. Duplicate edges may occur; an edge u u is a cycle.
Output: the lexicographically smallest ordering of 1..N that respects all constraints (space-separated, one line), or the single word CYCLE if none exists. N up to 100000, M up to 200000.
