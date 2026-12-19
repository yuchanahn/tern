/* Tern native runtime (trt). Values are 16-byte tagged structs; memory is Boehm GC; big ints are GMP. */
#ifndef TRT_H
#define TRT_H
#define GC_THREADS
#include <gc.h>
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <gmp.h>

enum { T_NIL, T_BOOL, T_INT, T_FLOAT, T_BIG, T_STR, T_LIST, T_TUPLE, T_DICT, T_SET, T_FUNC, T_RANGE, T_DEQUE, T_PAT, T_MATCH, T_DATE, T_DTIME, T_TDELTA, T_OBJ, T_CLS, T_FRAC, T_DUMMY };
#define IS_EXT(v) ((v).t >= T_OBJ && (v).t <= T_FRAC)
#define IS_TIME(v) ((v).t == T_DATE || (v).t == T_DTIME || (v).t == T_TDELTA)

typedef struct V { int32_t t; int32_t pad; union { int64_t i; double f; void *p; }; } V;
typedef struct { int64_t n; int64_t hash; uint32_t d[]; } Str;
typedef struct { int64_t n, cap; V *d; } List;              /* list and tuple */
typedef struct { V k, v; uint64_t h; } DEnt;
typedef struct { int64_t n, used, cap, mask; DEnt *e; int64_t *idx; V dflt; int dkind; } Dict;  /* dict and set */
typedef struct { int64_t a, b, s; } Range;
typedef struct { V *d; int64_t head, n, cap; } Deque;
typedef struct { mpz_t z; } Big;
typedef struct { int n; const char *const *names; V *vals; } KW;
typedef struct Func Func;
typedef V (*FnPtr)(Func *, int, V *, KW *);
struct Func { FnPtr fn; const char *name; int np, nd; const char *const *pnames; V *dflt; V **cells; int nc; int memo; Dict *cache; };
typedef struct { V src; int64_t i, n, step; int kind; } It;

#define NIL ((V){.t = T_NIL})
#define TRUE_ ((V){.t = T_BOOL, .i = 1})
#define FALSE_ ((V){.t = T_BOOL, .i = 0})
#define I(x) ((V){.t = T_INT, .i = (int64_t)(x)})
#define FL(x) ((V){.t = T_FLOAT, .f = (double)(x)})
#define B(c) ((V){.t = T_BOOL, .i = (c) ? 1 : 0})
#define AS_STR(v) ((Str *)(v).p)
#define AS_LIST(v) ((List *)(v).p)
#define AS_DICT(v) ((Dict *)(v).p)
#define AS_FUNC(v) ((Func *)(v).p)
#define ARGS(...) ((V[]){__VA_ARGS__})
/* return from a compiled function, restoring the caller's line for error messages */
#define RET(x) do { V r_ = (x); rt_line = sl_; return r_; } while (0)
#define NARGS(...) (int)(sizeof((V[]){__VA_ARGS__}) / sizeof(V))

extern int rt_line;
extern const char *rt_file;

/* errors */
__attribute__((noreturn)) void rt_err(const char *type, const char *fmt, ...);
const char *rt_tname(V v);

/* construction */
V rt_strlit(const char *utf8, int64_t nbytes);
V rt_str_n(const uint32_t *d, int64_t n);
V rt_cstr(const char *s);
V rt_bigstr(const char *dec);
V rt_list_n(int n, V *xs);
V rt_tuple_n(int n, V *xs);
V rt_set_n(int n, V *xs);
V rt_dict_n(int n, V *ks, V *vs);
V rt_newlist(int64_t cap);
V rt_newdict(void);
V rt_newset(void);
V *rt_cell(void);
V rt_mkfunc(FnPtr fn, const char *name, int np, const char *const *pnames, int nd, V *dflt, int nc, V **cells, int memo);
V rt_bifunc(FnPtr fn, const char *name);
V rt_IN(void);

