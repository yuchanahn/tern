# j01-json-pretty

Read all of standard input; write to standard output.

Input: one JSON value (RFC 8259), possibly spread over several lines and surrounded by whitespace. It contains objects, arrays, strings, integers (any size, possibly negative, no fractions or exponents), `true`, `false` and `null`. Strings may use the escapes `\" \\ \/ \b \f \n \r \t \uXXXX` (no surrogate pairs). Object keys are unique.

Output: the same value pretty-printed:
- An empty object is `{}` and an empty array is `[]`.
- Otherwise each member or item goes on its own line, indented by 2 spaces per nesting level, items separated by `,` at the end of the line, closing bracket on its own line at the parent's indentation.
- Object members are written `"key": value` and sorted by key (by Unicode code point).
- Integers are written in plain decimal (`-0` becomes `0`).
- Strings are written in double quotes with `"` as `\"`, `\` as `\\`, and characters below U+0020 as `\b \f \n \r \t` where those exist, otherwise as `\u00xx` with lowercase hex. Every other character (including `/` and non-ASCII) is written as itself, UTF-8 encoded.

Example input:
```
{"b": [1, {}], "a": "x/\u00e9"}
```
Example output:
```
{
  "a": "x/é",
  "b": [
    1,
    {}
  ]
}
```
