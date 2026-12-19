# h09-meetings

Read all of standard input; write to standard output.

Input: N, then N lines `s e` (s < e, integers): a meeting occupying the half-open time interval [s, e).
Two meetings conflict only if their intervals overlap with positive length (a meeting ending at 5 and one starting at 5 do not conflict).
Output: the maximum number of meetings that can be chosen with no two in conflict. N up to 200000.
