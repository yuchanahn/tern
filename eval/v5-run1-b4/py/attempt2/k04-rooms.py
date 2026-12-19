import sys
import heapq


def to_min(s):
    h, m = s.split(':')
    return int(h) * 60 + int(m)


def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    ids = []
    meetings = []
    for i in range(n):
        ident, s, e = data[1 + 3 * i], data[2 + 3 * i], data[3 + 3 * i]
        st, en = to_min(s), to_min(e)
        ids.append(ident)
        meetings.append((st, -(en - st), i, en))
    meetings.sort()
    busy = []   # (end, room)
    free = []   # room numbers
    rooms = 0
    assigned = [0] * n
    for st, _, i, en in meetings:
        while busy and busy[0][0] <= st:
            _, r = heapq.heappop(busy)
            heapq.heappush(free, r)
        if free:
            r = heapq.heappop(free)
        else:
            rooms += 1
            r = rooms
        assigned[i] = r
        heapq.heappush(busy, (en, r))
    out = ['%s %d' % (ids[i], assigned[i]) for i in range(n)]
    out.append('rooms %d' % rooms)
    sys.stdout.write('\n'.join(out) + '\n')


main()
