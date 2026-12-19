#include <setjmp.h>
/* Tern native runtime: core (values, numbers, strings, containers, equality, indexing, iteration, calls). */
#include "trt_int.h"
#include "trt_bi.h"
#include <stdarg.h>
#include <pthread.h>
#include <unistd.h>

int rt_line = 0;
const char *rt_file = "<prog>";

/* ------------------------------------------------------------------ output */
static char *obuf; static int64_t olen, ocap = 1 << 20;
void out_write(const char *s, int64_t n) {
  if (!obuf) obuf = malloc(ocap);
  if (olen + n > ocap) { out_flush(); if (n > ocap) { fwrite(s, 1, n, stdout); return; } }
  memcpy(obuf + olen, s, n); olen += n;
}
void out_flush(void) { if (olen) fwrite(obuf, 1, olen, stdout); olen = 0; fflush(stdout); }
void out_str(Str *s) {
  char tmp[4096]; int k = 0;
  for (int64_t i = 0; i < s->n; i++) {
    uint32_t c = s->d[i];
    if (k > 4088) { out_write(tmp, k); k = 0; }
    if (c < 0x80) tmp[k++] = c;
    else if (c < 0x800) { tmp[k++] = 0xC0 | (c >> 6); tmp[k++] = 0x80 | (c & 63); }
    else if (c < 0x10000) { tmp[k++] = 0xE0 | (c >> 12); tmp[k++] = 0x80 | ((c >> 6) & 63); tmp[k++] = 0x80 | (c & 63); }
    else { tmp[k++] = 0xF0 | (c >> 18); tmp[k++] = 0x80 | ((c >> 12) & 63); tmp[k++] = 0x80 | ((c >> 6) & 63); tmp[k++] = 0x80 | (c & 63); }
  }
  out_write(tmp, k);
}

/* ------------------------------------------------------------------ errors */
extern jmp_buf *rt_catch_top; extern V rt_caught;
const char *rt_exc_type; V rt_exc_msg;
void rt_err_v(const char *type, V msgv) {  /* raise with an exception object as the value (v5 classes) */
  if (rt_catch_top) {
    rt_exc_type = type; rt_exc_msg = msgv;
    char full[2200]; snprintf(full, sizeof full, "%s: %s", type, s_utf8(AS_STR(rt_str(msgv)), NULL)); rt_caught = rt_cstr(full);
    longjmp(*rt_catch_top, 1);
  }
  rt_err(type, "%s", s_utf8(AS_STR(rt_str(msgv)), NULL));
}
void rt_err(const char *type, const char *fmt, ...) {
  char msg[2048]; va_list ap; va_start(ap, fmt); vsnprintf(msg, sizeof msg, fmt, ap); va_end(ap);
  if (rt_catch_top) {  /* inside catch() or try: hand the message to the handler */
    rt_exc_type = type ? type : "Exception"; rt_exc_msg = rt_cstr(msg);
    if (type && !strcmp(type, "TernError")) rt_caught = rt_cstr(msg);
    else { char full[2200]; snprintf(full, sizeof full, "%s: %s", type ? type : "Error", msg); rt_caught = rt_cstr(full); }
    longjmp(*rt_catch_top, 1);
  }
  out_flush();
  if (type && !strcmp(type, "TernError")) fprintf(stderr, "tern: %s:%d: runtime error: TernError: %s\n", rt_file, rt_line, msg);
  else fprintf(stderr, "tern: %s:%d: runtime error: %s: %s\n", rt_file, rt_line, type, msg);
  FILE *sf = rt_line > 0 ? fopen(rt_file, "r") : NULL;  /* source excerpt, like the interpreter */
  if (sf) {
    char buf[4096]; int n = 0;
    while (fgets(buf, sizeof buf, sf)) if (++n == rt_line) {
      char *a = buf, *e = buf + strlen(buf);
      while (*a == ' ' || *a == '\t') a++;
      while (e > a && (e[-1] == '\n' || e[-1] == '\r' || e[-1] == ' ' || e[-1] == '\t')) e--;
      fprintf(stderr, "    %.*s\n", (int)(e - a), a); break;
    }
    fclose(sf);
  }
  fflush(stderr);
  _exit(1);
}
const char *rt_tname(V v) {
  if (IS_EXT(v)) return obj_tname(v);
  static const char *n[] = {"NoneType", "bool", "int", "float", "int", "str", "list", "tuple", "dict", "set", "function", "range", "deque", "re.Pattern", "re.Match", "datetime.date", "datetime.datetime", "datetime.timedelta", "?"};
  return v.t >= 0 && v.t <= T_DUMMY ? n[v.t] : "?";
}

/* ------------------------------------------------------------------ strings */
static V chr_cache[256];
Str *s_new(int64_t n) { Str *s = ALLOCA_(sizeof(Str) + 4 * (n ? n : 1)); s->n = n; s->hash = -1; return s; }
V s_char(uint32_t c) {
  if (c < 256) {
    if (!chr_cache[c].p) { Str *s = s_new(1); s->d[0] = c; chr_cache[c] = mkobj(T_STR, s); }
    return chr_cache[c];
  }
  Str *s = s_new(1); s->d[0] = c; return mkobj(T_STR, s);
}
V s_from_ascii(const char *p, int64_t n) {
  if (n == 1) return s_char((unsigned char)p[0]);
  Str *s = s_new(n);
  for (int64_t i = 0; i < n; i++) s->d[i] = (unsigned char)p[i];
  return mkobj(T_STR, s);
}
V rt_cstr(const char *s) { return rt_strlit(s, strlen(s)); }
V rt_strlit(const char *p, int64_t nb) {
  const unsigned char *u = (const unsigned char *)p;
  uint32_t *tmp = malloc(4 * (nb + 1)); int64_t n = 0;
  for (int64_t i = 0; i < nb;) {
    uint32_t c = u[i];
    if (c < 0x80) i++;
    else if ((c >> 5) == 6 && i + 1 < nb) { c = ((c & 31) << 6) | (u[i + 1] & 63); i += 2; }
    else if ((c >> 4) == 14 && i + 2 < nb) { c = ((c & 15) << 12) | ((u[i + 1] & 63) << 6) | (u[i + 2] & 63); i += 3; }
    else if ((c >> 3) == 30 && i + 3 < nb) { c = ((c & 7) << 18) | ((u[i + 1] & 63) << 12) | ((u[i + 2] & 63) << 6) | (u[i + 3] & 63); i += 4; }
    else { c = 0xFFFD; i++; }
    tmp[n++] = c;
  }
  V r = rt_str_n(tmp, n); free(tmp); return r;
}
V rt_str_n(const uint32_t *d, int64_t n) {
  if (n == 1) return s_char(d[0]);
  Str *s = s_new(n); memcpy(s->d, d, 4 * n); return mkobj(T_STR, s);
}
char *s_utf8(Str *s, int64_t *outlen) {
  char *b = ALLOCA_(4 * s->n + 1); int64_t k = 0;
  for (int64_t i = 0; i < s->n; i++) {
    uint32_t c = s->d[i];
    if (c < 0x80) b[k++] = c;
    else if (c < 0x800) { b[k++] = 0xC0 | (c >> 6); b[k++] = 0x80 | (c & 63); }
    else if (c < 0x10000) { b[k++] = 0xE0 | (c >> 12); b[k++] = 0x80 | ((c >> 6) & 63); b[k++] = 0x80 | (c & 63); }
    else { b[k++] = 0xF0 | (c >> 18); b[k++] = 0x80 | ((c >> 12) & 63); b[k++] = 0x80 | ((c >> 6) & 63); b[k++] = 0x80 | (c & 63); }
  }
  b[k] = 0; if (outlen) *outlen = k; return b;
}
V s_concat(Str *a, Str *b) {
  if (!a->n) return mkobj(T_STR, b);
  if (!b->n) return mkobj(T_STR, a);
  Str *s = s_new(a->n + b->n); memcpy(s->d, a->d, 4 * a->n); memcpy(s->d + a->n, b->d, 4 * b->n);
  return mkobj(T_STR, s);
}
int s_eq(Str *a, Str *b) { return a == b || (a->n == b->n && !memcmp(a->d, b->d, 4 * a->n)); }
int s_cmp(Str *a, Str *b) {
  int64_t m = a->n < b->n ? a->n : b->n;
  for (int64_t i = 0; i < m; i++) if (a->d[i] != b->d[i]) return a->d[i] < b->d[i] ? -1 : 1;
  return a->n < b->n ? -1 : a->n > b->n;
}
int s_isspace(uint32_t c) { return c == ' ' || (c >= 9 && c <= 13) || (c >= 0x1c && c <= 0x1f) || c == 0x85 || c == 0xa0 || c == 0x1680 || (c >= 0x2000 && c <= 0x200a) || c == 0x2028 || c == 0x2029 || c == 0x202f || c == 0x205f || c == 0x3000; }
void sb_init(SB *b) { b->cap = 16; b->n = 0; b->d = ALLOCA_(4 * b->cap); }
void sb_putc(SB *b, uint32_t c) {
  if (b->n == b->cap) { b->cap *= 2; b->d = GC_REALLOC(b->d, 4 * b->cap); }
  b->d[b->n++] = c;
}
void sb_puts(SB *b, const char *s) { while (*s) sb_putc(b, (unsigned char)*s++); }
void sb_putstr(SB *b, Str *s) {
  if (b->n + s->n > b->cap) { while (b->n + s->n > b->cap) b->cap *= 2; b->d = GC_REALLOC(b->d, 4 * b->cap); }
  memcpy(b->d + b->n, s->d, 4 * s->n); b->n += s->n;
}
V sb_done(SB *b) { return rt_str_n(b->d, b->n); }

