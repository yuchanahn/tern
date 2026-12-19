# h14-roman

Read all of standard input; write to standard output.

Input: Q, then Q lines, each one token.
- A token of only digits is a decimal number (leading zeros allowed). Print its Roman numeral if it is in 1..3999, else INVALID.
- Any other token is a candidate Roman numeral (uppercase I V X L C D M). Print its value if it is exactly the standard (canonical) Roman form of some number in 1..3999 — the form your conversion above would produce, e.g. IV, XLIX, MCMXCIV — else INVALID (e.g. IIII, VX, IC, IL, MMMM, VV are INVALID).
