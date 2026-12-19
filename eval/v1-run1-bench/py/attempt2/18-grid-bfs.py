import sys
from collections import deque


def main():
    lines = sys.stdin.read().split('\n')
    R, C = map(int, lines[0].split())
    g = [lines[1 + i] for i in range(R)]
    start = end = None
    for i in range(R):
        for j in range(C):
            if g[i][j] == 'S':
                start = (i, j)
            elif g[i][j] == 'E':
                end = (i, j)
    dist = [[-1] * C for _ in range(R)]
    dist[start[0]][start[1]] = 0
    q = deque([start])
    while q:
        i, j = q.popleft()
        if (i, j) == end:
            break
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a, b = i + di, j + dj
            if 0 <= a < R and 0 <= b < C and g[a][b] != '#' and dist[a][b] < 0:
                dist[a][b] = dist[i][j] + 1
                q.append((a, b))
    print(dist[end[0]][end[1]])


main()
