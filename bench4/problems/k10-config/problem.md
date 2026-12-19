# k10-config

Read all of standard input; write to standard output.

Input: a config file, then a line `%%`, then queries (one per line; ignore empty query lines).

Config lines, after removing leading and trailing spaces:
- empty, or starting with `;` or `#`: ignored;
- `[NAME]`: starts section NAME (spaces inside the brackets around NAME are removed; NAME is compared without regard to case and stored in lowercase). Keys before the first section belong to the section with the empty name;
- `KEY = VALUE`: KEY is the text before the first `=`, with spaces removed at both ends, compared without regard to case (stored lowercase); it must be non-empty. VALUE is the rest. A key defined twice in a section keeps the last value;
- anything else is ignored.

VALUE is read from left to right: spaces at the start are skipped. A part in double quotes is taken literally, except the escapes `\"` `\\` `\n` `\t` (any other backslash inside quotes is kept as it is). Outside quotes, a `;` or `#` that is at the start of VALUE or follows a space starts a comment that runs to the end of the line. Outside quotes, a `\` that is the last non-space character before the end of the line or the comment is removed together with the spaces before it, and joins the next input line: the next line, with spaces removed at both ends, is read as a continuation of VALUE, after one space (on the last line before `%%` the `\` is just dropped). Unquoted text has its trailing spaces removed before a comment or the end; spaces between parts are kept as written. An unclosed quote runs to the end of the line.

References: in unquoted text, `${KEY}` refers to KEY in the same section and `${SECTION.KEY}` to a key in another section (split at the last `.`). References are replaced when a query asks for a value, recursively. Text inside quotes is never scanned for references.

Each query is `SECTION.KEY` (split at the last `.`; `.KEY` or a query without `.` means the empty section; case and spaces around the two parts do not matter; the same holds inside `${...}`). Print the value with all references replaced, or `not found` if the key does not exist, or `error: missing S.K` naming the first reference (in reading order, depth first) whose key does not exist, or `error: cycle` if replacing references would need a value that is already being replaced. Missing and cycle errors are reported for the first one met, depth first.

Example input:
```
name = demo ; a comment
[ Paths ]
Root = /srv
logs = ${root}/logs   # also a comment
quoted = "${root}; not a comment"  tail
long = one \
   two \
three
[app]
title = "say \"hi\"" for ${.name}
loop = ${loop}
bad = ${paths.nope}
%%
paths.logs
PATHS.QUOTED
paths.long
app.title
app.loop
app.bad
app.none
.name
```
Example output:
```
/srv/logs
${root}; not a comment  tail
one two three
say "hi" for demo
error: cycle
error: missing paths.nope
not found
demo
```
