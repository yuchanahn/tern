import sys


def main():
    s = sys.stdin.read()
    n = len(s)
    i = 0
    line = 1
    stack = []  # lines of open braces
    pairs = 0
    depth = 0
    while i < n:
        c = s[i]
        if c == "\n":
            line += 1
            i += 1
        elif c == "/" and i + 1 < n and s[i + 1] == "/":
            while i < n and s[i] != "\n":
                i += 1
        elif c == "/" and i + 1 < n and s[i + 1] == "*":
            i += 2
            while i < n and not (s[i] == "*" and i + 1 < n and s[i + 1] == "/"):
                if s[i] == "\n":
                    line += 1
                i += 1
            i += 2
        elif c == '"' or c == "'":
            q = c
            i += 1
            while i < n:
                d = s[i]
                if d == "\\":
                    if i + 1 < n and s[i + 1] == "\n":
                        line += 1
                    i += 2
                elif d == q:
                    i += 1
                    break
                elif d == "\n":
                    break
                else:
                    i += 1
        elif c == "{":
            stack.append(line)
            depth = max(depth, len(stack))
            i += 1
        elif c == "}":
            if not stack:
                print("unbalanced at line %d" % line)
                return
            stack.pop()
            pairs += 1
            i += 1
        else:
            i += 1
    if stack:
        print("unbalanced at line %d" % stack[0])
    else:
        print(pairs)
        print(depth)


main()
