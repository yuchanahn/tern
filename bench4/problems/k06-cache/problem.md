# k06-cache

Read all of standard input; write to standard output.

Input: first line the capacity K (1 ≤ K ≤ 100000). Then commands, one per line, each starting with a time T (integer, never smaller than the previous command's time):
- `T set KEY VALUE TTL` — store VALUE under KEY. TTL ≥ 0; the entry expires at time T + TTL, and TTL 0 means it never expires.
- `T get KEY`
- `T del KEY`
- `T count`
KEY and VALUE are words without spaces.

Before each command runs, every entry whose expiry time is ≤ T is removed (silently). Then:
- `set` on a key that is present replaces its value and expiry and makes it the most recently used. On a new key, if the cache already holds K entries, the least recently used entry is removed and `evicted KEY` is printed; then the new entry is added as the most recently used.
- `get` prints the value and makes the entry the most recently used, or prints `miss`.
- `del` removes the entry and prints `ok`, or prints `miss`.
- `count` prints the number of entries.

`set` prints nothing except a possible `evicted` line. There are at most 200000 commands.

Example input:
```
2
1 set a x 5
2 set b y 0
3 get a
4 set c z 0
5 get b
6 set a w 2
8 get a
8 count
9 del c
9 del c
```
Example output:
```
x
evicted b
miss
miss
1
ok
miss
```
