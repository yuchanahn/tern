import sys
from bisect import bisect_left

data = list(map(int, sys.stdin.read().split()))
n = data[0]
tails = []  # tails[k] = smallest tail of an increasing subsequence of length k+1
for v in data[1:n + 1]:
    i = bisect_left(tails, v)
    if i == len(tails):
        tails.append(v)
    else:
        tails[i] = v
print(len(tails))
