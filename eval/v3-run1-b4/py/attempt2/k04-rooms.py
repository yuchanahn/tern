import sys
import heapq


def minutes(t):
    h, m = t.split(":")
    return int(h) * 60 + int(m)


def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    ids = []
    start = []
    end = []
    p = 1
    for _ in range(n):
        ids.append(data[p])
        start.append(minutes(data[p + 1]))
        end.append(minutes(data[p + 2]))
        p += 3
    order = sorted(range(n), key=lambda i: (start[i], start[i] - end[i], i))
    busy = []  # (end, room)
    free = []  # room numbers
    rooms = 0
    room_of = [0] * n
    for i in order:
        s = start[i]
        while busy and busy[0][0] <= s:
            _, r = heapq.heappop(busy)
            heapq.heappush(free, r)
        if free:
            r = heapq.heappop(free)
        else:
            rooms += 1
            r = rooms
        room_of[i] = r
        heapq.heappush(busy, (end[i], r))
    out = ["%s %d" % (ids[i], room_of[i]) for i in range(n)]
    out.append("rooms %d" % rooms)
    sys.stdout.write("\n".join(out) + "\n")


main()
