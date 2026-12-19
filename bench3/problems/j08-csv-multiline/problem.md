# j08-csv-multiline

Read all of standard input; write to standard output.

Input: CSV text. Records end at a newline (LF) outside quotes; fields are separated by `,`. A field may be quoted with `"`: inside quotes, `,` and newlines are part of the field and `""` stands for one `"`. A quote can only start a quoted part; characters after a closing quote up to the next `,` or newline are added to the same field. A line that is completely empty (outside quotes) is not a record. The input may or may not end with a newline. Quotes are always closed.

Output: the number of records, then one line per record with its fields joined by ` | `, where in each field `\` is written as `\\` and a newline as `\n` (backslash, letter n).

Example input:
```
a,"b,""c"""
"two
lines",

,x
```
Example output:
```
3
a | b,"c"
two\nlines | 
 | x
```
