import sys

s = sys.stdin.buffer.read().decode("utf-8", "replace")
recs = []
fields = []
cur = []
started = False
inq = False
i = 0
n = len(s)
while i < n:
    c = s[i]
    if inq:
        if c == '"':
            if i + 1 < n and s[i + 1] == '"':
                cur.append('"')
                i += 2
                continue
            inq = False
        else:
            cur.append(c)
        i += 1
        continue
    if c == '"':
        inq = True
        started = True
    elif c == ",":
        fields.append("".join(cur))
        cur = []
        started = True
    elif c == "\n":
        if started:
            fields.append("".join(cur))
            recs.append(fields)
        fields = []
        cur = []
        started = False
    else:
        cur.append(c)
        started = True
    i += 1
if started:
    fields.append("".join(cur))
    recs.append(fields)


def esc(f):
    return f.replace("\\", "\\\\").replace("\n", "\\n")


out = [str(len(recs))]
for r in recs:
    out.append(" | ".join(esc(f) for f in r))
sys.stdout.buffer.write(("\n".join(out) + "\n").encode("utf-8"))
