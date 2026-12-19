#!/bin/sh
# usage: PAIRS="run:set ..." sh compiler/test/pycompat.sh   (one set per call is most reliable)
# run each evaluator's final Python solutions unchanged as Tern
cd /mnt/project-files/llm-lang
tot=0; pass=0
for pair in ${PAIRS:-v1-run1-bench:bench v1-run1:bench2 v2-run1-b2:bench2 v2-run1-b3:bench3 v3-run1-b3:bench3 v3-run1-b4:bench4}; do
  run=${pair%%:*}; set=${pair##*:}; out=/tmp/v4/pyc/$run; rm -rf $out; mkdir -p $out
  for d in $(ls -d eval/$run/py/attempt* | sort -V); do for f in $d/*.py; do b=$(basename $f .py); cp $f $out/$b.tn; done; done
  r=$(python3 tools/runtests.py --lang tern --dir $out --set $set --tern compiler/tern 2>&1 | tail -40)
  p=$(echo "$r" | grep -c ": PASS"); n=$(ls $out | wc -l)
  echo "$run ($set): $p/$n  fails: $(echo "$r" | grep -v ': PASS' | grep -o '^[^ ]*: [A-Z]*' | tr '\n' ' ')"
done
