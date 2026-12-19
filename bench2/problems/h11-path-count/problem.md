# h11-path-count

Read all of standard input; write to standard output.

Input: N M, then M lines `u v`: undirected edges between nodes 1..N. Parallel edges are distinct edges (two parallel edges give two different paths); self-loops never lie on a shortest path.
Output: the number of distinct shortest paths from node 1 to node N, modulo 1000000007 (0 if N is unreachable; 1 if N = 1). N up to 100000, M up to 200000.
