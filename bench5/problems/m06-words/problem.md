# m06-words

Read all of standard input; write to standard output.

Convert between integers and English words. Each input line is one of:
- an integer: an optional `-` then one or more digits (leading zeros allowed), with absolute value below 10^18. Print its words.
- the words of an integer, written exactly as this program would print them. Print the integer in plain decimal (no leading zeros; `-` for negatives).
Anything else (including extra spaces, capitals, an integer too large, or words not in exactly the printed form) prints `invalid`.

How to write a number in words:
- 0 is `zero`. A negative number is `minus ` followed by the words of its absolute value (`-0` is `zero`).
- Split the number into groups of three digits from the right. The groups are named, from the right: (no name), `thousand`, `million`, `billion`, `trillion`, `quadrillion`. Write each non-zero group, largest first, as its words followed by a space and the group's name (if it has one); skip zero groups; separate everything by single spaces.
- A group 1–999: if it has hundreds, `H hundred` where H is `one`…`nine`, then, if the last two digits are not 00, a space and their words. 1–19: `one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen`. 20–99: `twenty thirty forty fifty sixty seventy eighty ninety`, followed by `-` and the units word if the units digit is not 0 (`forty-two`).
- There is no `and`: 101 is `one hundred one`, 1000001 is `one million one`.

Every input line gives one output line; a newline at the very end of the input does not start another line.

Example input:
```
42
-1000001
minus one hundred one
twelve thousand three hundred forty-five
one hundred and one
twenty one
007
1000000000000000000
nine hundred ninety-nine quadrillion
```
Example output:
```
forty-two
minus one million one
-101
12345
invalid
invalid
seven
invalid
999000000000000000
```
