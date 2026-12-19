# 22-expr-eval

Read all of standard input; write to standard output.

Input: first line N; then N lines, each an arithmetic expression over non-negative integer literals with + - * / and parentheses, and unary minus (e.g. `-(3 - 10) * 2`, `--5`, `-2*-3`). Spaces may appear anywhere between tokens.
Usual precedence: unary minus binds tightest, then * and /, then + and -; binary operators are left-associative.
Division is integer division truncating toward zero (as in C): 7 / 2 = 3, -7 / 2 = -3, 7 / -2 = -3. No division by zero occurs.
Output: the value of each expression, one per line. Evaluate the expression yourself (do not call a host-language eval).
