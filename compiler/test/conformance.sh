#!/bin/sh
# Run existing Tern solutions through both the Python interpreter and the native compiler
# and compare per-problem results. Solutions are copied to a scratch dir so the evaluator's
# own results files are never touched.  Usage: sh compiler/test/conformance.sh [scratchdir]
L=$(cd "$(dirname "$0")/../.." && pwd)
W=${1:-$HOME/.tern-conf}; rm -rf "$W"; mkdir -p "$W/out"
SETS="bench-a1:eval/v1-run1-bench/tern/attempt1:bench bench-a2:eval/v1-run1-bench/tern/attempt2:bench
bench-v0:eval/v0-run1/tern/attempt1:bench smoke:private/smoke:bench
hard-a1:eval/v1-run1/tern/attempt1:bench2 hard-a2:eval/v1-run1/tern/attempt2:bench2 smoke2:private/smoke2:bench2"
for s in $SETS; do
  name=${s%%:*}; rest=${s#*:}; src=${rest%%:*}; set=${rest#*:}
  for mode in interp native; do
    d="$W/$name-$mode"; mkdir -p "$d"; cp "$L/$src"/*.tn "$d/"
    if [ $mode = interp ]; then r="$L/v1/tern.py"; else r="$L/compiler/tern"; fi
    python3 "$L/tools/runtests.py" --lang tern --dir "$d" --set $set --tern "$r" > "$W/out/$name-$mode.txt" 2>&1 &
  done
done
wait
for s in $SETS; do
  name=${s%%:*}
  a=$(grep -E "PASS|FAIL|MISSING" "$W/out/$name-interp.txt" | sed 's/ *\[.*//' | grep -v MISSING)
  b=$(grep -E "PASS|FAIL|MISSING" "$W/out/$name-native.txt" | sed 's/ *\[.*//' | grep -v MISSING)
  same=$([ "$a" = "$b" ] && echo same || echo DIFFERENT)
  echo "$name: interp $(echo "$a" | grep -c PASS)/$(echo "$a" | grep -c .) native $(echo "$b" | grep -c PASS)/$(echo "$b" | grep -c .) per-problem $same"
done
