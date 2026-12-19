import sys

data = sys.stdin.buffer.read().split()
n = int(data[0])
ms = sorted((int(data[2 + 2 * i]), int(data[1 + 2 * i])) for i in range(n))
cnt = 0
last = None
for e, s in ms:
    if last is None or s >= last:
        cnt += 1
        last = e
print(cnt)
