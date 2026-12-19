import sys

PAIR = {')': '(', ']': '[', '}': '{'}


def ok(s):
    st = []
    for c in s:
        if c in '([{':
            st.append(c)
        elif c in ')]}':
            if not st or st.pop() != PAIR[c]:
                return False
    return not st


lines = sys.stdin.read().split('\n')
n = int(lines[0])
out = []
for i in range(1, n + 1):
    s = lines[i] if i < len(lines) else ''
    out.append("YES" if ok(s) else "NO")
if out:
    print('\n'.join(out))
