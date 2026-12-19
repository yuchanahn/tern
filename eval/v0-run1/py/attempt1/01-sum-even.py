import sys

data = sys.stdin.read().split()
n = int(data[0])
vals = map(int, data[1:n + 1])
print(sum(v for v in vals if v % 2 == 0))
