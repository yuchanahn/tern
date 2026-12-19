# k03-justify

Read all of standard input; write to standard output.

Input: the first line is the width W (2 ≤ W ≤ 80). The rest is text: paragraphs are separated by one or more lines that are empty or contain only spaces. Words are maximal runs of non-space characters (only spaces and newlines separate words; all characters are printable ASCII).

Build lines greedily for each paragraph, in order:
- A word fits on the current line if the line is empty and the word has at most W characters, or if `len(line) + 1 + len(word) ≤ W`.
- If the word fits, add it (with one space if the line is not empty). If it does not fit and the line is not empty, finish the line and try the word again on a new line.
- If the line is empty and the word is longer than W, put its first W-1 characters followed by `-` on a line of its own, and continue with the rest of the word as a new word.

Justify every finished line except the last line of a paragraph: if it has two or more words, add spaces between words so that the line is exactly W characters long, giving the gaps as equal a share as possible and the extra spaces to the leftmost gaps. A line with one word, and the last line of a paragraph, are printed as they are (words separated by one space, no trailing spaces).

Output the lines of each paragraph; print one empty line between paragraphs (none before the first or after the last). If there are no words, print nothing.

Example input:
```
12
The quick brown fox jumps over
the   lazy dog.


Supercalifragilistic is long; a b
```
Example output:
```
The    quick
brown    fox
jumps   over
the     lazy
dog.

Supercalifr-
agilistic is
long; a b
```
