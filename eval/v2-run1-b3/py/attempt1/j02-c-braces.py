import sys

s = sys.stdin.buffer.read().decode("utf-8", "replace")
n = len(s)
i = 0
line = 1
stack = []
pairs = 0
maxd = 0
while i < n:
    c = s[i]
    if c == "\n":
        line += 1
        i += 1
        continue
    if c == "/" and i + 1 < n and s[i + 1] == "/":
        while i < n and s[i] != "\n":
            i += 1
        continue
    if c == "/" and i + 1 < n and s[i + 1] == "*":
        j = s.find("*/", i + 2)
        end = n if j < 0 else j + 2
        line += s.count("\n", i, end)
        i = end
        continue
    if c == '"' or c == "'":
        i += 1
        while i < n and s[i] != "\n":
            if s[i] == "\\" and i + 1 < n and s[i + 1] != "\n":
                i += 2
                continue
            if s[i] == c:
                i += 1
                break
            i += 1
        continue
    if c == "{":
        stack.append(line)
        maxd = max(maxd, len(stack))
    elif c == "}":
        if not stack:
            print(f"unbalanced at line {line}")
            sys.exit(0)
        stack.pop()
        pairs += 1
    i += 1

if stack:
    print(f"unbalanced at line {stack[0]}")
else:
    print(pairs)
    print(maxd)
