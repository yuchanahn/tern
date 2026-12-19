# k01-bank

Read all of standard input; write to standard output.

Input: one command per line (empty lines are ignored; fields are separated by one or more spaces). Line numbers count every input line from 1, empty lines included.

Commands:
- `open NAME AMOUNT` opens an account with that starting balance (AMOUNT may be `0`). Rejected with `exists` if NAME is open.
- `deposit NAME AMOUNT`
- `withdraw NAME AMOUNT` — rejected with `insufficient` if the balance would go below minus the account's overdraft limit.
- `transfer FROM TO AMOUNT` — rejected with `same account` if FROM equals TO; otherwise the `insufficient` rule applies to FROM.
- `limit NAME AMOUNT` sets the overdraft limit (initially 0; AMOUNT may be `0`).
- `close NAME` — rejected with `nonzero balance` unless the balance is exactly 0. A closed name may be opened again (as a new account, limit 0).
- `month` — for every open account: if the balance is negative it pays a fee of 5% of the debt, rounded half up to the cent, but at least 1.00; if the balance is positive it earns interest of 0.1%, rounded down to the cent. A fee may take the balance below the limit.

NAME is letters and digits, case-sensitive. AMOUNT is digits with an optional `.` followed by one or two digits (`7`, `7.5`, `0.05`); anything else (`.5`, `5.`, `1.234`, `-3`, `1e3`) is rejected with `bad amount`. AMOUNT must be greater than 0 except for `open` and `limit`, where 0 is allowed; otherwise `bad amount`.

Checks happen in this order, and the first failing one gives the reason: unknown command or wrong number of fields → `syntax`; bad amount → `bad amount`; an account that is not open (FROM first, then TO) → `no account` (for `open`, the `exists` check replaces this); then the command's own rule. A rejected command changes nothing.

Output: one line `line K: REASON` per rejected command, in order; then one line per open account, sorted by name (plain string order), as `NAME BALANCE` with the balance written with exactly two decimals and a leading `-` if negative (`-0.50`, `12.00`).

Example input:
```
open alice 100
open bob 0.5
withdraw bob 1
limit bob 20
withdraw bob 10.25
transfer alice bob 30.10
transfer bob bob 1
deposit carol 5
deposit alice 1.234
month
close bob
open alice 3
```
Example output:
```
line 3: insufficient
line 7: same account
line 8: no account
line 9: bad amount
line 11: nonzero balance
line 12: exists
alice 69.96
bob 20.37
```
