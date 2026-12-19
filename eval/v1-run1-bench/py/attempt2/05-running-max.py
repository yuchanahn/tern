import sys
from itertools import accumulate

d = sys.stdin.buffer.read().split()
n = int(d[0])
a = map(int, d[1:n + 1])
print(' '.join(map(str, accumulate(a, max))))
