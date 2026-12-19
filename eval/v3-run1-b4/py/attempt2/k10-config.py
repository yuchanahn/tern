import sys
import threading

ESC = {'"': '"', '\\': '\\', 'n': '\n', 't': '\t'}


class ResolveError(Exception):
    pass


def split_refs(s, cursec):
    segs = []
    pos = 0
    while True:
        a = s.find("${", pos)
        if a < 0:
            break
        b = s.find("}", a + 2)
        if b < 0:
            break
        if a > pos:
            segs.append(("lit", s[pos:a]))
        inner = s[a + 2:b]
        if "." in inner:
            sec, key = inner.rsplit(".", 1)
        else:
            sec, key = cursec, inner
        segs.append(("ref", sec.strip().lower(), key.strip().lower()))
        pos = b + 1
    if pos < len(s):
        segs.append(("lit", s[pos:]))
    return segs


def parse_value(text, cfg, i, cursec):
    """Parse VALUE starting in text; may consume continuation lines cfg[i:]. Returns (segments, new i)."""
    segs = []
    pos = 0
    while pos < len(text) and text[pos] == " ":
        pos += 1
    vstart = pos
    while pos < len(text):
        if text[pos] == '"':
            pos += 1
            buf = []
            while pos < len(text):
                c = text[pos]
                if c == "\\" and pos + 1 < len(text) and text[pos + 1] in ESC:
                    buf.append(ESC[text[pos + 1]])
                    pos += 2
                elif c == '"':
                    pos += 1
                    break
                else:
                    buf.append(c)
                    pos += 1
            segs.append(("lit", "".join(buf)))
            continue
        j = pos
        comment = False
        while j < len(text):
            c = text[j]
            if c == '"':
                break
            if c in ";#" and (j == vstart or (j > 0 and text[j - 1] == " ")):
                comment = True
                break
            j += 1
        seg = text[pos:j]
        if comment or j >= len(text):
            seg = seg.rstrip(" ")
            if seg.endswith("\\"):
                seg = seg[:-1].rstrip(" ")
                segs.extend(split_refs(seg, cursec))
                if i < len(cfg):
                    # the joining space is a separator of its own, not removable text
                    segs.append(("lit", " "))
                    text = cfg[i].strip(" ")
                    i += 1
                    pos = 0
                    vstart = 0  # a comment char here follows the joining space
                    continue
                break
            segs.extend(split_refs(seg, cursec))
            break
        segs.extend(split_refs(seg, cursec))
        pos = j
    return segs, i


def main():
    lines = sys.stdin.read().split("\n")
    sep = len(lines)
    for k, line in enumerate(lines):
        if line.strip() == "%%":
            sep = k
            break
    cfg = lines[:sep]
    queries = lines[sep + 1:]

    data = {"": {}}
    section = ""
    i = 0
    while i < len(cfg):
        s = cfg[i].strip(" ")
        i += 1
        if not s or s[0] in ";#":
            continue
        if s[0] == "[" and s[-1] == "]" and len(s) >= 2:
            section = s[1:-1].strip(" ").lower()
            data.setdefault(section, {})
            continue
        if "=" in s:
            eq = s.index("=")
            key = s[:eq].strip(" ").lower()
            if not key:
                continue
            segs, i = parse_value(s[eq + 1:], cfg, i, section)
            data.setdefault(section, {})[key] = segs

    memo = {}

    def resolve(sec, key, active):
        if (sec, key) in memo:
            return memo[(sec, key)]
        if (sec, key) in active:
            raise ResolveError("error: cycle")
        active.add((sec, key))
        parts = []
        for seg in data[sec][key]:
            if seg[0] == "lit":
                parts.append(seg[1])
            else:
                s2, k2 = seg[1], seg[2]
                if k2 not in data.get(s2, {}):
                    raise ResolveError("error: missing %s.%s" % (s2, k2))
                parts.append(resolve(s2, k2, active))
        active.discard((sec, key))
        v = "".join(parts)
        memo[(sec, key)] = v
        return v

    out = []
    for q in queries:
        q = q.strip()
        if not q:
            continue
        if "." in q:
            sec, key = q.rsplit(".", 1)
        else:
            sec, key = "", q
        sec = sec.strip().lower()
        key = key.strip().lower()
        if key not in data.get(sec, {}):
            out.append("not found")
            continue
        try:
            out.append(resolve(sec, key, set()))
        except ResolveError as e:
            out.append(str(e))
    sys.stdout.write("".join(x + "\n" for x in out))


sys.setrecursionlimit(1000000)
threading.stack_size(512 * 1024 * 1024)
t = threading.Thread(target=main)
t.start()
t.join()
