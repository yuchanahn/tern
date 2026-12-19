# j03-ledger

Read all of standard input; write to standard output.

Input: lines of the form `DATE ACCOUNT AMOUNT`. Fields are separated by one or more spaces or tabs; leading and trailing whitespace is allowed. Lines that are empty or only whitespace are ignored. Lines are numbered from 1, counting every line including ignored ones.

A line is valid when it has exactly three fields and:
- DATE is `YYYY-MM-DD` with exactly 4, 2 and 2 digits, year at least 1000, and a real date in the Gregorian calendar (leap years: divisible by 4, except centuries not divisible by 400);
- ACCOUNT is a letter followed by letters, digits or `_` (ASCII only);
- AMOUNT is an optional `-` followed by one or more digits (leading zeros allowed; no `+`, decimal point or exponent). It can be larger than 64 bits.

Output: for every account that has valid lines, sorted by name (by character code, so uppercase before lowercase), print `ACCOUNT TOTAL COUNT` where TOTAL is the sum of its amounts and COUNT is its number of valid lines. Then print `invalid: ` followed by the numbers of the invalid lines in increasing order separated by spaces, or `invalid: none`.

Example input:
```
2024-02-29 cash 10
2023-02-29 cash 10
2024-03-01 bank -007
2024-03-01 bank +5
```
Example output:
```
bank -7 1
cash 10 1
invalid: 2 4
```
