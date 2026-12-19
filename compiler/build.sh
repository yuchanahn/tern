#!/bin/sh
# Build the Tern toolchain from the C seed, with no Python involved.
#   seed:    ternc0 = gcc(seed/ternc_seed.c)        (C produced earlier by ternc itself)
#   stage 1: ternc0 compiles ternc.tn -> ternc1.c -> gcc -> ternc1
#   stage 2: ternc1 compiles ternc.tn -> ternc2.c -> gcc -> ternc2
#   stage 3: ternc2 compiles ternc.tn -> ternc3.c
#   fixed point: ternc2.c == ternc3.c (the compiler reproduces itself). Then ternc2 is installed.
# Options:
#   --update-seed   copy ternc2.c over seed/ternc_seed.c (do this after changing ternc.tn)
#   --python-check  also compare with the old Python implementation running ternc.tn (reference only)
set -e
sh "$(dirname "$0")/rt/gen_bi.sh"
cd "$(dirname "$0")"
B=${TERN_BUILD:-$HOME/.tern-build}; R=$PWD/rt; CC=${CC:-gcc}
LIBS="-lgc -lgmp -lpcre2-32 -lpthread -lm"
mkdir -p $B
$CC -O2 -c -w -I$R $R/trt.c -o $B/trt.o
$CC -O2 -c -w -I$R $R/trt_lib.c -o $B/trt_lib.o
$CC -O2 -c -w -I$R $R/trt_obj.c -o $B/trt_obj.o
ar rcs $B/libtrt.a $B/trt.o $B/trt_lib.o $B/trt_obj.o
cc_ternc() { $CC -O2 -w -I$R "$1" $B/libtrt.a $LIBS -o "$2"; }
cc_ternc seed/ternc_seed.c $B/ternc0
$B/ternc0 < ternc.tn > $B/ternc1.c; cc_ternc $B/ternc1.c $B/ternc1
$B/ternc1 < ternc.tn > $B/ternc2.c; cc_ternc $B/ternc2.c $B/ternc2
$B/ternc2 < ternc.tn > $B/ternc3.c
if ! cmp -s $B/ternc2.c $B/ternc3.c; then echo "NO fixed point: ternc2.c != ternc3.c"; exit 1; fi
echo "fixed point: ternc2.c == ternc3.c ($(wc -l < $B/ternc2.c) lines, sha256 $(sha256sum $B/ternc2.c | cut -c1-16))"
if cmp -s seed/ternc_seed.c $B/ternc2.c; then echo "seed is current (seed == ternc2.c)"
else echo "seed differs from ternc2.c: compiler changed since the seed was made (run with --update-seed)"; fi
for a in "$@"; do case $a in
  --update-seed) cp $B/ternc2.c seed/ternc_seed.c; echo "seed updated";;
  --python-check)
    python3 ../v1/tern.py ternc.tn < ternc.tn > $B/ternc_py.c
    if cmp -s $B/ternc_py.c $B/ternc2.c; then echo "python reference agrees with ternc2.c"
    else echo "python reference DIFFERS from ternc2.c"; fi;;
esac; done
cp $B/ternc2 $B/ternc.tmp && mv $B/ternc.tmp $B/ternc
echo "installed $B/ternc and $B/libtrt.a"
