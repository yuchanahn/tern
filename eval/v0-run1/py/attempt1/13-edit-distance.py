import sys

lines = sys.stdin.read().split("\n")
a = lines[0] if len(lines) > 0 else ""
b = lines[1] if len(lines) > 1 else ""


def dist(a, b):
    m = len(b)
    prev = list(range(m + 1))
    for i, ca in enumerate(a, 1):
        cur = [i] + [0] * m
        for j in range(1, m + 1):
            cost = 0 if ca == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
        prev = cur
    return prev[m]


print(dist(a, b))
