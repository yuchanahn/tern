# Change request: aggregate functions, GROUP BY and HAVING

Add grouping and aggregates to SELECT. Grammar: `SELECT ... FROM t [WHERE e] [GROUP BY e, ...] [HAVING e] [ORDER BY ...] [LIMIT ...]`.

Aggregate functions (name case-insensitive):
- `COUNT(*)` counts rows of the group. `COUNT(e)` counts rows where e is not NULL.
- `SUM(e)`: INT if every non-NULL value is INT, otherwise REAL. `AVG(e)`: always REAL. `MIN(e)`, `MAX(e)`: work on numbers (INT and REAL compare by value, the result keeps the value's own type) and on TEXT (string order); a group mixing TEXT and numbers is an error `cannot compare INT with TEXT` (or `REAL with TEXT`, in the order the values are met, as the existing comparison reports it).
- NULL values are ignored. When a group has no non-NULL value, SUM/AVG/MIN/MAX give NULL and COUNT gives 0.
- SUM or AVG of a TEXT or BOOLEAN value: error `function SUM expects a number, got TEXT` (same wording as the existing numeric functions, with the function's name).
- Wrong number of arguments: same error wording as scalar functions, e.g. `function SUM expects 1 argument, got 2`. `*` is accepted only by COUNT; `SUM(*)` is a syntax error.

Grouping:
- With GROUP BY, rows that pass WHERE are grouped by the values of the GROUP BY expressions; NULLs group together; INT 1 and REAL 1.0 are the same key. Each group gives one output row.
- Without GROUP BY, a SELECT whose select list or HAVING uses an aggregate is one group of all rows that pass WHERE, and gives exactly one row even when no row passes.
- In a grouped query every column reference in SELECT, HAVING and ORDER BY must be inside an aggregate, or the whole expression must be the same as one GROUP BY expression (same expression after ignoring case of keywords and identifiers; a plain column `price` matches `GROUP BY price`). An expression built only from GROUP BY expressions, constants and aggregates is allowed (`UPPER(dept)` with `GROUP BY dept`). Otherwise: error `column NAME must appear in GROUP BY or be used in an aggregate` naming the first offending column in reading order (select list, then HAVING, then ORDER BY). `SELECT *` in a grouped query is that same error for the table's first column.
- HAVING filters groups; it must be BOOLEAN or NULL like WHERE (error `HAVING expects BOOLEAN, got INT`). HAVING without GROUP BY and without aggregates anywhere makes the whole table one group.
- An aggregate in WHERE: error `aggregate functions are not allowed in WHERE`. An aggregate inside another aggregate: error `aggregate functions cannot be nested`. An aggregate in GROUP BY: error `aggregate functions are not allowed in GROUP BY`.
- Output order without ORDER BY: groups in order of their first row in the table. ORDER BY may use output aliases, GROUP BY expressions and aggregates (also ones not in the select list). DISTINCT, LIMIT and OFFSET apply after grouping and ordering, as now.
- Column headers: as for any expression, the text as written (`COUNT(*)`, `sum(qty)`), or the alias.
- REAL results print with the existing number formatting; AVG of INT values 1, 2 prints `1.5`.
- An UPDATE or DELETE never accepts aggregates: an aggregate in their WHERE is the WHERE error above; in an UPDATE SET expression: error `aggregate functions are not allowed in UPDATE`.

Everything else keeps working exactly as before (all existing tests must still pass).