/* ------------------------------------------------------------------ numbers */
static void *gmp_alloc(size_t n) { return GC_MALLOC_ATOMIC(n); }
static void *gmp_realloc(void *p, size_t o, size_t n) {
  /* limbs may live inside a Big's own block (big_new); never GC_REALLOC an interior pointer */
  if (GC_base(p) != p) { void *q = GC_MALLOC_ATOMIC(n); memcpy(q, p, o < n ? o : n); return q; }
  return GC_REALLOC(p, n);
}
static void gmp_free(void *p, size_t n) { (void)p; (void)n; }

V big_norm(mpz_t z) {
  if (mpz_fits_slong_p(z)) return I(mpz_get_si(z));
  Big *b = NEW(Big); mpz_init_set(b->z, z); return mkobj(T_BIG, b);
}
void to_mpz(V v, mpz_t out) {
  if (v.t == T_BIG) mpz_set(out, ((Big *)v.p)->z);
  else mpz_set_si(out, v.i);
}
double tofloat(V v) {
  if (v.t == T_FLOAT) return v.f;
  if (v.t == T_INT || v.t == T_BOOL) return (double)v.i;
  if (v.t == T_BIG) return mpz_get_d(((Big *)v.p)->z);
  if (v.t == T_FRAC) return frac_float(v);
  rt_err("TypeError", "must be a number, not %s", rt_tname(v));
}
int64_t toint64(V v, const char *what) {
  if (v.t == T_INT || v.t == T_BOOL) return v.i;
  if (v.t == T_BIG) rt_err("OverflowError", "%s too large", what);
  rt_err("TypeError", "%s must be an integer, not %s", what, rt_tname(v));
}
V rt_bigstr(const char *dec) { mpz_t z; mpz_init_set_str(z, dec, 10); V r = big_norm(z); mpz_clear(z); return r; }

