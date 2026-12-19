# Change request: CAST, TYPEOF and more text functions

1. `CAST(expr AS type)` where type is INT, INTEGER, REAL or TEXT (case-insensitive). NULL stays NULL. Rules:
   - to INT: INT stays; REAL truncates toward zero (`CAST(-2.7 AS INT)` is -2); BOOLEAN gives 1 or 0; TEXT: after removing leading and trailing spaces, an optional sign and digits only (`' 42 '`, `'-7'`, `'+3'`), else error `cannot cast 'TEXT' to INT` with the original text, e.g. `cannot cast '4.5' to INT`.
   - to REAL: INT and REAL give REAL; BOOLEAN gives 1.0 or 0.0; TEXT: after removing leading and trailing spaces, an optional sign, digits, optionally `.` and digits (at least one digit in total; `'1.'`, `'.5'`, `'-2.25'` are valid), else error `cannot cast 'TEXT' to REAL`.
   - to TEXT: INT and REAL become the text the result table would print for them (REAL `2.5` gives `'2.5'`, `2.0` gives `'2.0'`); BOOLEAN gives `'TRUE'` or `'FALSE'`; TEXT stays.
   - unknown type name: syntax error, the same kind of message the parser gives today for an unexpected token.
   The header of a CAST column is the text as written, like any expression.

2. `TYPEOF(x)` returns the TEXT `'INT'`, `'REAL'`, `'TEXT'`, `'BOOLEAN'` or `'NULL'`.

3. Text functions (NULL argument gives NULL; a non-TEXT argument where TEXT is needed gives the existing error `function NAME expects TEXT, got INT`; arity errors use the existing wording):
   - `TRIM(s)`, `LTRIM(s)`, `RTRIM(s)`: remove spaces (only the space character) from both ends / the start / the end.
   - `REPLACE(s, from, to)`: replaces every occurrence of `from` (non-overlapping, left to right); an empty `from` returns s unchanged.
   - `INSTR(s, sub)`: 1-based position of the first occurrence, 0 if absent; an empty sub gives 1.
   - `REPEAT(s, n)`: s repeated n times (n INT, error `function REPEAT expects INT, got REAL` for another type); n <= 0 gives `''`.

Everything else keeps working exactly as before (all existing tests must still pass).
