import sys
from collections import defaultdict

d = sys.stdin.read().split()
n = int(d[0])
groups = defaultdict(list)
for w in d[1:n + 1]:
    groups[''.join(sorted(w))].append(w)
gs = [sorted(v) for v in groups.values()]
gs.sort(key=lambda v: (-len(v), v[0]))
if gs:
    print('\n'.join(' '.join(v) for v in gs))
