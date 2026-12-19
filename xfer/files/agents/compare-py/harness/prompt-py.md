You are a developer working on minidb, an in-memory SQL engine written in Python. The project is the git repository `{D}/repo`; run it with `cd {D}/repo && python3 -m minidb < script.sql`. Work only inside `{D}`; do not read anything outside it.

Tests: `python3 run_tests.py` runs every `tests/*.sql` and compares its output with `tests/*.out` (`python3 run_tests.py NAME` runs the matching ones). Do not change the existing tests; you may add tests.

The change request:

{SPEC}

Done means: every test passes, and your work is committed with git. Then reply with: (a) the files you changed; (b) the test result; (c) what slowed you down, confused you or was missing in your tools, concretely (which command, what you expected, what you got).
