# j04-recur

Read all of standard input; write to standard output.

Input: the first line is `A B`, two dates `YYYY-MM-DD` with A <= B. Each further non-empty line describes a recurring event, with a NAME made of letters and digits, and a START date:
- `NAME START every Nd`: on START and every N days after it (N >= 1).
- `NAME START monthly`: once a month from START's month on, on START's day of the month; in a month that has fewer days, on its last day instead (the day number is always START's, so `2024-01-31 monthly` gives 01-31, 02-29, 03-31, ...).
- `NAME START weekly D1,D2,...`: on each listed weekday (`Mon Tue Wed Thu Fri Sat Sun`) on or after START.

Dates are in the proleptic Gregorian calendar, years 1000 to 9999. 1970-01-01 was a Thursday.

Output: every occurrence that falls in A..B (inclusive), one per line as `DATE NAME WEEKDAY`, sorted by date and then by name (by character code). Print nothing if there are none.

Example input:
```
2024-01-30 2024-03-02
rent 2023-12-31 monthly
gym 2024-02-27 weekly Tue,Fri
```
Example output:
```
2024-01-31 rent Wed
2024-02-27 gym Tue
2024-02-29 rent Thu
2024-03-01 gym Fri
```
