import sys

HEX = set("0123456789abcdefABCDEF")


def decode(lit):
    if len(lit) < 2 or lit[0] != '"' or lit[-1] != '"':
        return None
    body = lit[1:-1]
    out = []
    i = 0
    n = len(body)
    while i < n:
        c = body[i]
        if c == '"':
            return None
        if c != "\\":
            out.append(c)
            i += 1
            continue
        if i + 1 >= n:
            return None
        e = body[i + 1]
        if e == "n":
            out.append("\n")
            i += 2
        elif e == "t":
            out.append("\t")
            i += 2
        elif e == "\\" or e == '"':
            out.append(e)
            i += 2
        elif e == "x":
            h = body[i + 2:i + 4]
            if len(h) != 2 or not all(ch in HEX for ch in h):
                return None
            out.append(chr(int(h, 16)))
            i += 4
        elif e == "u":
            if i + 2 >= n or body[i + 2] != "{":
                return None
            close = body.find("}", i + 3)
            if close < 0:
                return None
            h = body[i + 3:close]
            if not (1 <= len(h) <= 6) or not all(ch in HEX for ch in h):
                return None
            cp = int(h, 16)
            if cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
                return None
            out.append(chr(cp))
            i = close + 1
        else:
            return None
    return "".join(out)


def encode(s):
    out = ['"']
    for c in s:
        o = ord(c)
        if c == '"':
            out.append('\\"')
        elif c == "\\":
            out.append("\\\\")
        elif c == "\n":
            out.append("\\n")
        elif c == "\t":
            out.append("\\t")
        elif 0x20 <= o <= 0x7E:
            out.append(c)
        elif o < 0x80:
            out.append("\\x%02X" % o)
        else:
            out.append("\\u{%x}" % o)
    out.append('"')
    return "".join(out)


def main():
    data = sys.stdin.buffer.read().decode("utf-8", "surrogatepass")
    out = []
    for line in data.split("\n"):
        if line == "":
            continue
        s = decode(line)
        if s is None:
            out.append("invalid")
        else:
            out.append("%d %s" % (len(s), encode(s)))
    sys.stdout.buffer.write("".join(x + "\n" for x in out).encode("utf-8", "surrogatepass"))


main()
