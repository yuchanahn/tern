import sys
from collections import OrderedDict

lines = sys.stdin.read().split("\n")
cap, q = map(int, lines[0].split())
cache = OrderedDict()
out = []
for line in lines[1:1 + q]:
    parts = line.split()
    if not parts:
        continue
    if parts[0] == "get":
        k = parts[1]
        if k in cache:
            cache.move_to_end(k)
            out.append(cache[k])
        else:
            out.append("-1")
    else:
        k, v = parts[1], parts[2]
        cache[k] = v
        cache.move_to_end(k)
        if len(cache) > cap:
            cache.popitem(last=False)
if out:
    sys.stdout.write("\n".join(out) + "\n")
