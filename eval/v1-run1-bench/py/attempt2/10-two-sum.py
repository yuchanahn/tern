import sys

d = sys.stdin.buffer.read().split()
n, t = int(d[0]), int(d[1])
a = list(map(int, d[2:2 + n]))
first = {}  # value -> smallest index seen so far
ans = None
for j, x in enumerate(a):
    i = first.get(t - x)
    if i is not None:
        ans = (i + 1, j + 1)
        break
    if x not in first:
        first[x] = j
print(f"{ans[0]} {ans[1]}" if ans else -1)
