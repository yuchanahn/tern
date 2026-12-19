import sys

lines = sys.stdin.read().split("\n")
n = int(lines[0])
out = []
for i in range(1, n + 1):
    s = lines[i] if i < len(lines) else ""
    kept = [c.lower() for c in s if c.isascii() and c.isalnum()]
    out.append("YES" if kept == kept[::-1] else "NO")
if out:
    sys.stdout.write("\n".join(out) + "\n")
