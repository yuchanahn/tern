# h06-grid-ops

Read all of standard input; write to standard output.

Input: `R C Q`, then Q operations on an R x C grid that starts all zeros. Rows/columns are 1-based.
- `set r c v`: cell (r, c) = v
- `addrow r v`: add v to every cell in row r
- `addcol c v`: add v to every cell in column c
- `swap a b`: swap rows a and b (a may equal b)
Output: the final grid, R lines of C space-separated values.
