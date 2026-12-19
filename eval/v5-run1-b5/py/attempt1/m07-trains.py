import sys

INF = float('inf')


def to_min(s):
    h, m = s.split(':')
    return int(h) * 60 + int(m)


def show(t):
    return '%02d:%02d' % (t // 60, t % 60)


def main():
    trips = []
    transfer = {}
    queries = []
    for line in sys.stdin.read().split('\n'):
        parts = line.split()
        if not parts:
            continue
        if parts[0] == 'trip':
            stops = []
            for p in parts[2:]:
                st, _, hm = p.partition('@')
                stops.append((st, to_min(hm)))
            trips.append(stops)
        elif parts[0] == 'transfer':
            transfer[parts[1]] = int(parts[2])
        elif parts[0] == 'query':
            queries.append((parts[1], parts[2], to_min(parts[3])))

    trips_at = {}
    for ti, stops in enumerate(trips):
        for st, _ in stops:
            trips_at.setdefault(st, []).append(ti)

    out = []
    for a, b, t0 in queries:
        if a == b:
            out.append('%s 0' % show(t0))
            continue
        # RAPTOR-style rounds: round k = earliest arrival with at most k trains
        arrival = {a: t0}
        ready = {a: t0}
        marked = {a}
        best = None
        best_k = 0
        k = 0
        while marked:
            k += 1
            todo = set()
            for st in marked:
                todo.update(trips_at.get(st, ()))
            improved = {}
            for ti in todo:
                boarded = False
                for st, t in trips[ti]:
                    if boarded:
                        if t < arrival.get(st, INF) and t < improved.get(st, INF):
                            improved[st] = t
                    elif ready.get(st, INF) <= t:
                        boarded = True
            marked = set()
            for st, t in improved.items():
                arrival[st] = t
                ready[st] = t + transfer.get(st, 0)
                marked.add(st)
            if b in improved:
                best = improved[b]
                best_k = k
        out.append('impossible' if best is None else '%s %d' % (show(best), best_k))
    sys.stdout.write(''.join(s + '\n' for s in out))


main()
