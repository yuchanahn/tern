import sys
from collections import deque

M = 1000000007


def main():
    d = sys.stdin.buffer.read().split()
    n, m = int(d[0]), int(d[1])
    adj = [[] for _ in range(n + 1)]
    for i in range(m):
        u = int(d[2 + 2 * i])
        v = int(d[3 + 2 * i])
        if u != v:
            adj[u].append(v)
            adj[v].append(u)
    dist = [-1] * (n + 1)
    cnt = [0] * (n + 1)
    dist[1] = 0
    cnt[1] = 1
    q = deque([1])
    while q:
        u = q.popleft()
        du = dist[u] + 1
        for v in adj[u]:
            if dist[v] < 0:
                dist[v] = du
                cnt[v] = cnt[u]
                q.append(v)
            elif dist[v] == du:
                cnt[v] = (cnt[v] + cnt[u]) % M
    print(cnt[n] % M)


main()
