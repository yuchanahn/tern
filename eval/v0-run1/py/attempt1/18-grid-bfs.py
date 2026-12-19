import sys
from collections import deque

lines = sys.stdin.read().split("\n")
r, c = map(int, lines[0].split())
g = lines[1:1 + r]
start = goal = -1
for i in range(r):
    for j in range(c):
        if g[i][j] == "S":
            start = i * c + j
        elif g[i][j] == "E":
            goal = i * c + j
dist = [-1] * (r * c)
dist[start] = 0
q = deque([start])
while q:
    p = q.popleft()
    if p == goal:
        break
    i, j = divmod(p, c)
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ni, nj = i + di, j + dj
        if 0 <= ni < r and 0 <= nj < c and g[ni][nj] != "#":
            np_ = ni * c + nj
            if dist[np_] == -1:
                dist[np_] = dist[p] + 1
                q.append(np_)
print(dist[goal])
