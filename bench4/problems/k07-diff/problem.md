# k07-diff

Read all of standard input; write to standard output.

Input: two texts A and B, separated by a line containing exactly `---` (the first such line). Each text is a list of lines (possibly empty); a final newline at the end of the input does not add an empty line to B. Each text has at most 1500 lines.

Output an edit script that turns A into B: every line of A appears once, prefixed with `- ` (deleted) or `  ` (two spaces, kept), every line of B appears once, prefixed with `+ ` (inserted) or `  ` (kept), kept lines are equal in A and B, and the order of A's lines and of B's lines is preserved. The script must have the fewest `-` and `+` lines possible.

Among all minimal scripts, output the one that is smallest when compared line by line with the order `-` before `  ` before `+` (at the first line where two scripts differ, the one whose line is a deletion wins; a kept line wins over an insertion).

If both texts are empty, print nothing. Lines may be empty or contain spaces; print them exactly (a kept or deleted empty line is printed as `  ` or `- `).

Example input:
```
a
b
c
a
---
b
a
c
```
Example output:
```
- a
  b
- c
  a
+ c
```
