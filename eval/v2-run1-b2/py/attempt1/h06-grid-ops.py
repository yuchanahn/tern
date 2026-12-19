import sys

data = sys.stdin.read().split()
R, C, Q = int(data[0]), int(data[1]), int(data[2])
# lazy: row permutation, per-physical-row offset, per-column offset, explicit sets remember offsets at set time
perm = list(range(R))
radd = [0] * R
cadd = [0] * C
cells = [dict() for _ in range(R)]
i = 3
for _ in range(Q):
    op = data[i]
    if op == "set":
        p = perm[int(data[i + 1]) - 1]
        c = int(data[i + 2]) - 1
        cells[p][c] = (int(data[i + 3]), radd[p], cadd[c])
        i += 4
    elif op == "addrow":
        radd[perm[int(data[i + 1]) - 1]] += int(data[i + 2])
        i += 3
    elif op == "addcol":
        cadd[int(data[i + 1]) - 1] += int(data[i + 2])
        i += 3
    else:
        a = int(data[i + 1]) - 1
        b = int(data[i + 2]) - 1
        perm[a], perm[b] = perm[b], perm[a]
        i += 3

out = []
for r in range(R):
    p = perm[r]
    ra = radd[p]
    cp = cells[p]
    row = []
    for c in range(C):
        if c in cp:
            v, r0, c0 = cp[c]
            row.append(v + ra - r0 + cadd[c] - c0)
        else:
            row.append(ra + cadd[c])
    out.append(" ".join(map(str, row)))
print("\n".join(out))
