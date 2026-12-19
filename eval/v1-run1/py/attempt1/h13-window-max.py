import sys
from collections import deque


def main():
    d = sys.stdin.buffer.read().split()
    n, k = int(d[0]), int(d[1])
    a = list(map(int, d[2:n + 2]))
    dq = deque()  # indices with decreasing values
    res = []
    for i in range(n):
        x = a[i]
        while dq and a[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            res.append(a[dq[0]])
    print(' '.join(map(str, res)))


main()