typedef void (*mpzop)(mpz_ptr, mpz_srcptr, mpz_srcptr);
/* read-only mpz view of an int value: no copy for big ints, no allocation for small ones */
static inline mpz_srcptr zview(V v, mpz_t tmp, mp_limb_t *limb) {
  if (v.t == T_BIG) return ((Big *)v.p)->z;
  int64_t x = v.i; uint64_t u = x < 0 ? (uint64_t)0 - (uint64_t)x : (uint64_t)x; limb[0] = (mp_limb_t)u;
  return mpz_roinit_n(tmp, limb, x == 0 ? 0 : x < 0 ? -1 : 1);
}
/* result built in place in a new Big; small results come back as plain ints */
static inline V big_take(Big *b) {
  if (mpz_fits_slong_p(b->z)) return I(mpz_get_si(b->z));
  return mkobj(T_BIG, b);
}
/* one block: the Big header followed by room for n limbs (sized so GMP never needs to grow it) */
static inline Big *big_new(int64_t n) {
  if (n < 1) n = 1;
  Big *b = GC_MALLOC(sizeof(Big) + sizeof(mp_limb_t) * n);
  b->z->_mp_alloc = (int)n; b->z->_mp_size = 0; b->z->_mp_d = (mp_limb_t *)(b + 1);
  return b;
}
static V bigop(V a, V b, mpzop op) {
  mpz_t ta, tb; mp_limb_t la[1], lb[1];
  mpz_srcptr x = zview(a, ta, la), y = zview(b, tb, lb);
  int64_t sx = mpz_size(x), sy = mpz_size(y);
  Big *r = big_new(op == mpz_mul ? sx + sy + 1 : (sx > sy ? sx : sy) + 2);
  op(r->z, x, y); return big_take(r);
}
static __attribute__((noreturn)) void binerr(const char *op, V a, V b) {
  rt_err("TypeError", "unsupported operand type(s) for %s: '%s' and '%s'", op, rt_tname(a), rt_tname(b));
}
static V seq_concat(V a, V b) {
  List *x = AS_LIST(a), *y = AS_LIST(b), *r = l_new(x->n + y->n);
  memcpy(r->d, x->d, sizeof(V) * x->n); memcpy(r->d + x->n, y->d, sizeof(V) * y->n); r->n = x->n + y->n;
  return mkobj(a.t, r);
}
V rt_add_slow(V a, V b) {
  if (IS_EXT(a) || IS_EXT(b)) return ext_binop('+', a, b);
  if (IS_TIME(a) || IS_TIME(b)) return rt_time_op('+', a, b);
  if (isint(a) && isint(b)) {
    if (a.t != T_BIG && b.t != T_BIG) { int64_t r; if (!__builtin_add_overflow(a.i, b.i, &r)) return I(r); }
    return bigop(a, b, mpz_add);
  }
  if (isnum(a) && isnum(b)) return FL(tofloat(a) + tofloat(b));
  if (a.t == T_STR && b.t == T_STR) return s_concat(AS_STR(a), AS_STR(b));
  if (a.t == b.t && isseq(a)) return seq_concat(a, b);
  binerr("+", a, b);
}
V rt_sub_slow(V a, V b) {
  if (IS_EXT(a) || IS_EXT(b)) return ext_binop('-', a, b);
  if (IS_TIME(a) || IS_TIME(b)) return rt_time_op('-', a, b);
  if (isint(a) && isint(b)) {
    if (a.t != T_BIG && b.t != T_BIG) { int64_t r; if (!__builtin_sub_overflow(a.i, b.i, &r)) return I(r); }
    return bigop(a, b, mpz_sub);
  }
  if (isnum(a) && isnum(b)) return FL(tofloat(a) - tofloat(b));
  if (a.t == T_SET && b.t == T_SET) {
    Dict *r = d_new(), *x = AS_DICT(a);
    for (int64_t i = 0; i < x->used; i++) if (x->e[i].k.t != T_DUMMY) { int f; d_lookup(AS_DICT(b), x->e[i].k, &f); if (!f) d_set(r, x->e[i].k, NIL); }
    return mkobj(T_SET, r);
  }
  binerr("-", a, b);
}
static V repeat(V s, int64_t n) {
  if (n < 0) n = 0;
  if (s.t == T_STR) {
    Str *x = AS_STR(s), *r = s_new(x->n * n);
    for (int64_t i = 0; i < n; i++) memcpy(r->d + i * x->n, x->d, 4 * x->n);
    return x->n * n == 1 ? s_char(r->d[0]) : mkobj(T_STR, r);
  }
  List *x = AS_LIST(s), *r = l_new(x->n * n);
  for (int64_t i = 0; i < n; i++) memcpy(r->d + i * x->n, x->d, sizeof(V) * x->n);
  r->n = x->n * n; return mkobj(s.t, r);
}
V rt_mul_slow(V a, V b) {
  if (IS_EXT(a) || IS_EXT(b)) return ext_binop('*', a, b);
  if (IS_TIME(a) || IS_TIME(b)) return rt_time_op('*', a, b);
  if (isint(a) && isint(b)) {
    if (a.t != T_BIG && b.t != T_BIG) { int64_t r; if (!__builtin_mul_overflow(a.i, b.i, &r)) return I(r); }
    return bigop(a, b, mpz_mul);
  }
  if (isnum(a) && isnum(b)) return FL(tofloat(a) * tofloat(b));
  if ((a.t == T_STR || isseq(a)) && isint(b)) return repeat(a, toint64(b, "count"));
  if ((b.t == T_STR || isseq(b)) && isint(a)) return repeat(b, toint64(a, "count"));
  binerr("*", a, b);
}
static void zerodiv(V b, const char *what) {
  if ((b.t == T_INT || b.t == T_BOOL) && b.i == 0) rt_err("ZeroDivisionError", "%s", what);
  if (b.t == T_FLOAT && b.f == 0) rt_err("ZeroDivisionError", "%s", what);
}
static void float_divmod(double vx, double wx, double *div, double *mod) {
  double m = fmod(vx, wx), d = (vx - m) / wx;
  if (m) { if ((wx < 0) != (m < 0)) { m += wx; d -= 1.0; } }
  else m = copysign(0.0, wx);
  double fd;
  if (d) { fd = floor(d); if (d - fd > 0.5) fd += 1.0; }
  else fd = copysign(0.0, vx / wx);
  *div = fd; *mod = m;
}
V rt_floordiv_slow(V a, V b) {
  if (IS_EXT(a) || IS_EXT(b)) return ext_binop('f', a, b);
  if (IS_TIME(a) || IS_TIME(b)) return rt_time_op('f', a, b);
  if (isint(a) && isint(b)) {
    zerodiv(b, "integer division or modulo by zero");
    return bigop(a, b, mpz_fdiv_q);
  }
  if (isnum(a) && isnum(b)) {
    zerodiv(b, "float floor division by zero");
    double d, m; float_divmod(tofloat(a), tofloat(b), &d, &m); return FL(d);
  }
  binerr("//", a, b);
}
/* printf-style "%..." % args, by translating each conversion to a format spec */
static V str_percent(Str *f, V args) {
  List *al = NULL; int64_t ai = 0, an = 1;
  if (args.t == T_TUPLE) { al = args.p; an = al->n; }
  SB b; sb_init(&b);
  for (int64_t i = 0; i < f->n; i++) {
    uint32_t c = f->d[i];
    if (c != '%') { sb_putc(&b, c); continue; }
    if (++i >= f->n) rt_err("ValueError", "incomplete format");
    if (f->d[i] == '%') { sb_putc(&b, '%'); continue; }
    char spec[64]; int k = 0; char align = 0, sign = 0, zero = 0;
    for (; i < f->n && strchr("-+ 0#", (int)f->d[i]); i++) {
      if (f->d[i] == '-') align = '<'; else if (f->d[i] == '+') sign = '+'; else if (f->d[i] == ' ') { if (!sign) sign = ' '; } else if (f->d[i] == '0') zero = 1;
    }
    char wid[24]; int wk = 0, prec = -1;
    if (i < f->n && f->d[i] == '*') { if (ai >= an) rt_err("TypeError", "not enough arguments for format string"); wk = snprintf(wid, sizeof wid, "%lld", (long long)rt_toi64(al ? al->d[ai] : args)); ai++; i++; }
    else while (i < f->n && f->d[i] >= '0' && f->d[i] <= '9' && wk < 20) wid[wk++] = (char)f->d[i++];
    wid[wk] = 0;
    if (i < f->n && f->d[i] == '.') { i++; prec = 0; while (i < f->n && f->d[i] >= '0' && f->d[i] <= '9') prec = prec * 10 + (int)(f->d[i++] - '0'); }
    if (i >= f->n) rt_err("ValueError", "incomplete format");
    uint32_t t = f->d[i];
    if (ai >= an) rt_err("TypeError", "not enough arguments for format string");
    V x = al ? al->d[ai] : args; ai++;
    if (t == 's' || t == 'r' || t == 'a') { x = t == 's' ? rt_str(x) : rt_repr(x); if (prec >= 0) { Str *xs = x.p; if (xs->n > prec) x = rt_str_n(xs->d, prec); } prec = -1; t = 0; }
    else if (t == 'c') { x = x.t == T_STR ? x : bi_chr(NULL, 1, &x, NULL); t = 0; }
    else if (t == 'i' || t == 'u') t = 'd';
    else if (!strchr("dfFeEgGxXo", (int)t)) rt_err("ValueError", "unsupported format character '%c'", (int)t);
    if (t == 'd' && x.t == T_FLOAT) x = bi_int(NULL, 1, &x, NULL);
    if (!align) align = (t == 0) ? '>' : 0;
    if (align) spec[k++] = align;
    if (sign && t) spec[k++] = sign;
    if (zero && t && align != '<') spec[k++] = '0';
    for (int q = 0; q < wk; q++) spec[k++] = wid[q];
    if (prec >= 0 && t) k += snprintf(spec + k, 12, ".%d", prec);
    if (t) spec[k++] = (char)t;
    spec[k] = 0;
    V r = rt_format(x, rt_cstr(spec)); sb_putstr(&b, r.p);
  }
  if (ai < an) rt_err("TypeError", "not all arguments converted during string formatting");
  return sb_done(&b);
}
V rt_mod_slow(V a, V b) {
  if (a.t == T_STR) return str_percent(a.p, b);
  if (IS_EXT(a) || IS_EXT(b)) return ext_binop('%', a, b);
  if (isint(a) && isint(b)) {
    zerodiv(b, "integer division or modulo by zero");
    return bigop(a, b, mpz_fdiv_r);
  }
  if (isnum(a) && isnum(b)) {
    zerodiv(b, "float modulo");
    double d, m; float_divmod(tofloat(a), tofloat(b), &d, &m); return FL(m);
  }
  binerr("%", a, b);
}
V rt_truediv(V a, V b) {
  if (IS_EXT(a) || IS_EXT(b)) return ext_binop('/', a, b);
  if (IS_TIME(a) || IS_TIME(b)) return rt_time_op('/', a, b);
  if (isint(a) && isint(b)) {
    zerodiv(b, "division by zero");
    if (a.t != T_BIG && b.t != T_BIG && llabs(a.i) < (1LL << 53) && llabs(b.i) < (1LL << 53)) return FL((double)a.i / (double)b.i);
    mpq_t q; mpq_init(q); mpz_t x, y; mpz_init(x); mpz_init(y); to_mpz(a, x); to_mpz(b, y);
    mpq_set_num(q, x); mpq_set_den(q, y); mpq_canonicalize(q); double r = mpq_get_d(q); mpq_clear(q);
    return FL(r);
  }
  if (isnum(a) && isnum(b)) { zerodiv(b, "float division by zero"); return FL(tofloat(a) / tofloat(b)); }
  binerr("/", a, b);
}
V rt_pow(V a, V b) {
  if (IS_EXT(a) || IS_EXT(b)) return ext_binop('p', a, b);
  if (isint(a) && isint(b)) {
    if (b.t == T_BIG) {
      if (mpz_sgn(((Big *)b.p)->z) < 0) return FL(pow(tofloat(a), tofloat(b)));
      if (a.t != T_BIG && (a.i == 0 || a.i == 1)) return I(a.i);
      if (a.t != T_BIG && a.i == -1) return I(mpz_odd_p(((Big *)b.p)->z) ? -1 : 1);
      rt_err("OverflowError", "exponent too large");
    }
    if (b.i < 0) { if (tofloat(a) == 0) rt_err("ZeroDivisionError", "0.0 cannot be raised to a negative power"); return FL(pow(tofloat(a), (double)b.i)); }
    if (a.t != T_BIG) {
      int64_t r = 1, base = a.i, e = b.i; int ovf = 0;
      while (e) {
        if (e & 1) { if (__builtin_mul_overflow(r, base, &r)) { ovf = 1; break; } }
        e >>= 1;
        if (e && __builtin_mul_overflow(base, base, &base)) { ovf = 1; break; }
      }
      if (!ovf) return I(r);
    }
    mpz_t x; mpz_init(x); to_mpz(a, x); mpz_pow_ui(x, x, (unsigned long)b.i); return big_norm(x);
  }
  if (isnum(a) && isnum(b)) {
    double x = tofloat(a), y = tofloat(b);
    if (x == 0 && y < 0) rt_err("ZeroDivisionError", "0.0 cannot be raised to a negative power");
    if (x < 0 && y != floor(y)) rt_err("ValueError", "math domain error (negative number to a fractional power)");
    return FL(pow(x, y));
  }
  binerr("** or pow()", a, b);
}
V rt_neg(V a) {
  if ((a.t == T_INT || a.t == T_BOOL) && a.i != INT64_MIN) return I(-a.i);
  if (isint(a)) { mpz_t x; mpz_init(x); to_mpz(a, x); mpz_neg(x, x); return big_norm(x); }
  if (a.t == T_FLOAT) return FL(-a.f);
  if (a.t == T_FRAC) return frac_neg(a);
  if (a.t == T_OBJ) return ext_binop('n', a, NIL);
  rt_err("TypeError", "bad operand type for unary -: '%s'", rt_tname(a));
}
V rt_invert(V a) {
  if (a.t == T_INT || a.t == T_BOOL) return I(~a.i);
  if (a.t == T_BIG) { Big *r = big_new((int64_t)mpz_size(((Big *)a.p)->z) + 2); mpz_com(r->z, ((Big *)a.p)->z); return big_take(r); }
  rt_err("TypeError", "bad operand type for unary ~: '%s'", rt_tname(a));
}
static V setop(V a, V b, int op) {   /* 0 and, 1 or, 2 xor */
  Dict *x = AS_DICT(a), *y = AS_DICT(b), *r = d_new(); int f;
  if (op == 1 || op == 2) {
    for (int64_t i = 0; i < x->used; i++) if (x->e[i].k.t != T_DUMMY) { if (op == 2) { d_lookup(y, x->e[i].k, &f); if (f) continue; } d_set(r, x->e[i].k, NIL); }
    for (int64_t i = 0; i < y->used; i++) if (y->e[i].k.t != T_DUMMY) { if (op == 2) { d_lookup(x, y->e[i].k, &f); if (f) continue; } d_set(r, y->e[i].k, NIL); }
  } else
    for (int64_t i = 0; i < x->used; i++) if (x->e[i].k.t != T_DUMMY) { d_lookup(y, x->e[i].k, &f); if (f) d_set(r, x->e[i].k, NIL); }
  return mkobj(T_SET, r);
}
V rt_band(V a, V b) {
  if (a.t == T_OBJ || b.t == T_OBJ) return ext_binop('&', a, b);
  if (a.t == T_BOOL && b.t == T_BOOL) return B(a.i & b.i);
  if ((a.t == T_INT || a.t == T_BOOL) && (b.t == T_INT || b.t == T_BOOL)) return I(a.i & b.i);
  if (isint(a) && isint(b)) return bigop(a, b, mpz_and);
  if (a.t == T_SET && b.t == T_SET) return setop(a, b, 0);
  binerr("&", a, b);
}
V rt_bor(V a, V b) {
  if (a.t == T_OBJ || b.t == T_OBJ) return ext_binop('|', a, b);
  if (a.t == T_BOOL && b.t == T_BOOL) return B(a.i | b.i);
  if ((a.t == T_INT || a.t == T_BOOL) && (b.t == T_INT || b.t == T_BOOL)) return I(a.i | b.i);
  if (isint(a) && isint(b)) return bigop(a, b, mpz_ior);
  if (a.t == T_SET && b.t == T_SET) return setop(a, b, 1);
  if (a.t == T_DICT && b.t == T_DICT) { V r = copy_shallow(a); Dict *y = AS_DICT(b); for (int64_t i = 0; i < y->used; i++) if (y->e[i].k.t != T_DUMMY) d_set(AS_DICT(r), y->e[i].k, y->e[i].v); return r; }
  binerr("|", a, b);
}
V rt_bxor(V a, V b) {
  if (a.t == T_OBJ || b.t == T_OBJ) return ext_binop('^', a, b);
  if (a.t == T_BOOL && b.t == T_BOOL) return B(a.i ^ b.i);
  if ((a.t == T_INT || a.t == T_BOOL) && (b.t == T_INT || b.t == T_BOOL)) return I(a.i ^ b.i);
  if (isint(a) && isint(b)) return bigop(a, b, mpz_xor);
  if (a.t == T_SET && b.t == T_SET) return setop(a, b, 2);
  binerr("^", a, b);
}
V rt_shl(V a, V b) {
  if (!isint(a) || !isint(b)) binerr("<<", a, b);
  int64_t s = toint64(b, "shift count");
  if (s < 0) rt_err("ValueError", "negative shift count");
  if (a.t != T_BIG && s < 63) { int64_t r = a.i << s; if ((r >> s) == a.i) return I(r); }
  mpz_t t; mp_limb_t l[1]; mpz_srcptr x = zview(a, t, l); Big *r = big_new((int64_t)mpz_size(x) + s / GMP_NUMB_BITS + 2); mpz_mul_2exp(r->z, x, s); return big_take(r);
}
V rt_shr(V a, V b) {
  if (!isint(a) || !isint(b)) binerr(">>", a, b);
  int64_t s = toint64(b, "shift count");
  if (s < 0) rt_err("ValueError", "negative shift count");
  if (a.t != T_BIG) return I(s >= 63 ? (a.i < 0 ? -1 : 0) : a.i >> s);
  mpz_t t; mp_limb_t l[1]; mpz_srcptr x = zview(a, t, l); Big *r = big_new((int64_t)mpz_size(x) + 2); mpz_fdiv_q_2exp(r->z, x, s); return big_take(r);
}
V rt_iadd(V a, V b) {
  if (a.t == T_LIST) { V l = to_list(b); List *x = AS_LIST(a), *y = AS_LIST(l); for (int64_t i = 0; i < y->n; i++) l_push(x, y->d[i]); return a; }
  if (a.t == T_DEQUE) { V l = to_list(b); List *y = AS_LIST(l); for (int64_t i = 0; i < y->n; i++) dq_push(a.p, y->d[i]); return a; }
  return rt_add(a, b);
}

