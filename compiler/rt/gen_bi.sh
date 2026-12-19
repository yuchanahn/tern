#!/bin/sh
# Regenerate trt_bi.h from the BI(name) definitions in trt_lib.c.
cd "$(dirname "$0")"
{ echo "/* builtin function prototypes (generated from trt_lib.c by gen_bi.sh) */"
  echo "#ifndef TRT_BI_H"; echo "#define TRT_BI_H"
  grep -ho "^BI([A-Za-z_0-9]*)" trt_lib.c trt_obj.c | sed 's/BI(\(.*\))/V bi_\1(Func *, int, V *, KW *);/'
  echo "#endif"; } > trt_bi.h
