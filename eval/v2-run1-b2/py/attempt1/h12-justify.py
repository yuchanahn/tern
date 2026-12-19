import sys

data = sys.stdin.read()
first, _, rest = data.partition("\n")
W = int(first.strip())
words = rest.split()

lines = []
cur = []
length = 0
for w in words:
    if cur and length + 1 + len(w) > W:
        lines.append(cur)
        cur = [w]
        length = len(w)
    else:
        length = len(w) if not cur else length + 1 + len(w)
        cur.append(w)
if cur:
    lines.append(cur)

out = []
for i, ws in enumerate(lines):
    if i == len(lines) - 1 or len(ws) == 1:
        t = " ".join(ws).ljust(W)
    else:
        spaces = W - sum(len(x) for x in ws)
        gaps = len(ws) - 1
        base, extra = divmod(spaces, gaps)
        t = ws[0]
        for j in range(1, len(ws)):
            t += " " * (base + (1 if j - 1 < extra else 0)) + ws[j]
    out.append(f"|{t}|")
if out:
    print("\n".join(out))
