# 23-lru

Read all of standard input; write to standard output.

Input: first line `C Q` (capacity C >= 1, Q operations), then Q lines, each `get k` or `put k v` (k and v are tokens without spaces).
Simulate an LRU cache of capacity C: `get k` outputs the value for k if present (and marks k most recently used), else -1. `put k v` sets k to v and marks k most recently used; if this makes the cache hold more than C keys, evict the least recently used key.
Output: one line per `get`.
