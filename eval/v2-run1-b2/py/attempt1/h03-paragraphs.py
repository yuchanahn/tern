import sys

text = sys.stdin.read()
paras = []
cur = None
for ln in text.split("\n"):
    if ln.strip(" \t") == "":
        cur = None
        continue
    if cur is None:
        cur = [0, 0]
        paras.append(cur)
    cur[0] += 1
    cur[1] += len(ln.split())
out = [str(len(paras))] + [f"{l} {w}" for l, w in paras]
print("\n".join(out))
