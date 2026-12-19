import sys

d = sys.stdin.read().split()
n = int(d[0])
print(sum(x for x in map(int, d[1:n + 1]) if x % 2 == 0))
