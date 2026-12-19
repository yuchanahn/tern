# j07-c-expr

Read all of standard input; write to standard output.

Input: lines with integer expressions (empty lines are ignored). Tokens are decimal literals, `+ - * / %`, `(` and `)`, with any spaces between them. Grammar:
```
expr   = term (("+" | "-") term)*
term   = factor (("*" | "/" | "%") factor)*
factor = NUMBER | "-" factor | "(" expr ")"
```
Evaluate with the rules of C on 64-bit signed integers: `/` truncates toward zero, `%` has the sign of its left operand (`a % b = a - (a / b) * b`), and every result of `+ - *`, unary `-`, `/` and `%` wraps around modulo 2^64 into the range -2^63 .. 2^63-1. Operands are evaluated left to right.

Output: one line per expression: its value, or `error: division by zero` if a `/` or `%` has a zero right operand (the first error met from the left wins, and evaluation of that line stops), or `error: syntax` if the line does not match the grammar or contains a literal greater than 9223372036854775807. A syntax error found before any division by zero is reported as a syntax error.

Example input:
```
-7 / 2
7 % -3
9223372036854775807 + 1
1 / (2 - 2)
(1 + 2
```
Example output:
```
-3
1
-9223372036854775808
error: division by zero
error: syntax
```
