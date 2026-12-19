import sys

data = list(map(int, sys.stdin.read().split()))
n, t = data[0], data[1]
a = data[2:2 + n]
first = {}  # value -> first index where it appears
for j, v in enumerate(a):
    need = t - v
    if need in first:
        print(first[need] + 1, j + 1)
        break
    if v not in first:
        first[v] = j
else:
    print(-1)
