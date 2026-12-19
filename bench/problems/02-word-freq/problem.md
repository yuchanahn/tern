# 02-word-freq

Read all of standard input; write to standard output.

Input: arbitrary text (may be empty, many lines).
Convert the whole text to lowercase. A word is a maximal run of ASCII letters a-z (so "it's" is the two words "it" and "s"; "x2" is "x").
Output: one line per distinct word: `word count`, sorted by count descending, ties by word ascending. Print nothing if there are no words.
