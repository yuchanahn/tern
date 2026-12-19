import sys
import heapq
from collections import OrderedDict


def main():
    lines = sys.stdin.read().split('\n')
    cap = int(lines[0])
    cache = OrderedDict()   # key -> (value, expiry or 0)
    expiries = []           # (expiry, key)
    out = []
    for line in lines[1:]:
        parts = line.split()
        if not parts:
            continue
        t = int(parts[0])
        while expiries and expiries[0][0] <= t:
            exp, key = heapq.heappop(expiries)
            entry = cache.get(key)
            if entry is not None and entry[1] == exp:
                del cache[key]
        cmd = parts[1]
        if cmd == 'set':
            key, value, ttl = parts[2], parts[3], int(parts[4])
            exp = t + ttl if ttl > 0 else 0
            if key in cache:
                cache.move_to_end(key)
            elif len(cache) >= cap:
                old, _ = cache.popitem(last=False)
                out.append('evicted ' + old)
            cache[key] = (value, exp)
            if exp:
                heapq.heappush(expiries, (exp, key))
        elif cmd == 'get':
            key = parts[2]
            if key in cache:
                cache.move_to_end(key)
                out.append(cache[key][0])
            else:
                out.append('miss')
        elif cmd == 'del':
            key = parts[2]
            if key in cache:
                del cache[key]
                out.append('ok')
            else:
                out.append('miss')
        elif cmd == 'count':
            out.append(str(len(cache)))
    sys.stdout.write(''.join(s + '\n' for s in out))


main()
