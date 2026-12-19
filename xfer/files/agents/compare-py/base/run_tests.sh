#!/bin/sh
# Run every tests/NN-name.sql under CPython and under the single-file build,
# comparing each output byte-for-byte with tests/NN-name.out.
#
# Usage: run_tests.sh            run both runtimes
#        run_tests.sh --regen    rewrite the .out files from CPython first
BASE="$(cd "$(dirname "$0")" && pwd)"
TERN="${TERN:-$HOME/.tern-build/tern}"
BUILD="$BASE/build/minidb.tn"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

if [ "$1" = "--regen" ]; then
    for sql in "$BASE"/tests/*.sql; do
        (cd "$BASE/py" && python3 -m minidb < "$sql") > "${sql%.sql}.out"
    done
    echo "regenerated expected outputs"
fi

mkdir -p "$BASE/build"
"$BASE/build_tern.sh" "$BUILD"

total=0
py_pass=0
tn_pass=0
for sql in "$BASE"/tests/*.sql; do
    name="$(basename "$sql" .sql)"
    expected="${sql%.sql}.out"
    total=$((total + 1))
    (cd "$BASE/py" && python3 -m minidb < "$sql") > "$TMP/py.out" 2>&1
    if cmp -s "$TMP/py.out" "$expected"; then
        py_pass=$((py_pass + 1))
    else
        echo "FAIL (python) $name"
    fi
    "$TERN" "$BUILD" < "$sql" > "$TMP/tn.out" 2>&1
    if cmp -s "$TMP/tn.out" "$expected"; then
        tn_pass=$((tn_pass + 1))
    else
        echo "FAIL (tern)   $name"
    fi
done

echo "python: $py_pass/$total passed"
echo "tern:   $tn_pass/$total passed"
[ "$py_pass" -eq "$total" ] && [ "$tn_pass" -eq "$total" ]
