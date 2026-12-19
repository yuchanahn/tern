# m01-sheet

Read all of standard input; write to standard output.

A spreadsheet. Input: one definition per line, `CELL = EXPR` (empty lines are ignored). A later definition of the same cell replaces the earlier one. A cell name is one capital letter (the column) and a number 1–99 with no leading zero (the row): `A1`, `Z99`.

EXPR is built from:
- non-negative integers, cell names, `+ - * /` (binary), unary `-`, parentheses
- `SUM(R)`, `MIN(R)`, `MAX(R)` where R is a range `C1:C2` (two cell names; the rectangle they span, corners in any order)

Usual precedence: unary minus binds tightest, then `* /`, then `+ -`; binary operators are left-associative. Spaces may appear between tokens. `/` is integer division that truncates toward zero (`-7 / 2` is `-3`). Numbers can get very large; all arithmetic is exact.

Values:
- An undefined cell used in an expression counts as 0. In a range, undefined cells are skipped; `SUM`, `MIN`, `MAX` of no cells is 0.
- If a cell's expression does not follow the grammar above (including a bad cell name like `A0`, `A100`, `a1`, or a range outside a function), the cell's value is `#SYNTAX` and it refers to nothing.
- A defined cell that can reach itself through references is on a cycle and its value is `#CYCLE`. A range refers to every defined cell in it.
- Otherwise the expression is evaluated left to right: a binary operator evaluates its left operand completely, then its right one; a range visits its cells by row, then by column (A1, B1, A2, B2). Using a cell whose value is an error (`#SYNTAX`, `#CYCLE`, `#DIV0`) stops the evaluation and that error becomes this cell's value. Division by zero gives `#DIV0`.

Output: every defined cell, ordered by column and then by row number (`A2` before `A10` before `B1`), as `CELL VALUE`. There are at most 2600 definitions.

Example input:
```
A1 = 7
A2 = A1 * -2 + 1
A10 = A2 / 4
B1 = SUM(A1:A10) - MAX(B5:A2)
B2 = B3 + 1
B3 = B2
C1 = A1 / (A2 + 13)
C2 = C1 + B2
C3 = 2 +
A1 = 5
D1 = MIN(C3:D3)
```
Example output:
```
A1 5
A2 -9
A10 -2
B1 #CYCLE
B2 #CYCLE
B3 #CYCLE
C1 1
C2 #CYCLE
C3 #SYNTAX
D1 #SYNTAX
```
