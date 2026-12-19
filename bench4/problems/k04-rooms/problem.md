# k04-rooms

Read all of standard input; write to standard output.

Input: first line N (1 ≤ N ≤ 200000). Then N lines `ID START END`: ID is a word, START and END are times `HH:MM` (00:00 to 23:59; END may also be `24:00`), START < END.

Process the meetings in order of START time; meetings with the same START are processed longest first (larger END - START), and meetings with equal START and length in input order. Rooms are numbered 1, 2, 3, ...; a room is free for a meeting if every meeting already in it ends at or before the meeting's START (a meeting ending at 10:00 frees its room for one starting at 10:00). Each meeting gets the lowest-numbered free room; a new room is opened only when no existing room is free.

Output: N lines `ID ROOM` in input order, then a line `rooms R` with the number of rooms opened.

Example input:
```
6
a 09:00 10:00
b 09:00 11:30
c 10:00 10:30
d 09:30 10:00
e 10:00 12:00
f 11:30 24:00
```
Example output:
```
a 2
b 1
c 3
d 3
e 2
f 1
rooms 3
```