/* float repr (shortest round-trip, Python layout) */
void fmt_float(double x, char *out) {
  if (isnan(x)) { strcpy(out, "nan"); return; }
  if (isinf(x)) { strcpy(out, x > 0 ? "inf" : "-inf"); return; }
  if (x == 0) { strcpy(out, signbit(x) ? "-0.0" : "0.0"); return; }
  char buf[64]; int p;
  for (p = 1; p <= 17; p++) { snprintf(buf, sizeof buf, "%.*e", p - 1, x); if (strtod(buf, NULL) == x) break; }
  char dig[32]; int nd = 0, neg = 0; char *q = buf;
  if (*q == '-') { neg = 1; q++; }
  for (; *q && *q != 'e'; q++) if (*q != '.') dig[nd++] = *q;
  int ex = atoi(q + 1);
  while (nd > 1 && dig[nd - 1] == '0') nd--;
  char *o = out; if (neg) *o++ = '-';
  if (ex >= -4 && ex < 16) {
    if (ex >= 0) {
      for (int i = 0; i <= ex; i++) *o++ = i < nd ? dig[i] : '0';
      *o++ = '.';
      if (nd > ex + 1) for (int i = ex + 1; i < nd; i++) *o++ = dig[i];
      else *o++ = '0';
    } else {
      *o++ = '0'; *o++ = '.';
      for (int i = 0; i < -ex - 1; i++) *o++ = '0';
      for (int i = 0; i < nd; i++) *o++ = dig[i];
    }
    *o = 0;
  } else {
    *o++ = dig[0];
    if (nd > 1) { *o++ = '.'; for (int i = 1; i < nd; i++) *o++ = dig[i]; }
    sprintf(o, "e%c%02d", ex < 0 ? '-' : '+', ex < 0 ? -ex : ex);
  }
}

V int_from_str(Str *s, int base) { return int_parse(s, base, 0); }
V int_parse(Str *s, int base, int soft) {
  int64_t a = 0, b = s->n;
  while (a < b && s_isspace(s->d[a])) a++;
  while (b > a && s_isspace(s->d[b - 1])) b--;
  char *buf = ALLOCA_(b - a + 2); int k = 0, digits = 0; int64_t i = a;
  if (i < b && (s->d[i] == '+' || s->d[i] == '-')) buf[k++] = s->d[i++];
  if (base == 0) base = 10;
  if (i + 1 < b && s->d[i] == '0' && ((base == 16 && (s->d[i + 1] | 32) == 'x') || (base == 2 && (s->d[i + 1] | 32) == 'b') || (base == 8 && (s->d[i + 1] | 32) == 'o'))) i += 2;
  int lastus = 1;
  for (; i < b; i++) {
    uint32_t c = s->d[i];
    if (c == '_' && !lastus) { lastus = 1; continue; }
    int dv = c >= '0' && c <= '9' ? (int)c - '0' : (c | 32) >= 'a' && (c | 32) <= 'z' ? (int)(c | 32) - 'a' + 10 : 99;
    if (dv >= base) { digits = -1; break; }
    buf[k++] = c; digits++; lastus = 0;
  }
  buf[k] = 0;
  if (digits <= 0 || lastus) {
    if (soft) return NIL;
    V r = rt_repr(mkobj(T_STR, s)); char *u = s_utf8(AS_STR(r), NULL);
    rt_err("ValueError", "invalid literal for int() with base %d: %s", base, u);
  }
  if (k < 18 && base == 10) return I(strtoll(buf, NULL, 10));
  mpz_t z; mpz_init_set_str(z, buf[0] == '+' ? buf + 1 : buf, base); return big_norm(z);
}

