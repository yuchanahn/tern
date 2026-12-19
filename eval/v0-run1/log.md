# eval/v0-run1 log

Evaluator: separate thread, learned Tern only from v0/SPEC.md. Attempt1 written cold, no execution.
Note: one pre-run self-review edit in attempt1 (23-lru.tn: added `key in stamp` guard I had planned but dropped while typing). No Python edits.

## Failures
| problem | lang | attempt | category | cause |
|---|---|---|---|---|
| (none) | — | — | — | Both languages passed 25/25 on attempt1; no fix rounds were needed. |

Post-freeze check: the 23-lru.tn version without the pre-run guard also passes 25/25 tests (stale deque entries are always older than the live one, so the guard is redundant). attempt1 as frozen is the guarded version.
Max runtime per problem: Tern 0.66s (17-dijkstra), Python 0.49s (17-dijkstra); timeout is 10s.
