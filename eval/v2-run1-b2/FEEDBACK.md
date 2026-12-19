# FEEDBACK — v2-run1-b2 (bench2, Tern v2)

## Result
- First try: Tern 15/15, Python 15/15 (v1-run1: Tern 14/15, Python 14/15). No fix rounds.
- Tokens (final, no comments): Tern 2,631 vs Python 2,961 (11% less; v1: 2,595 vs 2,953). Tern + spec 4,151 (spec 1,520,
  v1 1,490). Break-even 69 problems per context.
- Runtime (warm cache): Tern 0.78 s vs Python 1.64 s. Cold (includes compile): 2.35 s vs 1.90 s.
  Biggest Tern wins (warm, slowest test): h04-subtree 0.15 vs 0.57 s, h11-path-count 0.11 vs 0.32 s, h09-meetings 0.13 vs 0.25 s,
  h13-window-max 0.06 vs 0.12 s. Tern was slower only on h12-justify (0.06 vs 0.02 s; cause not checked).

## Where Tern helped
- `IN.ints` with the "a `-` after a digit is not a sign" rule made input parsing one line in most problems (h01, h02, h04,
  h09, h11, h13, h15); h07 used `"YYYY-MM-DD".ints` directly.
- `days()` + `(n + 3) % 7` made h07 trivial and avoided Python's `datetime` lookups.
- `fill(n, [])` copying the container per slot avoided the classic `[[]] * n` aliasing bug (h04, h11).
- `print(list)` printing space-separated items saved the `" ".join(map(str, ...))` noise (h04, h06, h13, h15).
- Unlimited recursion depth: h10 used plain recursion; in Python I'd have needed care for deeper cases.

## Where Tern hurt or was unclear
- h08: unsure whether `IN.lines` keeps a final empty line after the trailing newline (the problem counts every line as a record),
  so I used `IN.split("\n")` and popped the last piece, the Python way. The spec should state `lines` behaviour (see b3 feedback).
- h13: `deque` is documented with `.popleft() .appendleft(x) push` only; I relied on `dq[-1]`, `dq[0]` and `dq.pop()` working
  as in Python (they did).
- h15: `fill(n + 1, nil)` and `x == nil` worked; `inf` exists but mixing it with ints for distances felt riskier, so I used nil.
- Nothing failed, so the remaining risks are all in documentation gaps (listed in the b3 FEEDBACK).

## Confidence
Tern 4/5, Python 5/5.

## Protocol issues
Same as b3: runtime includes C compile on the first run; write-gap timing is meaningless for batched writes.
