# m07-trains

Read all of standard input; write to standard output.

Train journeys in one day. Input lines (empty lines are ignored):
- `trip ID S1@HH:MM S2@HH:MM ...` — a train that is at station S1 at that time, then S2, and so on (at least two stops, times strictly increasing, no station twice in one trip). It arrives at and leaves each stop at the time given.
- `transfer S M` — changing trains at station S takes M minutes (default 0 for stations without a `transfer` line).
- `query A B HH:MM` — you are at station A at that time.

Station names and IDs are letters and digits. All times are within one day (00:00–23:59).

You may board a train at any stop where it leaves at or after the time you are there. Staying on the same train costs nothing. If you leave a train at station S at time t, you can board another train at S only if it leaves at or after t + M (M = S's transfer time). At the starting station no transfer time applies.

For each `query`, in input order, print the earliest time you can be at B and, among the ways that reach B at that time, the fewest trains used: `HH:MM K`. If A equals B, print the query's time and 0. If B cannot be reached, print `impossible`. Queries can appear anywhere; all trips and transfers in the whole input apply to every query. There are at most 400 trips with at most 15 stops each and at most 200 queries.

Example input:
```
trip t1 A@08:00 B@08:10 C@08:30
trip t2 B@08:12 D@08:20
trip t3 D@08:21 C@08:25
trip t4 B@08:15 C@08:28
trip t5 C@08:40 A@09:00
transfer D 2
transfer B 3
query A C 08:00
query A C 08:01
query A D 07:00
query B B 10:00
query C B 08:00
query A A 23:59
```
Example output:
```
08:28 2
impossible
impossible
10:00 0
impossible
23:59 0
```
