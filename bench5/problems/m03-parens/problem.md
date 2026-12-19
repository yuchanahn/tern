# m03-parens

Read all of standard input; write to standard output.

Each input line is an arithmetic expression. Rewrite it with as few parentheses as possible so that it still has exactly the same structure.

Tokens: non-negative integers (digits), names (one or more lowercase letters a–z), `+ - * / ^`, `(`, `)`. Spaces may appear anywhere between tokens. Grammar:
```
expr  := term (('+' | '-') term)*
term  := unary (('*' | '/') unary)*
unary := '-' unary | power
power := atom ('^' unary)?
atom  := NUMBER | NAME | '(' expr ')'
```
So `+ - * /` are left-associative, `^` binds tightest and is right-associative (`a^b^c` is `a^(b^c)`), `-a^b` is `-(a^b)`, and `a^-b` is `a^(-b)`.

For each line print the expression on its own line: same tree (do not use any algebra: `a+(b+c)` keeps its parentheses), no parentheses that could be dropped without changing the tree, one space on each side of binary `+ - * /`, no space around `^`, no space after a unary `-`, numbers without leading zeros (`007` is `7`). If the line does not match the grammar (including an empty line or any other character), print `error`. Every input line gives one output line; a newline at the very end of the input does not start another line.

Example input:
```
((a)) + (b * c)
(a + b) * (c - d) - (e - f)
-(x ^ 2) + (-x) ^ 2
2 ^ (3 ^ 2) - (2 ^ 3) ^ 2
a / (b * c) / (d / e)
a ^ (-b) * - (- c)
-(a * b) - (-a) * b
(007 + x0)
a + * b
```
Example output:
```
a + b * c
(a + b) * (c - d) - (e - f)
-x^2 + (-x)^2
2^3^2 - (2^3)^2
a / (b * c) / (d / e)
a^-b * --c
-(a * b) - -a * b
error
error
```