/* ------------------------------------------------------------------ containers */
List *l_new(int64_t cap) { List *l = NEW(List); l->cap = cap < 4 ? 4 : cap; l->n = 0; l->d = ALLOC(sizeof(V) * l->cap); return l; }
void l_push(List *l, V x) {
  if (l->n == l->cap) { l->cap *= 2; l->d = GC_REALLOC(l->d, sizeof(V) * l->cap); }
  l->d[l->n++] = x;
}
V rt_newlist(int64_t cap) { return mkobj(T_LIST, l_new(cap)); }
V rt_newtuple(int64_t n) { List *l = l_new(n); l->n = n; return mkobj(T_TUPLE, l); }
V rt_list_n(int n, V *xs) { List *l = l_new(n); memcpy(l->d, xs, sizeof(V) * n); l->n = n; return mkobj(T_LIST, l); }
V rt_tuple_n(int n, V *xs) { V v = rt_list_n(n, xs); v.t = T_TUPLE; return v; }
V l_copy(V v, int t) { List *s = AS_LIST(v); V r = rt_list_n(0, NULL); List *l = AS_LIST(r); l->cap = s->n < 4 ? 4 : s->n; l->d = ALLOC(sizeof(V) * l->cap); memcpy(l->d, s->d, sizeof(V) * s->n); l->n = s->n; r.t = t; return r; }
void rt_append(V list, V x) {
  if (list.t == T_LIST) l_push(AS_LIST(list), x);
  else if (list.t == T_DEQUE) dq_push(list.p, x);
  else rt_err("AttributeError", "'%s' object has no attribute 'append'", rt_tname(list));
}

static uint64_t mix(uint64_t x) { x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33; x *= 0xc4ceb9fe1a85ec53ULL; x ^= x >> 33; return x; }
uint64_t rt_hash(V v) {
  switch (v.t) {
  case T_NIL: return 0x9e3779b97f4a7c15ULL;
  case T_BOOL: case T_INT: return mix((uint64_t)v.i);
  case T_FLOAT:
    if (v.f == floor(v.f) && fabs(v.f) < 9.2e18) return mix((uint64_t)(int64_t)v.f);
    { uint64_t b; memcpy(&b, &v.f, 8); return mix(b ^ 0x5555); }
  case T_BIG: { Big *b = v.p; uint64_t h = mpz_sgn(b->z) * 31; size_t n = mpz_size(b->z); for (size_t i = 0; i < n; i++) h = mix(h ^ mpz_getlimbn(b->z, i)); return h; }
  case T_STR: {
    Str *s = v.p; if (s->hash != -1) return (uint64_t)s->hash;
    uint64_t h = 1469598103934665603ULL; for (int64_t i = 0; i < s->n; i++) { h ^= s->d[i]; h *= 1099511628211ULL; }
    h = mix(h) & 0x7fffffffffffffffULL; s->hash = (int64_t)h; return h;
  }
  case T_TUPLE: { List *l = v.p; uint64_t h = 0x345678; for (int64_t i = 0; i < l->n; i++) h = mix(h * 1000003 ^ rt_hash(l->d[i])); return h ^ l->n; }
  case T_FUNC: return mix((uint64_t)(uintptr_t)v.p);
  case T_RANGE: { Range *r = v.p; return mix(r->a * 31 + r->b * 17 + r->s); }
  case T_DATE: case T_DTIME: case T_TDELTA: return mix((uint64_t)v.i * 7 + v.t);
  case T_OBJ: case T_CLS: return obj_hash(v);
  case T_FRAC: return frac_hash(v);
  }
  rt_err("TypeError", "unhashable type: '%s'", rt_tname(v));
}

Dict *d_new(void) { Dict *d = NEW(Dict); d->mask = 7; d->idx = ALLOCA_(8 * 8); memset(d->idx, -1, 8 * 8); d->cap = 5; d->e = ALLOC(sizeof(DEnt) * d->cap); return d; }
V rt_newdict(void) { return mkobj(T_DICT, d_new()); }
V rt_newset(void) { return mkobj(T_SET, d_new()); }
static int64_t d_find(Dict *d, V k, uint64_t h, int64_t *slot) {
  int64_t i = h & d->mask;
  for (;;) {
    int64_t ix = d->idx[i];
    if (ix == -1) { if (slot) *slot = i; return -1; }
    DEnt *e = &d->e[ix];
    if (e->h == h && e->k.t != T_DUMMY && rt_eq(e->k, k)) { if (slot) *slot = i; return ix; }
    i = (i + 1) & d->mask;
  }
}
static void d_rebuild(Dict *d, int64_t want) {
  int64_t tsz = 8; while (tsz * 2 < want * 3) tsz *= 2;
  int64_t ecap = tsz * 2 / 3; if (ecap < want) ecap = want;
  DEnt *ne = ALLOC(sizeof(DEnt) * ecap); int64_t k = 0;
  for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) ne[k++] = d->e[i];
  d->e = ne; d->used = k; d->cap = ecap; d->mask = tsz - 1;
  d->idx = ALLOCA_(8 * tsz); memset(d->idx, -1, 8 * tsz);
  for (int64_t i = 0; i < k; i++) { int64_t j = ne[i].h & d->mask; while (d->idx[j] != -1) j = (j + 1) & d->mask; d->idx[j] = i; }
}
V d_lookup(Dict *d, V k, int *found) {
  int64_t ix = d_find(d, k, rt_hash(k), NULL);
  if (ix < 0) { *found = 0; return NIL; }
  *found = 1; return d->e[ix].v;
}
void d_set(Dict *d, V k, V v) {
  uint64_t h = rt_hash(k); int64_t slot;
  int64_t ix = d_find(d, k, h, &slot);
  if (ix >= 0) { d->e[ix].v = v; return; }
  if (d->used >= d->cap) { d_rebuild(d, (d->n + 1) * 2); d_find(d, k, h, &slot); }
  d->e[d->used] = (DEnt){k, v, h}; d->idx[slot] = d->used++; d->n++;
}
int d_del(Dict *d, V k, V *out) {
  int64_t ix = d_find(d, k, rt_hash(k), NULL);
  if (ix < 0) return 0;
  if (out) *out = d->e[ix].v;
  d->e[ix].k.t = T_DUMMY; d->e[ix].v = NIL; d->n--;
  return 1;
}
V rt_dict_get(Dict *d, V k, int *found) { return d_lookup(d, k, found); }
void rt_dict_set(Dict *d, V k, V v) { d_set(d, k, v); }
V rt_set_n(int n, V *xs) { Dict *d = d_new(); for (int i = 0; i < n; i++) d_set(d, xs[i], NIL); return mkobj(T_SET, d); }
V rt_dict_n(int n, V *ks, V *vs) { Dict *d = d_new(); for (int i = 0; i < n; i++) d_set(d, ks[i], vs[i]); return mkobj(T_DICT, d); }

Deque *dq_new(void) { Deque *q = NEW(Deque); q->cap = 8; q->d = ALLOC(sizeof(V) * 8); return q; }
static void dq_grow(Deque *q) {
  V *nd = ALLOC(sizeof(V) * q->cap * 2);
  for (int64_t i = 0; i < q->n; i++) nd[i] = q->d[(q->head + i) % q->cap];
  q->d = nd; q->head = 0; q->cap *= 2;
}
void dq_push(Deque *q, V x) { if (q->n == q->cap) dq_grow(q); q->d[(q->head + q->n) % q->cap] = x; q->n++; }
void dq_pushleft(Deque *q, V x) { if (q->n == q->cap) dq_grow(q); q->head = (q->head + q->cap - 1) % q->cap; q->d[q->head] = x; q->n++; }
V dq_pop(Deque *q) { if (!q->n) rt_err("IndexError", "pop from an empty deque"); q->n--; return q->d[(q->head + q->n) % q->cap]; }
V dq_popleft(Deque *q) { if (!q->n) rt_err("IndexError", "pop from an empty deque"); V x = q->d[q->head]; q->head = (q->head + 1) % q->cap; q->n--; return x; }
V dq_get(Deque *q, int64_t i) { if (i < 0) i += q->n; if (i < 0 || i >= q->n) rt_err("IndexError", "deque index out of range"); return q->d[(q->head + i) % q->cap]; }
void dq_set(Deque *q, int64_t i, V x) { if (i < 0) i += q->n; if (i < 0 || i >= q->n) rt_err("IndexError", "deque index out of range"); q->d[(q->head + i) % q->cap] = x; }

