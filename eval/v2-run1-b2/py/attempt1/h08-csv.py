import sys

data = sys.stdin.read()
lines = data.split("\n")
if lines and lines[-1] == "":
    lines.pop()


def parse(s):
    fs = []
    i = 0
    n = len(s)
    while True:
        if i < n and s[i] == '"':
            i += 1
            cur = []
            while i < n:
                if s[i] == '"':
                    if i + 1 < n and s[i + 1] == '"':
                        cur.append('"')
                        i += 2
                        continue
                    i += 1
                    break
                cur.append(s[i])
                i += 1
            fs.append("".join(cur))
            if i < n and s[i] == ",":
                i += 1
                continue
            return fs
        j = s.find(",", i)
        if j < 0:
            fs.append(s[i:])
            return fs
        fs.append(s[i:j])
        i = j + 1


out = []
for ln in lines:
    fs = parse(ln)
    best = max(fs, key=len)
    out.append(f"{len(fs)} [{best}]")
if out:
    print("\n".join(out))
