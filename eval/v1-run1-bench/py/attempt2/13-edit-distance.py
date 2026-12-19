import sys

lines = sys.stdin.read().split('\n')
a = lines[0] if len(lines) > 0 else ''
b = lines[1] if len(lines) > 1 else ''
m = len(b)
prev = list(range(m + 1))
for i in range(1, len(a) + 1):
    cur = [i] + [0] * m
    ca = a[i - 1]
    for j in range(1, m + 1):
        cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != b[j - 1]))
    prev = cur
print(prev[m])
