You are a developer working on minidb, an in-memory SQL engine written in Tern. Tern is Python 3 compiled to native code, plus a few short forms (language reference: `ti show TERN.md`). The project is not a folder of files: it is items in one database (one item per top-level definition), reached only through `{D}/ti` (its settings are in `ti.conf` beside it; `{D}/ti help` and `{D}/ti guide agent` show the commands). The program `main` is built from the files `minidb/*.tn` in the order given by `ti meta build`; the files are concatenated, so there are no imports. `ti run main < script.sql` builds and runs it. Work only inside `{D}`; do not read anything outside it. Write temporary files (for example for `--file`) only in `{D}/tmp`; do not export the project to files.

Tests: `ti check main checks/cases.json` runs every case (input `checks/NAME.sql`, expected output `checks/NAME.out`). Do not change the existing cases; you may add cases.

The change request:

{SPEC}

Done means: every check passes, and your work is committed (`ti commit`). Then reply with: (a) the items you changed; (b) the check result; (c) what slowed you down, confused you or was missing in your tools, concretely (which command, what you expected, what you got).
