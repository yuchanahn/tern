import sys

text = sys.stdin.read()
lines = text.split('\n')
if lines and lines[-1] == '':
    lines.pop()
paras = []
cur = None
for ln in lines:
    if ln.strip() == '':
        cur = None
    else:
        if cur is None:
            cur = [0, 0]
            paras.append(cur)
        cur[0] += 1
        cur[1] += len(ln.split())
out = [str(len(paras))]
for l, w in paras:
    out.append(f"{l} {w}")
print('\n'.join(out))