/* slow paths */
V rt_add_slow(V a, V b);
V rt_sub_slow(V a, V b);
V rt_mul_slow(V a, V b);
V rt_floordiv_slow(V a, V b);
V rt_mod_slow(V a, V b);
V rt_truediv(V a, V b);
V rt_pow(V a, V b);
V rt_neg(V a);
V rt_invert(V a);
V rt_band(V a, V b);
V rt_bor(V a, V b);
V rt_bxor(V a, V b);
V rt_shl(V a, V b);
V rt_shr(V a, V b);
V rt_iadd(V a, V b);
int rt_eq_slow(V a, V b);
int rt_cmp(V a, V b);               /* -1/0/1, error if unorderable */
int rt_lt_slow(V a, V b);
int rt_le_slow(V a, V b);
int rt_truthy_slow(V v);
int rt_in(V x, V c);
V rt_getitem_slow(V o, V k);
V rt_getitem_or_nil(V o, V k);
void rt_setitem(V o, V k, V v);
V rt_slice(V o, V a, V b, V c);
void rt_setslice(V o, V a, V b, V c, V v);  /* c = step or NIL */
V rt_call(V f, int argc, V *argv, KW *kw);
V rt_callfn(Func *f, int argc, V *argv, KW *kw);
void rt_args(Func *f, int argc, V *argv, KW *kw, V *out);   /* bind args to params with defaults */
V rt_meth(V o, int mid, int argc, V *argv, KW *kw);
/* Python exceptions (v4): try/except over setjmp; the exception value is its message string */
#include <setjmp.h>
extern jmp_buf *rt_catch_top; extern const char *rt_exc_type; extern V rt_exc_msg;
void rt_exc_register(const char *name, const char *parent);
int rt_exc_match(const char *cls);
__attribute__((noreturn)) void rt_raise(const char *type, V msg);
__attribute__((noreturn)) void rt_reraise(void);
V rt_getattr(V o, V name);
V rt_callattr(V o, V name, int argc, V *argv, KW *kw);
void rt_setattr(V o, V name, V v);
void rt_raise_val(V v);
V rt_time_op(char op, V a, V b);  /* + - * / // on date, datetime, timedelta (trt_lib.c) */
int rt_mid(const char *name);
void rt_iter(It *it, V v);
void rt_unpack(V v, int n, V *out);
V rt_str(V v);                       /* Tern str() */
V rt_repr(V v);
V rt_cat(int n, V *parts);           /* parts already strings */
V rt_format(V v, V spec);
void rt_append(V list, V x);
int64_t rt_len(V v);
uint64_t rt_hash(V v);
V rt_dict_get(Dict *d, V k, int *found);
void rt_dict_set(Dict *d, V k, V v);
V rt_freeze(V v);
void rt_setadd(V s, V x);
int64_t rt_toi64(V v);
void rt_start(void (*mainfn)(void));

/* inline fast paths */
static inline int rt_truthy(V v) {
  if (v.t == T_BOOL || v.t == T_INT) return v.i != 0;
  if (v.t == T_NIL) return 0;
  return rt_truthy_slow(v);
}
static inline V rt_add(V a, V b) {
  int64_t r;
  if (a.t == T_INT && b.t == T_INT && !__builtin_add_overflow(a.i, b.i, &r)) return I(r);
  return rt_add_slow(a, b);
}
static inline V rt_sub(V a, V b) {
  int64_t r;
  if (a.t == T_INT && b.t == T_INT && !__builtin_sub_overflow(a.i, b.i, &r)) return I(r);
  return rt_sub_slow(a, b);
}
static inline V rt_mul(V a, V b) {
  int64_t r;
  if (a.t == T_INT && b.t == T_INT && !__builtin_mul_overflow(a.i, b.i, &r)) return I(r);
  return rt_mul_slow(a, b);
}
static inline V rt_floordiv(V a, V b) {
  if (a.t == T_INT && b.t == T_INT && b.i != 0 && !(b.i == -1 && a.i == INT64_MIN)) {
    int64_t q = a.i / b.i;
    if ((a.i % b.i != 0) && ((a.i < 0) != (b.i < 0))) q--;
    return I(q);
  }
  return rt_floordiv_slow(a, b);
}
static inline V rt_mod(V a, V b) {
  if (a.t == T_INT && b.t == T_INT && b.i != 0 && b.i != -1) {
    int64_t r = a.i % b.i;
    if (r != 0 && ((r < 0) != (b.i < 0))) r += b.i;
    return I(r);
  }
  return rt_mod_slow(a, b);
}
static inline int rt_eq(V a, V b) {
  if (a.t == T_INT && b.t == T_INT) return a.i == b.i;
  return rt_eq_slow(a, b);
}
static inline int rt_lt(V a, V b) {
  if (a.t == T_INT && b.t == T_INT) return a.i < b.i;
  return rt_lt_slow(a, b);
}
static inline int rt_ne(V a, V b) { return !rt_eq(a, b); }
static inline int rt_gt(V a, V b) { return rt_lt(b, a); }
static inline int rt_le(V a, V b) {
  if (a.t == T_INT && b.t == T_INT) return a.i <= b.i;
  return rt_le_slow(a, b);
}
static inline int rt_ge(V a, V b) { return rt_le(b, a); }
static inline V rt_getitem(V o, V k) {
  if (o.t == T_LIST && k.t == T_INT) {
    List *l = AS_LIST(o);
    int64_t i = k.i < 0 ? k.i + l->n : k.i;
    if (i >= 0 && i < l->n) return l->d[i];
  }
  return rt_getitem_slow(o, k);
}
void rt_reserve(V list, It *it);
int rt_next_slow(It *it, V *out);
static inline int rt_next(It *it, V *out) {
  if (it->kind == 0) { List *l = it->src.p; if (it->i >= l->n) return 0; *out = l->d[it->i++]; return 1; }
  if (it->kind == 2) { if (it->step > 0 ? it->i >= it->n : it->i <= it->n) return 0; *out = I(it->i); it->i += it->step; return 1; }
  return rt_next_slow(it, out);
}
static inline V kwget(KW *kw, const char *name, V dflt) {
  if (kw)
    for (int i = 0; i < kw->n; i++)
      if (!strcmp(kw->names[i], name)) return kw->vals[i];
  return dflt;
}
#endif
