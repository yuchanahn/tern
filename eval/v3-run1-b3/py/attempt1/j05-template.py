import sys
import re

PLACEHOLDER = re.compile(r'\{([a-z_][a-z0-9_]*)(?:\|(upper|lower|len|trim))?\}')


def apply_filter(v, f):
    if f == "upper":
        return v.upper()
    if f == "lower":
        return v.lower()
    if f == "len":
        return str(len(v))
    if f == "trim":
        return v.strip(" ")
    return v


def main():
    lines = sys.stdin.buffer.read().decode("utf-8").split("\n")
    n = int(lines[0].strip())
    variables = {}
    for line in lines[1:n + 1]:
        name, _, value = line.partition("=")
        variables[name] = value
    t = "\n".join(lines[n + 1:])
    out = []
    i = 0
    while i < len(t):
        if t.startswith("{{", i):
            out.append("{")
            i += 2
        elif t.startswith("}}", i):
            out.append("}")
            i += 2
        elif t[i] == "{":
            m = PLACEHOLDER.match(t, i)
            if m:
                name, f = m.group(1), m.group(2)
                out.append(apply_filter(variables[name], f) if name in variables else "<?" + name + ">")
                i = m.end()
            else:
                out.append("{")
                i += 1
        else:
            out.append(t[i])
            i += 1
    sys.stdout.buffer.write("".join(out).encode("utf-8"))
    sys.stdout.buffer.write(b"\n")


main()
