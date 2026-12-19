# Change request: column defaults and ALTER TABLE

1. Defaults. A column definition in CREATE TABLE may end with `DEFAULT literal` after or between its other constraints (`qty INT NOT NULL DEFAULT 0`, `name TEXT DEFAULT 'x' NOT NULL`). The literal is a number (optionally preceded by `-`), a string, NULL, TRUE or FALSE. The default is converted to the column type when the table is created, with the same rules and error messages as INSERT (e.g. `cannot store TEXT in INT column: qty`); on error the table is not created. `PRIMARY KEY` with a DEFAULT other than NULL is allowed. When an INSERT omits a column, the column gets its default (NULL if it has none), then the usual NOT NULL / PRIMARY KEY checks apply.

2. `ALTER TABLE t ADD [COLUMN] name TYPE [NOT NULL] [DEFAULT literal]` (constraints in any order) appends a column. Existing rows get the default (NULL if none). Errors: `PRIMARY KEY` in ADD gives `cannot add a PRIMARY KEY column`; NOT NULL without a DEFAULT (or with DEFAULT NULL) on a table that has rows gives `cannot add NOT NULL column NAME without a default`; a name that exists gives the existing `duplicate column name: NAME`. Prints `OK`.

3. `ALTER TABLE t DROP [COLUMN] name` removes the column and its values. Errors: `no such column: NAME`; dropping the primary key column gives `cannot drop primary key column NAME`; dropping the last remaining column gives `cannot drop the only column of TABLE`. Prints `OK`.

4. `ALTER TABLE t RENAME [COLUMN] old TO new` renames a column (error `no such column: OLD`, or `duplicate column name: NEW` if new exists, also when new equals old). `ALTER TABLE t RENAME TO u` renames the table (error `table already exists: U` if u exists, also when u equals t). Both print `OK`. Names are case-insensitive and stored lowercase as today; error messages show them lowercase.

5. All ALTER forms on a missing table: `no such table: T`. A failing ALTER changes nothing. `SELECT *` lists columns in their current order (added columns last). Constraints of renamed columns and tables keep working (NOT NULL, PRIMARY KEY, defaults).

Everything else keeps working exactly as before (all existing tests must still pass).
