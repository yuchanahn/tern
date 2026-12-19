# h12-justify

Read all of standard input; write to standard output.

Input: first line the width W; the rest of the input is text whose words are separated by whitespace (every word is at most W characters; there may be no words).
Greedily pack as many words as fit on each line (words separated by at least one space). Every line except the last is fully justified: extra spaces are distributed between words as evenly as possible, with the leftmost gaps getting one more space when they don't divide evenly. A line that holds a single word, and the last line, are left-justified: words separated by single spaces, padded with spaces on the right to width W.
Output: each line wrapped as `|line|` (so trailing spaces are visible). No output if there are no words.
