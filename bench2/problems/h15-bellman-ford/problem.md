# h15-bellman-ford

Read all of standard input; write to standard output.

Input: N M S, then M lines `u v w`: a directed edge u -> v with integer weight w (may be negative). N <= 1000, M <= 3000.
If some cycle of negative total weight can be reached from S, output the single line NEGATIVE CYCLE. (A negative cycle that S cannot reach does not count.)
Otherwise output one line with N values: the shortest distance from S to each node 1..N, or INF if the node is unreachable.
