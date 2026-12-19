# j06-sales-table

Read all of standard input; write to standard output.

Input: lines `REGION,PRODUCT,QTY,PRICE` (no quoting; names contain no commas; QTY and PRICE are non-negative integers, PRICE in cents). Empty lines are ignored. Revenue of a line is QTY * PRICE cents.

Output: a table with one row per distinct (REGION, PRODUCT) pair, revenue summed over its lines, rows sorted by revenue descending, then REGION, then PRODUCT (by character code). Columns are Region, Product, Revenue:

```
Region | Product | Revenue
-------+---------+--------
```
- Revenue is written as dollars with `,` between groups of three digits and two decimals: 123456789 cents is `1,234,567.89`, 5 cents is `0.05`.
- Each column's width is the longest entry in it, counting the header and the TOTAL row. Region and Product are left-aligned (padded with spaces on the right), Revenue right-aligned. Cells are joined by ` | `.
- The separator line has `-` across each column's width, joined by `-+-`.
- After the rows: another separator line, then a row with Region `TOTAL`, an empty Product and the total revenue.

Example input:
```
North,Widget,3,1999
South,Gadget,1,5
North,Widget,1,1
```
Example output:
```
Region | Product | Revenue
-------+---------+--------
North  | Widget  |   59.98
South  | Gadget  |    0.05
-------+---------+--------
TOTAL  |         |   60.03
```
