import sys
import json
import threading

CTRL = {"\b": "\\b", "\f": "\\f", "\n": "\\n", "\r": "\\r", "\t": "\\t"}


def esc(s):
    out = ['"']
    for c in s:
        if c == '"':
            out.append('\\"')
        elif c == "\\":
            out.append("\\\\")
        elif ord(c) < 0x20:
            out.append(CTRL.get(c, "\\u%04x" % ord(c)))
        else:
            out.append(c)
    out.append('"')
    return "".join(out)


def pretty(v, depth, out):
    pad = "  " * depth
    if isinstance(v, dict):
        if not v:
            out.append("{}")
            return
        out.append("{\n")
        keys = sorted(v)
        for i, k in enumerate(keys):
            out.append(pad + "  " + esc(k) + ": ")
            pretty(v[k], depth + 1, out)
            out.append(",\n" if i < len(keys) - 1 else "\n")
        out.append(pad + "}")
    elif isinstance(v, list):
        if not v:
            out.append("[]")
            return
        out.append("[\n")
        for i, x in enumerate(v):
            out.append(pad + "  ")
            pretty(x, depth + 1, out)
            out.append(",\n" if i < len(v) - 1 else "\n")
        out.append(pad + "]")
    elif isinstance(v, str):
        out.append(esc(v))
    elif v is True:
        out.append("true")
    elif v is False:
        out.append("false")
    elif v is None:
        out.append("null")
    else:
        out.append(str(v))


def main():
    text = sys.stdin.buffer.read().decode("utf-8")
    value = json.loads(text)
    out = []
    pretty(value, 0, out)
    out.append("\n")
    sys.stdout.buffer.write("".join(out).encode("utf-8"))


if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)
sys.setrecursionlimit(1000000)
threading.stack_size(512 * 1024 * 1024)
t = threading.Thread(target=main)
t.start()
t.join()
