import sys
from itertools import groupby

s = sys.stdin.read().strip()
print("".join(f"{c}{len(list(g))}" for c, g in groupby(s)))
