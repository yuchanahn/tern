import sys
import heapq
from collections import OrderedDict


def main():
    lines = sys.stdin.read().split("\n")
    cap = int(lines[0])
    cache = OrderedDict()  # key -> (value, expiry, set_id)
    expiries = []  # (expiry, set_id, key)
    set_id = 0
    out = []
    for line in lines[1:]:
        f = line.split()
        if not f:
            continue
        t = int(f[0])
        while expiries and expiries[0][0] <= t:
            exp, sid, key = heapq.heappop(expiries)
            entry = cache.get(key)
            if entry is not None and entry[2] == sid:
                del cache[key]
        cmd = f[1]
        if cmd == "set":
            key, value, ttl = f[2], f[3], int(f[4])
            set_id += 1
            exp = t + ttl if ttl > 0 else 0
            if key in cache:
                cache.move_to_end(key)
            elif len(cache) >= cap:
                old, _ = cache.popitem(last=False)
                out.append("evicted " + old)
            cache[key] = (value, exp, set_id)
            if exp:
                heapq.heappush(expiries, (exp, set_id, key))
        elif cmd == "get":
            entry = cache.get(f[2])
            if entry is None:
                out.append("miss")
            else:
                cache.move_to_end(f[2])
                out.append(entry[0])
        elif cmd == "del":
            if f[2] in cache:
                del cache[f[2]]
                out.append("ok")
            else:
                out.append("miss")
        elif cmd == "count":
            out.append(str(len(cache)))
    sys.stdout.write("".join(x + "\n" for x in out))


main()
