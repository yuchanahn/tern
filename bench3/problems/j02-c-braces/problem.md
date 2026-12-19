# j02-c-braces

Read all of standard input; write to standard output.

Input: C-like source text (possibly empty). Count the curly braces `{` and `}` that are code, ignoring those inside:
- string literals `"..."` and character literals `'...'`: they start at a quote, a backslash escapes the next character (so `\"` and `\\` do not end anything), and they end at the next unescaped matching quote or, if none comes first, at the end of the line;
- line comments from `//` to the end of the line;
- block comments from `/*` to the next `*/` (possibly many lines later; an unclosed one runs to the end of input). Comments do not start inside literals, and quotes do not start literals inside comments.

Output: if every `}` closes an earlier unclosed `{` and none stays open, print two lines: the number of brace pairs, then the maximum nesting depth (0 if there are no braces). Otherwise print `unbalanced at line L`, where L is the line of the first `}` that has nothing to close, or, if there is no such `}`, the line of the earliest `{` that is never closed. Lines are numbered from 1.

Example input:
```
s = "}"; if (x) { /* { */ f('{'); }
```
Example output:
```
1
1
```
