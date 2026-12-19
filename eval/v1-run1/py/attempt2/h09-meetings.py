import sys

d = sys.stdin.buffer.read().split()
n = int(d[0])
ms = sorted((int(d[2 * i + 2]), int(d[2 * i + 1])) for i in range(n))  # (end, start)
cnt = 0
cur = None
for e, s in ms:
    if cur is None or s >= cur:
        cnt += 1
        cur = e
print(cnt)
