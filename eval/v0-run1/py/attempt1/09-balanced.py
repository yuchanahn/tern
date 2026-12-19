import sys

lines = sys.stdin.read().split("\n")
n = int(lines[0])
match = {")": "(", "]": "[", "}": "{"}


def balanced(s):
    st = []
    for ch in s:
        if ch in "([{":
            st.append(ch)
        elif ch in match:
            if not st or st.pop() != match[ch]:
                return False
    return not st


out = []
for i in range(1, n + 1):
    s = lines[i] if i < len(lines) else ""
    out.append("YES" if balanced(s) else "NO")
if out:
    sys.stdout.write("\n".join(out) + "\n")
