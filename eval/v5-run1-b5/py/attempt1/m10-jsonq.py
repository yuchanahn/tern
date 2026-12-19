import sys, re, json

sys.setrecursionlimit(100000)

NAME = re.compile(r'[A-Za-z_][A-Za-z0-9_]*')
INDEX = re.compile(r'-?[0-9]+')
OP = re.compile(r' *(==|!=|<=|>=|<|>) *')
NUMBER = re.compile(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?')
DECODER = json.JSONDecoder()


class QueryError(Exception):
    pass


def parse_string(q, i):
    if i >= len(q) or q[i] != '"':
        raise QueryError()
    try:
        val, end = DECODER.raw_decode(q, i)
    except ValueError:
        raise QueryError()
    if not isinstance(val, str):
        raise QueryError()
    return val, end


def parse_value(q, i):
    if q.startswith('"', i):
        return parse_string(q, i)
    for word, val in (('true', True), ('false', False), ('null', None)):
        if q.startswith(word, i):
            return val, i + len(word)
    m = NUMBER.match(q, i)
    if m:
        txt = m.group()
        return (float(txt) if '.' in txt else int(txt)), m.end()
    raise QueryError()


def parse_query(q):
    if not q.startswith('$'):
        raise QueryError()
    steps = []
    i = 1
    n = len(q)
    while i < n:
        if q.startswith('..', i):
            m = NAME.match(q, i + 2)
            if not m:
                raise QueryError()
            steps.append(('desc', m.group()))
            i = m.end()
        elif q[i] == '.':
            if q.startswith('*', i + 1):
                steps.append(('all',))
                i += 2
                continue
            m = NAME.match(q, i + 1)
            if not m:
                raise QueryError()
            steps.append(('key', m.group()))
            i = m.end()
        elif q[i] == '[':
            i += 1
            if q.startswith('*]', i):
                steps.append(('all',))
                i += 2
            elif q.startswith('"', i):
                key, i = parse_string(q, i)
                if not q.startswith(']', i):
                    raise QueryError()
                steps.append(('key', key))
                i += 1
            elif q.startswith('?', i):
                m = NAME.match(q, i + 1)
                if not m:
                    raise QueryError()
                key = m.group()
                mo = OP.match(q, m.end())
                if not mo:
                    raise QueryError()
                val, i = parse_value(q, mo.end())
                if not q.startswith(']', i):
                    raise QueryError()
                i += 1
                steps.append(('filter', key, mo.group(1), val))
            else:
                m = INDEX.match(q, i)
                if not m or not q.startswith(']', m.end()):
                    raise QueryError()
                steps.append(('idx', int(m.group())))
                i = m.end() + 1
        else:
            raise QueryError()
    return steps


def is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def json_equal(a, b):
    if isinstance(a, (list, dict)) or isinstance(b, (list, dict)):
        return False
    if is_num(a) and is_num(b):
        return a == b
    if is_num(a) or is_num(b):
        return False
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if a is None or b is None:
        return a is None and b is None
    return a == b


def compare(a, op, b):
    if op == '==':
        return json_equal(a, b)
    if op == '!=':
        return not json_equal(a, b)
    ok = (is_num(a) and is_num(b)) or (isinstance(a, str) and isinstance(b, str))
    if not ok:
        return False
    if op == '<':
        return a < b
    if op == '<=':
        return a <= b
    if op == '>':
        return a > b
    return a >= b


def children(node):
    if isinstance(node, dict):
        return list(node.values())
    if isinstance(node, list):
        return node
    return []


def descend(node, name, out):
    stack = [node]
    while stack:
        cur = stack.pop()
        if isinstance(cur, dict) and name in cur:
            out.append(cur[name])
        kids = children(cur)
        for k in reversed(kids):
            stack.append(k)


def run(doc, steps):
    nodes = [doc]
    for st in steps:
        nxt = []
        kind = st[0]
        for node in nodes:
            if kind == 'key':
                if isinstance(node, dict) and st[1] in node:
                    nxt.append(node[st[1]])
            elif kind == 'idx':
                if isinstance(node, list):
                    k = st[1]
                    if k < 0:
                        k += len(node)
                    if 0 <= k < len(node):
                        nxt.append(node[k])
            elif kind == 'all':
                nxt.extend(children(node))
            elif kind == 'desc':
                descend(node, st[1], nxt)
            else:
                _, key, op, val = st
                for ch in children(node):
                    if isinstance(ch, dict) and key in ch and compare(ch[key], op, val):
                        nxt.append(ch)
        nodes = nxt
    return nodes


def main():
    lines = sys.stdin.read().split('\n')
    sep = next(i for i, l in enumerate(lines) if l.strip() == '---')
    doc = json.loads('\n'.join(lines[:sep]))
    queries = lines[sep + 1:]
    if queries and queries[-1] == '':
        queries.pop()
    out = []
    for q in queries:
        try:
            steps = parse_query(q)
        except QueryError:
            out.append('error')
            continue
        out.append(json.dumps(run(doc, steps), ensure_ascii=False))
    sys.stdout.write(''.join(s + '\n' for s in out))


main()
