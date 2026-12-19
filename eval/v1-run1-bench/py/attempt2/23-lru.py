import sys
from collections import OrderedDict

lines = sys.stdin.read().split('\n')
cap, q = map(int, lines[0].split())
cache = OrderedDict()
out = []
for ln in lines[1:q + 1]:
    p = ln.split()
    if p[0] == 'get':
        k = p[1]
        if k in cache:
            cache.move_to_end(k)
            out.append(cache[k])
        else:
            out.append('-1')
    else:
        k, v = p[1], p[2]
        cache[k] = v
        cache.move_to_end(k)
        if len(cache) > cap:
            cache.popitem(last=False)
if out:
    print('\n'.join(out))
