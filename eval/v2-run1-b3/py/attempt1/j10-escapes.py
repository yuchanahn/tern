import sys

HEX = set("0123456789abcdefABCDEF")
ESC = {"n": "\n", "t": "\t", "\\": "\\", '"': '"'}


def dec(s):
    if len(s) < 2 or s[0] != '"' or s[-1] != '"':
        return None
    b = s[1:-1]
    out = []
    i = 0
    n = len(b)
    while i < n:
        c = b[i]
        if c == '"':
            return None
        if c != "\\":
            out.append(c)
            i += 1
            continue
        if i + 1 >= n:
            return None
        e = b[i + 1]
        if e in ESC:
            out.append(ESC[e])
            i += 2
        elif e == "x":
            h = b[i + 2 : i + 4]
            if len(h) != 2 or not all(ch in HEX for ch in h):
                return None
            out.append(chr(int(h, 16)))
            i += 4
        elif e == "u":
            if b[i + 2 : i + 3] != "{":
                return None
            j = b.find("}", i + 3)
            if j < 0:
                return None
            h = b[i + 3 : j]
            if not (1 <= len(h) <= 6) or not all(ch in HEX for ch in h):
                return None
            v = int(h, 16)
            if v > 0x10FFFF or 0xD800 <= v <= 0xDFFF:
                return None
            out.append(chr(v))
            i = j + 1
        else:
            return None
    return out


def enc(cs):
    r = ['"']
    for c in cs:
        o = ord(c)
        if c == '"':
            r.append('\\"')
        elif c == "\\":
            r.append("\\\\")
        elif c == "\n":
            r.append("\\n")
        elif c == "\t":
            r.append("\\t")
        elif 32 <= o <= 126:
            r.append(c)
        elif o < 128:
            r.append("\\x%02X" % o)
        else:
            r.append("\\u{%x}" % o)
    r.append('"')
    return "".join(r)


out = []
for ln in sys.stdin.buffer.read().decode("utf-8", "surrogatepass").split("\n"):
    if ln == "":
        continue
    d = dec(ln)
    out.append("invalid" if d is None else f"{len(d)} {enc(d)}")
print("\n".join(out))
