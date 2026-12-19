#!/bin/sh
# Native compiler on every existing solution set (final attempt per problem); prints pass counts.
# Usage: sh compiler/test/regress.sh [scratchdir]
L=$(cd "$(dirname "$0")/../.." && pwd)
export TERN_COMPAT=4   # all these solutions were written for v4 or earlier
W=${1:-$HOME/.tern-regress}; rm -rf "$W"; mkdir -p "$W/out"
SETS="v0:eval/v0-run1/tern:bench v1b:eval/v1-run1-bench/tern:bench smoke:private/smoke:bench
v1h:eval/v1-run1/tern:bench2 smoke2:private/smoke2:bench2 v2b2:eval/v2-run1-b2/tern:bench2
v2b3:eval/v2-run1-b3/tern:bench3 v3b3:eval/v3-run1-b3/tern:bench3 smoke3:private/smoke3:bench3
v3b4:eval/v3-run1-b4/tern:bench4 smoke4:private/smoke4:bench4 smoke5:private/smoke5:bench5
v4b4:eval/v4-run1-b4/tern:bench4 v4b5:eval/v4-run1-b5/tern:bench5"
for s in $SETS; do
  name=${s%%:*}; rest=${s#*:}; src=${rest%%:*}; set=${rest#*:}
  d="$W/$name"; mkdir -p "$d"
  if ls "$L/$src"/attempt* >/dev/null 2>&1; then for a in $(ls -d "$L/$src"/attempt* | sort -V); do cp "$a"/*.tn "$d/" 2>/dev/null; done
  else cp "$L/$src"/*.tn "$d/"; fi
  python3 "$L/tools/runtests.py" --lang tern --dir "$d" --set $set --tern "$L/compiler/tern" > "$W/out/$name.txt" 2>&1 &
done
wait
for s in $SETS; do
  name=${s%%:*}; f="$W/out/$name.txt"
  echo "$name: $(grep -c PASS "$f") pass, $(grep -c FAIL "$f") fail $(grep FAIL "$f" | sed 's/ *\[.*//' | tr -s ' ' | tr '\n' ';')"
done
