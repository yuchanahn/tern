# 25-ledger

Read all of standard input; write to standard output.

Input: first line N, then N command lines. Simulate bank accounts (all balances start at 0). Amounts are integers. A command that breaks any rule below is REJECTED: it changes nothing and increments a rejection counter.
- `open A`: create account A. Rejected if A already exists.
- `deposit A X`: add X. Rejected if A doesn't exist, A is frozen, or X <= 0.
- `withdraw A X`: subtract X. Rejected if A doesn't exist, A is frozen, X <= 0, or the balance is less than X.
- `transfer A B X`: move X from A to B. Rejected if either doesn't exist, A == B, either is frozen, X <= 0, or A's balance is less than X.
- `freeze A`: rejected if A doesn't exist or is already frozen.
- `unfreeze A`: rejected if A is not currently frozen (including if it doesn't exist).
- any other command word: rejected.
Output: one line per existing account, sorted by name in plain ASCII/byte order (uppercase before lowercase): `name balance`, followed by ` frozen` if it is frozen at the end. Then a final line `rejected R`.
