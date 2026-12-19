# m08-elevator

Read all of standard input; write to standard output.

Simulate one elevator. Input: first line `F CAP` (floors 1..F, capacity CAP ≥ 1 people). Then requests `T FROM TO NAME`, one per line, in non-decreasing order of T: at time T the person NAME (unique) starts waiting at floor FROM to go to floor TO (FROM ≠ TO; going up if TO > FROM, else down). Each floor keeps its waiting people in arrival order (input order for equal T).

The elevator starts at floor 1 with no direction (idle) at time 0. Time goes in steps t = 0, 1, 2, ... At step t, first everyone whose T equals t starts waiting. Then the elevator, at floor f with direction d, does exactly one of: stop at f, move one floor (it is at f+1 or f-1 at step t+1), or stay. A "call" is a floor where someone waits or a rider's destination. Decide as follows:

1. If d is idle: if someone waits at f, d becomes the direction of the first person waiting at f. Otherwise, if there are calls, d becomes the direction of the nearest call floor (up if two are equally near). Otherwise stay.
2. Stop check: riders whose destination is f leave, and then people waiting at f whose direction is d board, in waiting order, while there is room (those who don't fit, or go the other way, keep waiting in order). If anyone left or boarded, this step is a stop (the elevator doesn't move).
3. Otherwise, with d up: if there is a call above f, move up. Else, if there is a call below f, d becomes down and the stop check of rule 2 is done again with the new d; if that is a stop, the step is that stop, else move down. Else d becomes idle and the elevator stays. With d down it is the same with up and down swapped.

Output, for every person leaving or boarding, one line `t out NAME f` or `t in NAME f`, in time order; within a step all leaving lines come first (riders in the order they boarded), then boarding lines. After everyone has been delivered, print `done T` where T is the step of the last line. There are at most 1500 requests, F ≤ 200, and all T ≤ 200000.

Example input:
```
6 2
0 3 5 ann
1 1 2 bob
2 4 1 cat
2 3 6 dan
2 3 1 eve
9 5 6 fay
```
Example output:
```
2 in ann 3
2 in dan 3
5 out ann 5
7 out dan 6
10 in cat 4
12 in eve 3
15 out cat 1
15 out eve 1
16 in bob 1
18 out bob 2
22 in fay 5
24 out fay 6
done 24
```
