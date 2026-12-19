# m09-decimal

Read all of standard input; write to standard output.

Exact arithmetic with repeating decimals. Each input line is an expression; print its exact value.

Numbers: digits, optionally followed by `.` and one or more digits, optionally followed by a repeating part in parentheses directly after the fractional digits or directly after the `.`: `12`, `0.5`, `1.2(34)` (= 1.2343434...), `0.(3)`, `3.(9)` (= 4). There is no number like `.5` or `5.`; the repeating part needs at least one digit and a `.` before it. Expressions use `+ - * /`, unary `-`, and parentheses (as in `(1 + 2)`) with the usual precedence (unary minus tightest, then `* /`, then `+ -`, left-associative). Spaces may appear between tokens but not inside a number. Note that `(` right after a number's fractional digits starts its repeating part, not a group.

Output, one line per input line:
- the value in decimal: a `-` if negative, the integer part, and if the value is not an integer, `.` followed by the shortest possible digits before the repeating part and then the repeating part in parentheses if the value does not terminate. The repeating part is as short as possible and starts as early as possible: `0.(3)`, `0.1(6)`, `-0.08(3)`, `3.(142857)`, `0.5`, `4`, `0`.
- `undefined` if the expression divides by zero anywhere;
- `error` if the line is not a valid expression (including an empty line).
Every input line gives one output line; a newline at the very end of the input does not start another line. Numbers in the input have at most 30 digits and lines are at most 200 characters; repeating parts in the output can be thousands of digits long.

Example input:
```
1 / 3 + 1 / 6
0.(3) * 3
-1/12
22 / 7
1.2(34) - 0.0(34)
2 * (0.5 - 1)
1 / (1 - 0.(9))
0.1(
1 2
```
Example output:
```
0.5
1
-0.08(3)
3.(142857)
1.2
-1
undefined
error
error
```
