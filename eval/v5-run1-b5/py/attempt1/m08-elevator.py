import sys


def main():
    data = sys.stdin.read().split('\n')
    F, CAP = map(int, data[0].split())
    reqs = []
    for line in data[1:]:
        p = line.split()
        if len(p) < 4:
            continue
        reqs.append((int(p[0]), int(p[1]), int(p[2]), p[3]))
    n = len(reqs)

    # Fenwick tree over floors 1..F counting calls (waiting people + rider destinations)
    tree = [0] * (F + 1)

    def add(i, v):
        while i <= F:
            tree[i] += v
            i += i & -i

    def prefix(i):
        s = 0
        while i > 0:
            s += tree[i]
            i -= i & -i
        return s

    cnt = [0] * (F + 2)
    total = [0]

    def change(fl, v):
        cnt[fl] += v
        total[0] += v
        add(fl, v)

    waiting = [[] for _ in range(F + 2)]   # (name, to, dir)
    dest = [[] for _ in range(F + 2)]      # riders by destination, boarding order
    riders = [0]
    out = []
    state = {'f': 1, 'last': 0, 'delivered': 0}

    def stop_check(t, d):
        f = state['f']
        acted = False
        if dest[f]:
            for name in dest[f]:
                out.append('%d out %s %d' % (t, name, f))
                change(f, -1)
            state['delivered'] += len(dest[f])
            riders[0] -= len(dest[f])
            dest[f] = []
            acted = True
            state['last'] = t
        if waiting[f]:
            keep = []
            for person in waiting[f]:
                name, to, pd = person
                if pd == d and riders[0] < CAP:
                    out.append('%d in %s %d' % (t, name, f))
                    riders[0] += 1
                    dest[to].append(name)
                    change(f, -1)
                    change(to, 1)
                    acted = True
                    state['last'] = t
                else:
                    keep.append(person)
            waiting[f] = keep
        return acted

    t = 0
    d = 0
    i = 0
    while state['delivered'] < n:
        while i < n and reqs[i][0] == t:
            _, fr, to, name = reqs[i]
            waiting[fr].append((name, to, 1 if to > fr else -1))
            change(fr, 1)
            i += 1
        f = state['f']
        if d == 0:
            if waiting[f]:
                d = waiting[f][0][2]
            elif total[0] > 0:
                for dist in range(1, F + 1):
                    if f + dist <= F and cnt[f + dist] > 0:
                        d = 1
                        break
                    if f - dist >= 1 and cnt[f - dist] > 0:
                        d = -1
                        break
            else:
                t = reqs[i][0]
                continue
        if stop_check(t, d):
            t += 1
            continue
        above = total[0] - prefix(f) > 0
        below = prefix(f - 1) > 0
        if d == 1:
            if above:
                state['f'] = f + 1
            elif below:
                d = -1
                if not stop_check(t, d):
                    state['f'] = f - 1
            else:
                d = 0
        else:
            if below:
                state['f'] = f - 1
            elif above:
                d = 1
                if not stop_check(t, d):
                    state['f'] = f + 1
            else:
                d = 0
        t += 1

    out.append('done %d' % state['last'])
    sys.stdout.write('\n'.join(out) + '\n')


main()
