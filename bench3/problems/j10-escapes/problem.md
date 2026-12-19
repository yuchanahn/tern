# j10-escapes

Read all of standard input; write to standard output.

Input: one string literal per line (empty lines are ignored). A literal is valid when it starts and ends with `"` and between them has no unescaped `"`, and every backslash starts one of these escapes: `\n` (newline), `\t` (tab), `\\`, `\"`, `\xHH` (exactly two hex digits, any case), `\u{H...}` (1 to 6 hex digits, any case, a code point at most 10FFFF and not in D800-DFFF). Other characters stand for themselves.

Output: for each line, `invalid` if the literal is not valid; otherwise the number of characters (code points) of the decoded string, a space, and the string encoded again in a canonical way, in double quotes:
- `"` as `\"`, `\` as `\\`, newline as `\n`, tab as `\t`;
- other characters from U+0020 to U+007E as themselves;
- other characters below U+0080 as `\xHH` with two uppercase hex digits;
- characters from U+0080 up as `\u{h}` with lowercase hex digits and no leading zeros.

Example input:
```
"a{b}\x41\u{00E9}"
"\q"
```
Example output:
```
6 "a{b}A\u{e9}"
invalid
```