V *rt_cell(void) { V *c = ALLOC(sizeof(V)); *c = NIL; return c; }

int64_t rt_len(V v) {
  switch (v.t) {
  case T_STR: return AS_STR(v)->n;
  case T_LIST: case T_TUPLE: return AS_LIST(v)->n;
  case T_DICT: case T_SET: return AS_DICT(v)->n;
  case T_DEQUE: return ((Deque *)v.p)->n;
  case T_OBJ: return obj_len(v);
  case T_RANGE: { Range *r = v.p; if (r->s > 0) return r->b > r->a ? (r->b - r->a + r->s - 1) / r->s : 0; return r->a > r->b ? (r->a - r->b - r->s - 1) / (-r->s) : 0; }
  }
  rt_err("TypeError", "object of type '%s' has no len()", rt_tname(v));
}
int rt_truthy_slow(V v) {
  switch (v.t) {
  case T_FLOAT: return v.f != 0;
  case T_BIG: return 1;
  case T_FUNC: case T_PAT: case T_MATCH: case T_DATE: case T_DTIME: return 1;
  case T_TDELTA: return v.i != 0;
  case T_OBJ: case T_CLS: return obj_truthy(v);
  case T_FRAC: return frac_cmp(v, I(0)) != 0;
  }
  return rt_len(v) != 0;
}

/* ------------------------------------------------------------------ equality / ordering */
int rt_eq_slow(V a, V b) {
  if (IS_EXT(a) || IS_EXT(b)) {
    if (a.t != T_OBJ && b.t != T_OBJ && (a.t == T_FRAC || b.t == T_FRAC)) return frac_eq(a, b);
    return obj_eq(a, b);
  }
  if (isnum(a) && isnum(b)) {
    if (a.t == T_FLOAT || b.t == T_FLOAT) {
      if (a.t == T_BIG) return mpz_cmp_d(((Big *)a.p)->z, b.f) == 0;
      if (b.t == T_BIG) return mpz_cmp_d(((Big *)b.p)->z, a.f) == 0;
      return tofloat(a) == tofloat(b);
    }
    if (a.t == T_BIG && b.t == T_BIG) return mpz_cmp(((Big *)a.p)->z, ((Big *)b.p)->z) == 0;
    if (a.t == T_BIG || b.t == T_BIG) return 0;
    return a.i == b.i;
  }
  if (a.t != b.t) return 0;
  switch (a.t) {
  case T_NIL: return 1;
  case T_STR: return s_eq(a.p, b.p);
  case T_LIST: case T_TUPLE: {
    List *x = a.p, *y = b.p; if (x == y) return 1; if (x->n != y->n) return 0;
    for (int64_t i = 0; i < x->n; i++) if (!rt_eq(x->d[i], y->d[i])) return 0;
    return 1;
  }
  case T_DICT: case T_SET: {
    Dict *x = a.p, *y = b.p; if (x == y) return 1; if (x->n != y->n) return 0;
    for (int64_t i = 0; i < x->used; i++) if (x->e[i].k.t != T_DUMMY) {
      int f; V v = d_lookup(y, x->e[i].k, &f); if (!f) return 0;
      if (a.t == T_DICT && !rt_eq(v, x->e[i].v)) return 0;
    }
    return 1;
  }
  case T_DEQUE: {
    Deque *x = a.p, *y = b.p; if (x->n != y->n) return 0;
    for (int64_t i = 0; i < x->n; i++) if (!rt_eq(dq_get(x, i), dq_get(y, i))) return 0;
    return 1;
  }
  case T_RANGE: { Range *x = a.p, *y = b.p; return x->a == y->a && x->b == y->b && x->s == y->s; }
  }
  return a.p == b.p;
}
int rt_cmp(V a, V b) {
  if ((a.t == T_FRAC || b.t == T_FRAC) && (isnum(a) || a.t == T_FRAC) && (isnum(b) || b.t == T_FRAC)) return frac_cmp(a, b);
  if (a.t == T_OBJ || b.t == T_OBJ) return obj_cmp(a, b);
  if (isnum(a) && isnum(b)) {
    if (a.t == T_FLOAT || b.t == T_FLOAT) {
      if (a.t == T_BIG) { int c = mpz_cmp_d(((Big *)a.p)->z, b.f); return c < 0 ? -1 : c > 0; }
      if (b.t == T_BIG) { int c = mpz_cmp_d(((Big *)b.p)->z, a.f); return c < 0 ? 1 : c > 0 ? -1 : 0; }
      double x = tofloat(a), y = tofloat(b); return x < y ? -1 : x > y ? 1 : 0;
    }
    if (a.t == T_BIG || b.t == T_BIG) { mpz_t x, y; mpz_init(x); mpz_init(y); to_mpz(a, x); to_mpz(b, y); int c = mpz_cmp(x, y); return c < 0 ? -1 : c > 0; }
    return a.i < b.i ? -1 : a.i > b.i;
  }
  if (a.t == T_STR && b.t == T_STR) return s_cmp(a.p, b.p);
  if (a.t == b.t && IS_TIME(a)) return a.i < b.i ? -1 : a.i > b.i;
  if (a.t == b.t && (a.t == T_LIST || a.t == T_TUPLE)) {
    List *x = a.p, *y = b.p; int64_t m = x->n < y->n ? x->n : y->n;
    for (int64_t i = 0; i < m; i++) if (!rt_eq(x->d[i], y->d[i])) return rt_cmp(x->d[i], y->d[i]);
    return x->n < y->n ? -1 : x->n > y->n;
  }
  rt_err("TypeError", "'<' not supported between instances of '%s' and '%s'", rt_tname(a), rt_tname(b));
}
int rt_lt_slow(V a, V b) {
  if (a.t == T_FLOAT && b.t == T_FLOAT) return a.f < b.f;
  if (a.t == T_SET && b.t == T_SET) return rt_len(a) < rt_len(b) && rt_eq(setop(a, b, 0), a);
  return rt_cmp(a, b) < 0;
}
int rt_le_slow(V a, V b) {  /* not !(b < a): NaN compares false and <= on sets is subset */
  if (a.t == T_FLOAT && b.t == T_FLOAT) return a.f <= b.f;
  if ((a.t == T_FLOAT && (b.t == T_INT || b.t == T_BOOL)) || (b.t == T_FLOAT && (a.t == T_INT || a.t == T_BOOL)))
    return tofloat(a) <= tofloat(b);
  if (a.t == T_SET && b.t == T_SET) return rt_len(a) <= rt_len(b) && rt_eq(setop(a, b, 0), a);
  return rt_cmp(a, b) <= 0;
}

int rt_in(V x, V c) {
  switch (c.t) {
  case T_OBJ: return obj_contains(c, x);
  case T_STR: {
    if (x.t != T_STR) rt_err("TypeError", "'in <string>' requires string as left operand, not %s", rt_tname(x));
    Str *n = x.p, *h = c.p;
    if (n->n == 0) return 1;
    for (int64_t i = 0; i + n->n <= h->n; i++) if (h->d[i] == n->d[0] && !memcmp(h->d + i, n->d, 4 * n->n)) return 1;
    return 0;
  }
  case T_LIST: case T_TUPLE: { List *l = c.p; for (int64_t i = 0; i < l->n; i++) if (rt_eq(l->d[i], x)) return 1; return 0; }
  case T_DICT: case T_SET: { int f; d_lookup(c.p, x, &f); return f; }
  case T_DEQUE: { Deque *q = c.p; for (int64_t i = 0; i < q->n; i++) if (rt_eq(dq_get(q, i), x)) return 1; return 0; }
  case T_RANGE: {
    if (!isint(x) || x.t == T_BIG) return 0;
    Range *r = c.p; int64_t v = x.i;
    if (r->s > 0 ? (v < r->a || v >= r->b) : (v > r->a || v <= r->b)) return 0;
    return (v - r->a) % r->s == 0;
  }
  }
  rt_err("TypeError", "argument of type '%s' is not iterable", rt_tname(c));
}

