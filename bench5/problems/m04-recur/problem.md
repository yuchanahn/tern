# m04-recur

Read all of standard input; write to standard output.

Recurring calendar events. Input: event lines, then a line `---`, then query lines. All dates are written `YYYY-MM-DD` and lie between 2000-01-01 and 2099-12-31; nothing happens after 2099-12-31. Fields are separated by single spaces.

Event line: `NAME START RULE OPTIONS`, where NAME is lowercase letters (unique) and START a date. RULE is one of:
- `daily N` — START, START+N days, START+2N days, ...
- `weekly N DAYS` — DAYS is a comma list of `Mon Tue Wed Thu Fri Sat Sun`. Weeks run Monday to Sunday; the week containing START is week 0. The event happens on the listed weekdays of weeks 0, N, 2N, ..., but never before START.
- `monthly N day D` — day D (1–31) of START's month and of every N-th month after it; a month with no day D is skipped. Never before START.
- `monthly N last DAY` — the last DAY (a weekday name) of those months. Never before START.
- `monthly N nth K DAY` — the K-th (1–5) DAY of those months; a month without one is skipped. Never before START.
- `yearly N` — START's month and day in START's year and every N-th year after it; a year with no such date (February 29) is skipped.

OPTIONS, zero or more, in any order: `until DATE` (no occurrence after DATE), `count C` (only the first C dates the rule produces), `except D1,D2,...` (these dates are removed; removed dates still count toward `count`). N, D, K, C are positive integers.

Queries:
- `list NAME FROM TO` — the event's dates from FROM to TO (inclusive), space-separated on one line, or `none`.
- `count NAME FROM TO` — how many.
- `next DATE` — the first date on or after DATE with any event, then the names of all events on that date in alphabetical order: `2024-03-05 gym standup`; or `none`.
- `busy FROM TO` — how many different dates from FROM to TO have at least one event.

An unknown NAME prints `unknown`. Each query prints one line. FROM is never after TO.

Example input:
```
standup 2024-01-31 weekly 1 Mon,Wed,Fri until 2024-02-14 except 2024-02-07
rent 2024-01-31 monthly 1 day 31 count 4
board 2024-01-01 monthly 2 last Fri
book 2024-01-01 monthly 1 nth 5 Thu
leap 2024-02-29 yearly 1
gym 2024-02-03 daily 3 count 5 except 2024-02-06
---
list standup 2024-01-01 2024-03-01
list rent 2024-01-01 2025-12-31
list board 2024-01-01 2024-06-30
list book 2024-01-01 2024-12-31
list leap 2024-01-01 2036-12-31
list gym 2024-01-01 2024-12-31
count book 2000-01-01 2099-12-31
next 2024-02-14
next 2099-12-30
busy 2024-02-01 2024-02-29
list nobody 2024-01-01 2024-01-02
```
Example output:
```
2024-01-31 2024-02-02 2024-02-05 2024-02-09 2024-02-12 2024-02-14
2024-01-31 2024-03-31 2024-05-31 2024-07-31
2024-01-26 2024-03-29 2024-05-31
2024-02-29 2024-05-30 2024-08-29 2024-10-31
2024-02-29 2028-02-29 2032-02-29 2036-02-29
2024-02-03 2024-02-09 2024-02-12 2024-02-15
318
2024-02-14 standup
2099-12-31 book
8
unknown
```
