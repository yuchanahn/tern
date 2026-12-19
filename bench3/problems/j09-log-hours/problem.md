# j09-log-hours

Read all of standard input; write to standard output.

Input: log lines `TIMESTAMP LEVEL MESSAGE`, separated by single spaces (MESSAGE may be empty or missing, and may contain anything). Lines that are empty or only whitespace are ignored. A line is well-formed when:
- TIMESTAMP is exactly `YYYY-MM-DDTHH:MM:SS+HH:MM` or `...-HH:MM` (a UTC offset), all digits, giving a real date and time (hours 00-23, minutes and seconds 00-59), and an offset with hours 00-23 and minutes 00-59;
- LEVEL is exactly `INFO`, `WARN` or `ERROR`.

The local time minus the offset is UTC (`2024-12-31T23:30:00-01:00` is 2025-01-01 00:30 UTC).

Output: first `TOTAL MALFORMED`: the number of non-ignored lines and how many of them are not well-formed. Then, for each UTC hour that has at least one well-formed ERROR line, in time order, `YYYY-MM-DD HH COUNT`.

Example input:
```
2024-12-31T23:30:00-01:00 ERROR disk
2025-01-01T00:10:00+00:00 ERROR
2024-02-30T10:00:00+00:00 ERROR bad date
2024-01-01T10:00:00+00:00 INFO ok
```
Example output:
```
4 1
2025-01-01 00 2
```
