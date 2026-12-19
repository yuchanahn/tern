/* internal helpers shared by trt.c and trt_lib.c */
#ifndef TRT_INT_H
#define TRT_INT_H
#include "trt.h"
#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#define ALLOC(sz) GC_MALLOC(sz)
#define ALLOCA_(sz) GC_MALLOC_ATOMIC(sz)
#define NEW(T) ((T *)GC_MALLOC(sizeof(T)))

static inline V mkobj(int t, void *p) { V v; v.t = t; v.pad = 0; v.p = p; return v; }
static inline int isint(V v) { return v.t == T_INT || v.t == T_BOOL || v.t == T_BIG; }
static inline int isnum(V v) { return isint(v) || v.t == T_FLOAT; }
static inline int isseq(V v) { return v.t == T_LIST || v.t == T_TUPLE; }

/* strings */
Str *s_new(int64_t n);
V s_char(uint32_t c);
V s_from_ascii(const char *s, int64_t n);
V s_concat(Str *a, Str *b);
char *s_utf8(Str *s, int64_t *outlen);   /* NUL-terminated */
int s_eq(Str *a, Str *b);
int s_cmp(Str *a, Str *b);
int s_isspace(uint32_t c);

/* string builder */
typedef struct { uint32_t *d; int64_t n, cap; } SB;
void sb_init(SB *b);
void sb_putc(SB *b, uint32_t c);
void sb_puts(SB *b, const char *s);
void sb_putstr(SB *b, Str *s);
V sb_done(SB *b);

/* numbers */
V big_norm(mpz_t z);                  /* takes ownership of z's value (copies) */
void to_mpz(V v, mpz_t out);          /* out must be initialised */
double tofloat(V v);
int64_t toint64(V v, const char *what);
void fmt_float(double x, char *out);  /* Python repr */
V int_from_str(Str *s, int base);
V int_parse(Str *s, int base, int soft);  /* soft: return nil instead of raising */

/* containers */
List *l_new(int64_t cap);
void l_push(List *l, V x);
V l_copy(V v, int t);
Dict *d_new(void);
V d_lookup(Dict *d, V k, int *found);
void d_set(Dict *d, V k, V v);
int d_del(Dict *d, V k, V *out);
V to_list(V iterable);                /* fresh list from any iterable */
Deque *dq_new(void);
void dq_push(Deque *q, V x);
void dq_pushleft(Deque *q, V x);
V dq_pop(Deque *q);
V dq_popleft(Deque *q);
V dq_get(Deque *q, int64_t i);
void dq_set(Deque *q, int64_t i, V x);

/* misc */
V fmt_tern(V v, int nested);          /* Tern _fmt */
void sort_vals(V *xs, int64_t n, V key, int desc);
V copy_shallow(V v);
V rt_newtuple(int64_t n);
void out_write(const char *s, int64_t n);
void out_str(Str *s);
void out_flush(void);
V call1(V f, V a);
V call2(V f, V a, V b);
/* classes and fractions (trt_obj.c) */
const char *obj_tname(V v);
V cls_call(V c, int argc, V *argv, KW *kw);
V obj_call(V o, int argc, V *argv, KW *kw);
V obj_repr(V o);
V obj_str(V o);
uint64_t obj_hash(V o);
int obj_eq(V a, V b);
int obj_cmp(V a, V b);
int obj_truthy(V o);
int64_t obj_len(V o);
V obj_getitem(V o, V k);
void obj_setitem(V o, V k, V v);
int obj_contains(V o, V x);
V obj_iterable(V o);
int obj_isinstance(V x, V c);
int obj_isexc(V x);
V frac_op(int op, V a, V b);
int frac_cmp(V a, V b);
int frac_eq(V a, V b);
uint64_t frac_hash(V v);
V frac_neg(V a);
V frac_abs(V a);
V frac_trunc(V a);
V frac_floor(V a);
V frac_ceil(V a);
V frac_round(V a, V nd);
V frac_repr(V v);
V frac_str(V v);
V frac_meth(V o, const char *m, int argc, V *argv);
double frac_float(V v);
V ext_binop(int op, V a, V b);
#endif
