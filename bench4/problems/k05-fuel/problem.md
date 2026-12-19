# k05-fuel

Read all of standard input; write to standard output.

Input: first line `N M` (1 ≤ N ≤ 1000, 0 ≤ M ≤ 10000). Second line: N integers, the fuel price per unit in cities 0..N-1 (1 ≤ price ≤ 100). Then M lines `U V D`: a two-way road of length D (1 ≤ D ≤ 100) between cities U and V; driving it uses D units of fuel. Then a line Q (1 ≤ Q ≤ 3) and Q lines `C S T`: a car with a tank of capacity C (1 ≤ C ≤ 100) starts at city S with an empty tank and must reach city T.

In any city the car may buy any whole number of fuel units at that city's price, as long as the tank holds at most C. It may not drive a road longer than the fuel it has.

Output one line per query: the minimum total fuel cost, or `impossible`.

Example input:
```
5 5
10 10 20 12 13
0 1 9
0 2 8
1 2 1
1 3 11
2 3 7
2
10 0 3
20 1 4
```
Example output:
```
170
impossible
```
