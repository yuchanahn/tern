# 17-dijkstra

Read all of standard input; write to standard output.

Input: N M S, then M lines `u v w`: a directed edge u -> v with weight w (0 <= w <= 10^6). Nodes are 1..N. Parallel edges and self-loops may occur. N up to 100000, M up to 200000.
Output: one line with N space-separated values: the shortest distance from S to node 1, 2, ..., N, or -1 if unreachable.
