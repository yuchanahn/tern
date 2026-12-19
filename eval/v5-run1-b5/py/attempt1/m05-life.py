import sys


def main():
    data = sys.stdin.read().split('\n')
    R, C, T = map(int, data[0].split())
    mask = (1 << C) - 1
    rows = []
    for r in range(R):
        line = data[1 + r]
        v = 0
        for j in range(C):
            if j < len(line) and line[j] == '#':
                v |= 1 << j
        rows.append(v)

    def rot_left(x):
        return ((x << 1) | (x >> (C - 1))) & mask

    def rot_right(x):
        return ((x >> 1) | ((x & 1) << (C - 1))) & mask

    counts = []
    for step in range(1, T + 1):
        lefts = [rot_left(x) for x in rows]
        rights = [rot_right(x) for x in rows]
        new = []
        for r in range(R):
            up = (r - 1) % R
            dn = (r + 1) % R
            # bit-sliced counter s3 s2 s1 s0 of the 8 neighbours
            s0 = s1 = s2 = s3 = 0
            for b in (lefts[r], rights[r], rows[up], lefts[up], rights[up],
                      rows[dn], lefts[dn], rights[dn]):
                c0 = s0 & b
                s0 ^= b
                c1 = s1 & c0
                s1 ^= c0
                c2 = s2 & c1
                s2 ^= c1
                s3 |= c2
            ns0 = ~s0 & mask
            ns2 = ~s2 & mask
            ns3 = ~s3 & mask
            two = ns3 & ns2 & s1 & ns0
            three = ns3 & ns2 & s1 & s0
            six = ns3 & s2 & s1 & ns0
            cur = rows[r]
            new.append(((cur & (two | three)) | (~cur & mask & (three | six))) & mask)
        rows = new
        if step % 50 == 0:
            counts.append(sum(bin(x).count('1') for x in rows))

    out = [' '.join(map(str, counts))]
    for x in rows:
        out.append(''.join('#' if (x >> j) & 1 else '.' for j in range(C)))
    sys.stdout.write('\n'.join(out) + '\n')


main()