/* ------------------------------------------------------------------ indexing */
static int64_t norm_index(V k, int64_t n, const char *what) {
  if (k.t != T_INT && k.t != T_BOOL) {
    if (k.t == T_BIG) rt_err("IndexError", "%s index out of range", what);
    rt_err("TypeError", "%s indices must be integers, not %s", what, rt_tname(k));
  }
  int64_t i = k.i < 0 ? k.i + n : k.i;
  if (i < 0 || i >= n) rt_err("IndexError", "%s index out of range", what);
  return i;
}
static V dict_missing(Dict *d, V k) {
  if (d->dkind == 1) { V v = copy_shallow(d->dflt); d_set(d, k, v); return v; }
  if (d->dkind == 2) { V v = rt_call(d->dflt, 0, NULL, NULL); d_set(d, k, v); return v; }
  V r = rt_repr(k); rt_err("KeyError", "%s", s_utf8(AS_STR(r), NULL));
}
V rt_match_item(V o, V g);
V rt_getitem_slow(V o, V k) {
  switch (o.t) {
  case T_OBJ: return obj_getitem(o, k);
  case T_MATCH: return rt_match_item(o, k);
  case T_LIST: case T_TUPLE: { List *l = o.p; return l->d[norm_index(k, l->n, o.t == T_LIST ? "list" : "tuple")]; }
  case T_STR: { Str *s = o.p; return s_char(s->d[norm_index(k, s->n, "string")]); }
  case T_DICT: { int f; V v = d_lookup(o.p, k, &f); if (f) return v; return dict_missing(o.p, k); }
  case T_DEQUE: { Deque *q = o.p; return dq_get(q, norm_index(k, q->n, "deque")); }
  case T_RANGE: { Range *r = o.p; return I(r->a + r->s * norm_index(k, rt_len(o), "range object")); }
  }
  rt_err("TypeError", "'%s' object is not subscriptable", rt_tname(o));
}
/* d[k] ?? b, xs[i] ?? b: a missing key or an out-of-range index gives nil (nothing is inserted) */
V rt_getitem_or_nil(V o, V k) {
  int64_t n = -1;
  switch (o.t) {
  case T_LIST: case T_TUPLE: n = ((List *)o.p)->n; break;
  case T_STR: n = ((Str *)o.p)->n; break;
  case T_DEQUE: n = ((Deque *)o.p)->n; break;
  case T_RANGE: n = rt_len(o); break;
  case T_DICT: { int f; V v = d_lookup(o.p, k, &f); return f ? v : NIL; }
  }
  if (n >= 0 && (k.t == T_INT || k.t == T_BOOL || k.t == T_BIG)) {
    if (k.t == T_BIG) return NIL;
    int64_t i = k.i < 0 ? k.i + n : k.i;
    if (i < 0 || i >= n) return NIL;
  }
  return rt_getitem(o, k);
}
void rt_setitem(V o, V k, V v) {
  switch (o.t) {
  case T_OBJ: obj_setitem(o, k, v); return;
  case T_LIST: { List *l = o.p; l->d[norm_index(k, l->n, "list assignment")] = v; return; }
  case T_DICT: d_set(o.p, k, v); return;
  case T_DEQUE: { Deque *q = o.p; dq_set(q, norm_index(k, q->n, "deque"), v); return; }
  }
  rt_err("TypeError", "'%s' object does not support item assignment", rt_tname(o));
}
static void slice_idx(int64_t n, V a, V b, V c, int64_t *start, int64_t *stop, int64_t *step) {
  int64_t s = c.t == T_NIL ? 1 : toint64(c, "slice step");
  if (s == 0) rt_err("ValueError", "slice step cannot be zero");
  int64_t lo, hi;
  if (s > 0) {
    lo = a.t == T_NIL ? 0 : toint64(a, "slice index"); hi = b.t == T_NIL ? n : toint64(b, "slice index");
    if (lo < 0) { lo += n; if (lo < 0) lo = 0; } else if (lo > n) lo = n;
    if (hi < 0) { hi += n; if (hi < 0) hi = 0; } else if (hi > n) hi = n;
  } else {
    lo = a.t == T_NIL ? n - 1 : toint64(a, "slice index"); hi = b.t == T_NIL ? -1 : toint64(b, "slice index");
    if (a.t != T_NIL) { if (lo < 0) { lo += n; if (lo < 0) lo = -1; } else if (lo >= n) lo = n - 1; }
    if (b.t != T_NIL) { if (hi < 0) { hi += n; if (hi < 0) hi = -1; } else if (hi >= n) hi = n - 1; }
  }
  *start = lo; *stop = hi; *step = s;
}
V rt_slice(V o, V a, V b, V c) {
  int64_t n, lo, hi, s, cnt;
  if (o.t == T_STR || isseq(o)) n = rt_len(o);
  else if (o.t == T_DEQUE || o.t == T_RANGE) { o = to_list(o); n = rt_len(o); }
  else rt_err("TypeError", "'%s' object is not subscriptable", rt_tname(o));
  slice_idx(n, a, b, c, &lo, &hi, &s);
  cnt = s > 0 ? (hi > lo ? (hi - lo + s - 1) / s : 0) : (lo > hi ? (lo - hi - s - 1) / (-s) : 0);
  if (o.t == T_STR) {
    Str *src = o.p;
    if (s == 1) return rt_str_n(src->d + lo, cnt);
    Str *r = s_new(cnt); for (int64_t i = 0; i < cnt; i++) r->d[i] = src->d[lo + i * s];
    return cnt == 1 ? s_char(r->d[0]) : mkobj(T_STR, r);
  }
  List *src = o.p, *r = l_new(cnt);
  for (int64_t i = 0; i < cnt; i++) r->d[i] = src->d[lo + i * s];
  r->n = cnt; return mkobj(o.t, r);
}
void rt_setslice(V o, V a, V b, V c, V v) {
  if (o.t != T_LIST) rt_err("TypeError", "'%s' object does not support slice assignment", rt_tname(o));
  List *l = o.p; int64_t lo, hi, s; slice_idx(l->n, a, b, c, &lo, &hi, &s);
  List *src = AS_LIST(to_list(v));
  if (s != 1) {
    int64_t cnt = s > 0 ? (hi > lo ? (hi - lo + s - 1) / s : 0) : (lo > hi ? (lo - hi - s - 1) / (-s) : 0);
    if (src->n != cnt) rt_err("ValueError", "attempt to assign sequence of size %lld to extended slice of size %lld", (long long)src->n, (long long)cnt);
    V *tmpv = ALLOC(sizeof(V) * (cnt ? cnt : 1)); memcpy(tmpv, src->d, sizeof(V) * cnt);
    for (int64_t i = 0; i < cnt; i++) l->d[lo + i * s] = tmpv[i];
    return;
  }
  if (hi < lo) hi = lo;
  int64_t nn = l->n - (hi - lo) + src->n;
  V *nd = ALLOC(sizeof(V) * (nn < 4 ? 4 : nn));
  memcpy(nd, l->d, sizeof(V) * lo); memcpy(nd + lo, src->d, sizeof(V) * src->n); memcpy(nd + lo + src->n, l->d + hi, sizeof(V) * (l->n - hi));
  l->d = nd; l->n = nn; l->cap = nn < 4 ? 4 : nn;
}

