# m02-mini

Read all of standard input; write to standard output.

Write an interpreter for a small language. The input is a program; run it and write what it prints.

Lines: blocks are given by indentation, two spaces per level. Empty lines are ignored. Programs are always syntactically valid as described here.

Statements:
- `fn NAME(A, B, ...)` followed by an indented body: defines a function (only at the top level, zero or more parameters). Functions can be called before their definition line.
- `let NAME = EXPR` sets a variable in the current scope. Each function call has its own scope holding its parameters and its `let` variables; the top level has its own scope too. A function cannot see the caller's or the top level's variables.
- `print EXPR` writes the value on its own line.
- `if EXPR` + block, optionally followed (at the same indentation, on the next non-empty line) by `else` + block.
- `while EXPR` + block.
- `ret EXPR` returns from the function with that value; at the top level it ends the program. A function that ends without `ret` returns 0.

Expressions: integers (no sign; values can get very large and are exact), variables, calls `NAME(EXPR, ...)`, parentheses, unary `-`, and binary operators from tightest to loosest: `* / %`, `+ -`, `< <= > >= == !=` (1 if true, else 0), `and`, `or`. All binary operators are left-associative. `/` truncates toward zero and `%` takes the sign of the left operand (`-7 / 2` is -3, `-7 % 2` is -1). `and`/`or` evaluate the right side only if needed and give 1 or 0. In `if`/`while`, any nonzero value is true. Arguments are evaluated left to right, and so are the two sides of a binary operator.

Runtime errors stop the program after printing one line `error line N: MESSAGE` (N is the line number of the statement being run, counting every input line from 1; for an error inside a function, the line inside that function). Messages: `division by zero` (also for `%`), `undefined variable NAME`, `undefined function NAME`, `NAME expects K arguments` (wrong number of arguments; K is the number of parameters).

Calls can nest at least 100000 deep. A program runs at most about 500000 statements.

Example input:
```
fn fact(n)
  if n < 2
    ret 1
  ret n * fact(n - 1)

fn say(x)
  print x
  ret x

let i = 0
while i < 3
  print fact(i * 10)
  let i = i + 1
print -7 / 2 + -7 % 2 * 10
print 0 and say(5)
print 2 or say(6)
print say(7) == 7
let z = 1 / (i - 3)
print 99
```
Example output:
```
1
3628800
2432902008176640000
-13
0
1
7
1
error line 18: division by zero
```
