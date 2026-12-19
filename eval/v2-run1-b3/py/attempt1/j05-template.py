import sys, re

data = sys.stdin.buffer.read().decode("utf-8")
lines = data.split("\n")
n = int(lines[0].strip())
V = {}
for ln in lines[1 : n + 1]:
    k, _, v = ln.partition("=")
    V[k] = v
T = "\n".join(lines[n + 1 :])

PH = re.compile(r"\{([a-z_][a-z0-9_]*)(?:\|(upper|lower|len|trim))?\}")
out = []
i = 0
L = len(T)
while i < L:
    c = T[i]
    if c == "{" and T.startswith("{{", i):
        out.append("{")
        i += 2
        continue
    if c == "}" and T.startswith("}}", i):
        out.append("}")
        i += 2
        continue
    if c == "{":
        m = PH.match(T, i)
        if m:
            name, f = m.group(1), m.group(2)
            if name in V:
                v = V[name]
                if f == "upper":
                    v = v.upper()
                elif f == "lower":
                    v = v.lower()
                elif f == "len":
                    v = str(len(v))
                elif f == "trim":
                    v = v.strip(" ")
                out.append(v)
            else:
                out.append(f"<?{name}>")
            i = m.end()
            continue
    out.append(c)
    i += 1
sys.stdout.buffer.write(("".join(out) + "\n").encode("utf-8"))
