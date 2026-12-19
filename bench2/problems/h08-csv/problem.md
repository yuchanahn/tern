# h08-csv

Read all of standard input; write to standard output.

Input: lines of CSV, one record per line (the input ends with a newline; every line, including an empty line, is a record).
Fields are separated by commas. A field that starts with a double quote is quoted: it runs to the matching closing quote, may contain commas, and "" inside it stands for one ". The closing quote is followed by a comma or the end of the line. Any other field is unquoted and taken literally up to the next comma (spaces are kept). An empty line is one empty field; a trailing comma adds a final empty field.
Output: per record, `n [f]` where n is the number of fields and f is the longest field's value after unquoting (the first one if several share the maximum length).
