# k09-linsolve

Read all of standard input; write to standard output.

Input: first line N (1 ≤ N ≤ 30). Then N lines of N+1 integers `a1 ... aN b` (absolute value at most 10^9), the equation a1·x1 + ... + aN·xN = b.

Output: if the system has exactly one solution, N lines `xI = VALUE` where VALUE is the exact rational value in lowest terms: an integer as `-7`, otherwise `P/Q` with Q > 1 and the sign on P (`-3/4`). If it has no solution print `no solution`; if it has infinitely many print `infinitely many`.

Example input:
```
3
2 1 -1 8
-3 -1 2 -11
-2 1 2 -3
```
Example output:
```
x1 = 2
x2 = 3
x3 = -1
```
