import sys, json

sys.setrecursionlimit(100000)
if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)
data = sys.stdin.buffer.read().decode("utf-8")
val = json.loads(data)


def q(s):
    return json.dumps(s, ensure_ascii=False)


def pp(v, ind):
    if isinstance(v, bool):
        return "true" if v else "false"
    if v is None:
        return "null"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return q(v)
    pad = " " * (ind + 2)
    if isinstance(v, dict):
        if not v:
            return "{}"
        parts = [pad + q(k) + ": " + pp(v[k], ind + 2) for k in sorted(v)]
        return "{\n" + ",\n".join(parts) + "\n" + " " * ind + "}"
    if not v:
        return "[]"
    parts = [pad + pp(x, ind + 2) for x in v]
    return "[\n" + ",\n".join(parts) + "\n" + " " * ind + "]"


sys.stdout.buffer.write((pp(val, 0) + "\n").encode("utf-8"))
