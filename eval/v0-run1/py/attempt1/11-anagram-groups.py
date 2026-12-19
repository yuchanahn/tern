import sys
from collections import defaultdict

data = sys.stdin.read().split()
n = int(data[0])
groups = defaultdict(list)
for w in data[1:n + 1]:
    groups["".join(sorted(w))].append(w)
gs = sorted((sorted(g) for g in groups.values()), key=lambda g: (-len(g), g[0]))
if gs:
    sys.stdout.write("\n".join(" ".join(g) for g in gs) + "\n")
