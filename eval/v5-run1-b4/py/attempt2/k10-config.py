import sys, re

sys.setrecursionlimit(100000)

REF = re.compile(r'\$\{([^}]*)\}')
ESC = {'"': '"', '\\': '\\', 'n': '\n', 't': '\t'}


class Missing(Exception):
    def __init__(self, name):
        self.name = name


class Cycle(Exception):
    pass


def comment_starts(s, i):
    return s[i] in ';#' and (i == 0 or s[i - 1] == ' ')


def rest_is_end(s, i):
    """True if after index i there are only spaces, or spaces then a comment."""
    j = i
    while j < len(s) and s[j] == ' ':
        j += 1
    if j == len(s):
        return True
    return j > i and comment_starts(s, j)


def read_value(first, lines, pos):
    """Parse VALUE starting with text `first`; lines[pos:] are following input lines.
    Returns (parts, new_pos). parts: list of (quoted, text)."""
    s = first.lstrip(' ')
    parts = []
    raw = []
    i = 0

    def flush(strip):
        text = ''.join(raw)
        if strip:
            text = text.rstrip(' ')
        if text:
            parts.append((False, text))
        raw.clear()

    while True:
        if i >= len(s):
            flush(True)
            break
        c = s[i]
        if c == '"':
            flush(False)
            i += 1
            buf = []
            while i < len(s) and s[i] != '"':
                if s[i] == '\\' and i + 1 < len(s) and s[i + 1] in ESC:
                    buf.append(ESC[s[i + 1]])
                    i += 2
                else:
                    buf.append(s[i])
                    i += 1
            i += 1  # closing quote (or past the end)
            parts.append((True, ''.join(buf)))
            continue
        if comment_starts(s, i):
            flush(True)
            break
        if c == '\\' and rest_is_end(s, i + 1):
            flush(True)
            if pos < len(lines):
                # the joining space is never trimmed, only spaces written before a backslash
                parts.append((False, ' '))
                s = lines[pos].strip(' ')
                pos += 1
                i = 0
                continue
            break
        raw.append(c)
        i += 1
    return parts, pos


def split_name(text, default_section):
    if '.' in text:
        sec, _, key = text.rpartition('.')
        return sec.strip().lower(), key.strip().lower()
    return default_section, text.strip().lower()


def main():
    lines = [l.rstrip('\r') for l in sys.stdin.read().split('\n')]
    sep = next((i for i, l in enumerate(lines) if l.strip() == '%%'), len(lines))
    cfg = lines[:sep]
    queries = lines[sep + 1:]

    data = {}
    section = ''
    pos = 0
    while pos < len(cfg):
        line = cfg[pos].strip(' ')
        pos += 1
        if not line or line[0] in ';#':
            continue
        if line.startswith('[') and line.endswith(']'):
            section = line[1:-1].strip(' ').lower()
            continue
        if '=' in line:
            key, _, rest = line.partition('=')
            key = key.strip(' ').lower()
            if not key:
                continue
            parts, pos = read_value(rest, cfg, pos)
            data[(section, key)] = parts

    done = {}

    def expand(sec, key, active):
        if (sec, key) in done:
            return done[(sec, key)]
        active.add((sec, key))
        out = []
        for quoted, text in data[(sec, key)]:
            if quoted:
                out.append(text)
                continue
            last = 0
            for m in REF.finditer(text):
                out.append(text[last:m.start()])
                rs, rk = split_name(m.group(1), sec)
                if (rs, rk) not in data:
                    raise Missing('%s.%s' % (rs, rk))
                if (rs, rk) in active:
                    raise Cycle()
                out.append(expand(rs, rk, active))
                last = m.end()
            out.append(text[last:])
        active.discard((sec, key))
        result = ''.join(out)
        done[(sec, key)] = result
        return result

    out = []
    for q in queries:
        if not q.strip():
            continue
        sec, key = split_name(q, '')
        if (sec, key) not in data:
            out.append('not found')
            continue
        try:
            out.append(expand(sec, key, set()))
        except Missing as e:
            out.append('error: missing ' + e.name)
        except Cycle:
            out.append('error: cycle')
    sys.stdout.write(''.join(s + '\n' for s in out))


main()
