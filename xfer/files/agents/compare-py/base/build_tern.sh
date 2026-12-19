#!/bin/sh
# Build a single-file program from the minidb package.
# Usage: build_tern.sh OUTFILE
#
# Module order (dependencies first):
MODULES="errors lexer nodes parser values formatter functions evaluator storage executor main __main__"

set -e
if [ $# -ne 1 ]; then
    echo "usage: $0 OUTFILE" >&2
    exit 2
fi
OUT="$1"
SRC="$(cd "$(dirname "$0")" && pwd)/py/minidb"

: > "$OUT"
for module in $MODULES; do
    echo "# ---- $module.py ----" >> "$OUT"
    grep -v '^from minidb\.' "$SRC/$module.py" >> "$OUT"
    echo "" >> "$OUT"
done
