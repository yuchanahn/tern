# h07-dates

Read all of standard input; write to standard output.

Input: Q, then Q lines `d1 d2`, dates as YYYY-MM-DD (years 0001-9999) in the proleptic Gregorian calendar (leap year: divisible by 4, except centuries not divisible by 400).
Output: Q lines `D W`: D is the number of days from d1 to d2 (negative if d2 is earlier), W is the weekday of d2 as Mon, Tue, Wed, Thu, Fri, Sat or Sun. (1970-01-01 was a Thursday.)