/* ------------------------------------------------------------------ iteration */
void rt_iter(It *it, V v) {
  it->src = v; it->i = 0;
  switch (v.t) {
  case T_LIST: case T_TUPLE: it->kind = 0; return;
  case T_STR: it->kind = 1; return;
  case T_RANGE: { Range *r = v.p; it->kind = 2; it->i = r->a; it->n = r->b; it->step = r->s; return; }
  case T_DICT: case T_SET: it->kind = 3; return;
  case T_DEQUE: it->kind = 4; return;
  case T_OBJ: rt_iter(it, obj_iterable(v)); return;
  }
  rt_err("TypeError", "'%s' object is not iterable", rt_tname(v));
}
void rt_reserve(V list, It *it) {
  int64_t n = 0;
  switch (it->kind) {
  case 0: n = ((List *)it->src.p)->n; break;
  case 1: n = ((Str *)it->src.p)->n; break;
  case 2: n = it->step > 0 ? (it->n - it->i + it->step - 1) / it->step : (it->i - it->n - it->step - 1) / -it->step; break;
  case 3: n = ((Dict *)it->src.p)->n; break;
  case 4: n = ((Deque *)it->src.p)->n; break;
  }
  List *l = list.p;
  if (n > l->cap && n < (1LL << 28)) { l->cap = n; l->d = GC_REALLOC(l->d, sizeof(V) * n); }
}
int rt_next_slow(It *it, V *out) {
  switch (it->kind) {
  case 0: { List *l = it->src.p; if (it->i >= l->n) return 0; *out = l->d[it->i++]; return 1; }
  case 1: { Str *s = it->src.p; if (it->i >= s->n) return 0; *out = s_char(s->d[it->i++]); return 1; }
  case 2: if (it->step > 0 ? it->i >= it->n : it->i <= it->n) return 0; *out = I(it->i); it->i += it->step; return 1;
  case 3: { Dict *d = it->src.p; while (it->i < d->used && d->e[it->i].k.t == T_DUMMY) it->i++; if (it->i >= d->used) return 0; *out = d->e[it->i++].k; return 1; }
  case 4: { Deque *q = it->src.p; if (it->i >= q->n) return 0; *out = dq_get(q, it->i++); return 1; }
  }
  return 0;
}
V to_list(V v) {
  if (v.t == T_LIST || v.t == T_TUPLE) return l_copy(v, T_LIST);
  It it; rt_iter(&it, v); List *l = l_new(v.t == T_RANGE || v.t == T_STR ? rt_len(v) : 8); V x;
  while (rt_next(&it, &x)) l_push(l, x);
  return mkobj(T_LIST, l);
}
void rt_unpack(V v, int n, V *out) {
  if (!isseq(v)) v = to_list(v);
  List *l = v.p;
  if (l->n > n) rt_err("ValueError", "too many values to unpack (expected %d)", n);
  if (l->n < n) rt_err("ValueError", "not enough values to unpack (expected %d, got %lld)", n, (long long)l->n);
  memcpy(out, l->d, sizeof(V) * n);
}

/* ------------------------------------------------------------------ functions */
V rt_mkfunc(FnPtr fn, const char *name, int np, const char *const *pnames, int nd, V *dflt, int nc, V **cells, int memo) {
  Func *f = NEW(Func); f->fn = fn; f->name = name; f->np = np; f->pnames = pnames; f->nd = nd; f->nc = nc;
  if (nd) { f->dflt = ALLOC(sizeof(V) * nd); memcpy(f->dflt, dflt, sizeof(V) * nd); }
  if (nc) { f->cells = ALLOC(sizeof(V *) * nc); memcpy(f->cells, cells, sizeof(V *) * nc); }
  f->memo = memo; if (memo) f->cache = d_new();
  return mkobj(T_FUNC, f);
}
V rt_bifunc(FnPtr fn, const char *name) {  /* interned, so `type(x) == int` compares equal */
  static FnPtr fns[256]; static V vals[256]; static int n;
  for (int i = 0; i < n; i++) if (fns[i] == fn) return vals[i];
  V v = rt_mkfunc(fn, name, -1, NULL, 0, NULL, 0, NULL, 0);
  if (n < 256) { fns[n] = fn; vals[n] = v; GC_add_roots(&vals[n], &vals[n] + 1); n++; }
  return v;
}
void rt_args(Func *f, int argc, V *argv, KW *kw, V *out) {
  int np = f->np;
  if (!kw && argc == np) { memcpy(out, argv, sizeof(V) * np); return; }
  if (argc > np) rt_err("TypeError", "%s() takes %d positional argument%s but %d were given", f->name, np, np == 1 ? "" : "s", argc);
  int set[64] = {0};
  for (int i = 0; i < argc; i++) { out[i] = argv[i]; set[i] = 1; }
  if (kw) for (int j = 0; j < kw->n; j++) {
    int p = -1; for (int i = 0; i < np; i++) if (!strcmp(f->pnames[i], kw->names[j])) p = i;
    if (p < 0) rt_err("TypeError", "%s() got an unexpected keyword argument '%s'", f->name, kw->names[j]);
    if (set[p]) rt_err("TypeError", "%s() got multiple values for argument '%s'", f->name, kw->names[j]);
    out[p] = kw->vals[j]; set[p] = 1;
  }
  for (int i = 0; i < np; i++) if (!set[i]) {
    int di = i - (np - f->nd);
    if (di < 0) rt_err("TypeError", "%s() missing required argument: '%s'", f->name, f->pnames[i]);
    out[i] = f->dflt[di];
  }
}
V rt_freeze(V v) {
  if (v.t == T_LIST || v.t == T_TUPLE) {
    List *l = v.p; V r = rt_newtuple(l->n);
    for (int64_t i = 0; i < l->n; i++) AS_LIST(r)->d[i] = rt_freeze(l->d[i]);
    return r;
  }
  if (v.t == T_SET || v.t == T_DICT) {
    Dict *d = v.p; V r = rt_newlist(d->n);
    for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY)
      l_push(AS_LIST(r), v.t == T_SET ? rt_freeze(d->e[i].k) : rt_tuple_n(2, ARGS(d->e[i].k, rt_freeze(d->e[i].v))));
    sort_vals(AS_LIST(r)->d, AS_LIST(r)->n, NIL, 0);
    r.t = T_TUPLE; return rt_tuple_n(2, ARGS(I(v.t), r));
  }
  return v;
}
V rt_callfn(Func *f, int argc, V *argv, KW *kw) {
  if (f->memo) {
    V key = rt_newtuple(argc);
    for (int i = 0; i < argc; i++) AS_LIST(key)->d[i] = rt_freeze(argv[i]);
    if (kw) for (int i = 0; i < kw->n; i++) l_push(AS_LIST(key), rt_tuple_n(2, ARGS(rt_cstr(kw->names[i]), rt_freeze(kw->vals[i]))));
    int fnd; V r = d_lookup(f->cache, key, &fnd);
    if (fnd) return r;
    r = f->fn(f, argc, argv, kw); d_set(f->cache, key, r); return r;
  }
  return f->fn(f, argc, argv, kw);
}
V rt_call(V f, int argc, V *argv, KW *kw) {
  if (f.t == T_CLS) return cls_call(f, argc, argv, kw);
  if (f.t == T_OBJ) return obj_call(f, argc, argv, kw);
  if (f.t != T_FUNC) rt_err("TypeError", "'%s' object is not callable", rt_tname(f));
  return rt_callfn(f.p, argc, argv, kw);
}
V call1(V f, V a) { return rt_call(f, 1, &a, NULL); }
V call2(V f, V a, V b) { V xs[2] = {a, b}; return rt_call(f, 2, xs, NULL); }

/* ------------------------------------------------------------------ stdin, startup */
static V IN_val; static int IN_read;
V rt_IN(void) {
  if (!IN_read) {
    size_t cap = 1 << 16, n = 0; char *buf = malloc(cap); size_t k;
    while ((k = fread(buf + n, 1, cap - n, stdin)) > 0) { n += k; if (n == cap) { cap *= 2; buf = realloc(buf, cap); } }
    IN_val = rt_strlit(buf, n); free(buf); IN_read = 1;
  }
  return IN_val;
}
static void (*the_main)(void);
static void *thread_main(void *arg) { (void)arg; the_main(); out_flush(); return NULL; }
void rt_start(void (*mainfn)(void)) {
  GC_INIT();
  GC_allow_register_threads();
  /* start with a 256 MB heap and let it grow freely: far fewer collections for allocation-heavy programs */
  GC_expand_hp((size_t)256 << 20);
  GC_set_free_space_divisor(2);
  mp_set_memory_functions(gmp_alloc, gmp_realloc, gmp_free);
  the_main = mainfn;
  pthread_attr_t at; pthread_attr_init(&at); pthread_attr_setstacksize(&at, (size_t)4 << 30);
  pthread_t th;
  if (pthread_create(&th, &at, thread_main, NULL)) { mainfn(); out_flush(); return; }
  pthread_join(th, NULL);
}

void rt_setadd(V s, V x) {
  if (s.t != T_SET) rt_err("AttributeError", "'%s' object has no attribute 'add'", rt_tname(s));
  rt_dict_set(AS_DICT(s), x, NIL);
}
int64_t rt_toi64(V v) {
  if (v.t == T_INT || v.t == T_BOOL) return v.i;
  if (v.t == T_BIG) rt_err("OverflowError", "range bound too large for the native runtime");
  rt_err("TypeError", "'%s' object cannot be interpreted as an integer", rt_tname(v));
}
