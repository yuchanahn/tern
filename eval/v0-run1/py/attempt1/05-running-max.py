import sys
from itertools import accumulate

data = list(map(int, sys.stdin.read().split()))
n = data[0]
vals = data[1:n + 1]
print(" ".join(map(str, accumulate(vals, max))))
