# j05-template

Read all of standard input; write to standard output.

Input: the first line is N. The next N lines are variables `name=value`: the name is everything before the first `=`, the value everything after it (it may contain any characters, including `=`, braces and spaces). All remaining lines form the template.

Render the template by scanning it from left to right:
- `{{` produces `{` and `}}` produces `}`;
- otherwise, at a `{`, if the text from there matches `{NAME}` or `{NAME|FILTER}`, where NAME is `[a-z_][a-z0-9_]*` and FILTER is one of `upper lower len trim`, the whole placeholder is replaced: by the variable's value (filtered: upper case, lower case, its length in characters as a number, or without leading and trailing spaces), or by `<?NAME>` if there is no such variable. The inserted text is never scanned again;
- any other character, including a `{` or `}` that starts none of the above, is copied as it is.

Output: the rendered template. Trailing spaces on lines and trailing empty lines do not matter.

Example input:
```
2
who=W{x}
x=1
Hi {who}! {{x}} = {x|len} { x } {y}
```
Example output:
```
Hi W{x}! {x} = 1 { x } <?y>
```
