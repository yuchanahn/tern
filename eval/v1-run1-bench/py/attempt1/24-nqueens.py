import sys

n = int(sys.stdin.read().split()[0])
full = (1 << n) - 1


def go(cols, d1, d2):
    if cols == full:
        return 1
    total = 0
    avail = full & ~(cols | d1 | d2)
    while avail:
        b = avail & -avail
        avail -= b
        total += go(cols | b, ((d1 | b) << 1) & full, (d2 | b) >> 1)
    return total


print(go(0, 0, 0))
