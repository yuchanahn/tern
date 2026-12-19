#!/bin/sh
# Python-style programs run as Tern (v5 rules). Each .out was checked against python3 by hand;
# the only differences are Tern's print rules (top-level list printed space-separated, true/false).
T=$(cd "$(dirname "$0")" && pwd); p=0; f=0
cd "$T"; for s in py/*.py; do
  if [ "$(sh ../tern "$s" 2>&1)" = "$(cat "${s%.py}.out")" ]; then p=$((p+1)); else f=$((f+1)); echo "FAIL $(basename $s)"; fi
done
echo "pyunit: $p pass, $f fail"
