# k02-calc

Read all of standard input; write to standard output.

Input: one statement per line; empty lines are ignored. A statement is `let NAME = EXPR` or just `EXPR`. Grammar (spaces are allowed anywhere between tokens):
```
expr  = term (("+" | "-") term)*
term  = unary (("*" | "/" | "%") unary)*
unary = "-" unary | power
power = atom ("^" unary)?
atom  = NUMBER | NAME | "(" expr ")"
```
NUMBER is one or more decimal digits; NAME is one or more lowercase letters except `let`. So `-2^2` is `-(2^2)`, `2^3^2` is `2^(3^2)`, and `2^-1` is `2^(-1)`. Integers have unlimited size. `/` is floor division (rounds toward minus infinity) and `%` is the matching remainder (`a % b = a - (a / b) * b`, so it has the sign of b).

Evaluate left to right (both operands of an operator are evaluated left first, then right). Errors, in the order they happen:
- `error: syntax` — the line does not match the grammar (checked before anything is evaluated);
- `error: undefined NAME` — a name used before any `let` gave it a value;
- `error: division by zero`;
- `error: negative exponent` — `a ^ b` with b < 0;
- `error: too big` — `a ^ b` with b > 10000 and a not in {-1, 0, 1}.
The first error stops the line; a failed `let` leaves the variable unchanged.

Output: one line per statement: the value of an `EXPR`, `NAME = VALUE` for a `let`, or the error.

Example input:
```
-2^2
2^3^2
let x = -7 / 2
x % -3 + 10
let y = y + 1
2 ^ -1
(1 + 2
let = 3
3 * (2 - 2) / 0 + q
```
Example output:
```
-4
512
x = -4
9
error: undefined y
error: negative exponent
error: syntax
error: syntax
error: division by zero
```
