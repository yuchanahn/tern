/* Tern native runtime (v5): Python classes (T_CLS, T_OBJ) and fractions.Fraction (T_FRAC). */
#include "trt_int.h"
#include "trt_bi.h"

#define BI(name) V bi_##name(Func *self, int argc, V *argv, KW *kw)

/* ------------------------------------------------------------------ classes */
typedef struct Cls Cls;
struct Cls { const char *name; V namev; Cls *par; Dict *d; Dict *se; int isexc; V fields; int order; };
typedef struct { Cls *cls; Dict *a; } Obj;
enum { K_METH, K_VAL, K_CMETH, K_PROP };

static V S(const char *s) { return rt_cstr(s); }
static V sym(const char *s) {  /* small cache of special-method names */
  static const char *ks[64]; static V vs[64]; static int n;
  for (int i = 0; i < n; i++) if (ks[i] == s) return vs[i];
  V v = S(s); if (n < 64) { ks[n] = s; vs[n] = v; GC_add_roots(&vs[n], &vs[n] + 1); n++; }
  return v;
}
static int cls_find(Cls *c, V name, int *kind, V *val) {
  for (; c; c = c->par) {
    int f; V e = d_lookup(c->d, name, &f);
    if (f) { List *t = e.p; *kind = (int)t->d[0].i; *val = t->d[1]; return 1; }
  }
  return 0;
}
static int find_meth(V o, const char *name, V *fn) {  /* a plain method on an instance's class */
  if (o.t != T_OBJ) return 0;
  int k; V v; if (!cls_find(((Obj *)o.p)->cls, sym(name), &k, &v)) return 0;
  if (k != K_METH) return 0;
  *fn = v; return 1;
}
static int is_sub(Cls *c, Cls *p) { for (; c; c = c->par) if (c == p) return 1; return 0; }
const char *obj_tname(V v) { return v.t == T_OBJ ? ((Obj *)v.p)->cls->name : v.t == T_CLS ? "type" : "Fraction"; }
static V callself(V fn, V self, int argc, V *argv, KW *kw) {
  V xs[argc + 1]; xs[0] = self; if (argc) memcpy(xs + 1, argv, sizeof(V) * argc);
  return rt_call(fn, argc + 1, xs, kw);
}
static V bound_fn(Func *f, int argc, V *argv, KW *kw) { return callself(*f->cells[1], *f->cells[0], argc, argv, kw); }
static V bind(V self, V fn) {
  V *c = ALLOC(sizeof(V) * 2); c[0] = self; c[1] = fn;
  V *cells[2] = {&c[0], &c[1]};
  return rt_mkfunc(bound_fn, AS_FUNC(fn)->name, -1, NULL, 0, NULL, 2, cells, 0);
}

BI(_mkclass) {  /* _mkclass(name, parent class or nil, exception base name or nil, dataclass fields or nil, order, [(name, kind, value)], [(name, setter)]) */
  (void)self; (void)kw; (void)argc;
  Cls *c = NEW(Cls); c->namev = argv[0]; c->name = s_utf8(AS_STR(argv[0]), NULL);
  c->par = argv[1].t == T_CLS ? argv[1].p : NULL;
  c->isexc = argv[2].t != T_NIL || (c->par && c->par->isexc);
  c->fields = argv[3]; c->order = rt_truthy(argv[4]);
  if (c->fields.t == T_NIL && c->par) c->fields = c->par->fields;
  c->d = d_new(); c->se = d_new();
  List *m = AS_LIST(argv[5]);
  for (int64_t i = 0; i < m->n; i++) { List *t = AS_LIST(m->d[i]); d_set(c->d, t->d[0], rt_tuple_n(2, ARGS(t->d[1], t->d[2]))); }
  List *s = AS_LIST(argv[6]);
  for (int64_t i = 0; i < s->n; i++) { List *t = AS_LIST(s->d[i]); d_set(c->se, t->d[0], t->d[1]); }
  return mkobj(T_CLS, c);
}
V cls_call(V cv, int argc, V *argv, KW *kw) {
  Cls *c = cv.p; Obj *ob = NEW(Obj); ob->cls = c; ob->a = d_new(); V o = mkobj(T_OBJ, ob);
  if (c->isexc) d_set(ob->a, sym("args"), rt_tuple_n(argc, argv));
  int k; V init;
  if (cls_find(c, sym("__init__"), &k, &init) && k == K_METH) callself(init, o, argc, argv, kw);
  else if ((argc || kw) && !c->isexc) rt_err("TypeError", "%s() takes no arguments", c->name);
  return o;
}
V obj_call(V o, int argc, V *argv, KW *kw) {
  V fn; if (find_meth(o, "__call__", &fn)) return callself(fn, o, argc, argv, kw);
  rt_err("TypeError", "'%s' object is not callable", obj_tname(o));
}
static __attribute__((noreturn)) void noattr2(V o, V name) {
  if (o.t == T_CLS) rt_err("AttributeError", "type object '%s' has no attribute '%s'", ((Cls *)o.p)->name, s_utf8(AS_STR(name), NULL));
  rt_err("AttributeError", "'%s' object has no attribute '%s'", rt_tname(o), s_utf8(AS_STR(name), NULL));
}
V rt_getattr(V o, V name) {
  int k; V v;
  if (o.t == T_OBJ) {
    Obj *ob = o.p; int f; v = d_lookup(ob->a, name, &f); if (f) return v;
    if (cls_find(ob->cls, name, &k, &v)) switch (k) {
      case K_METH: return bind(o, v);
      case K_VAL: return v;
      case K_CMETH: return bind(mkobj(T_CLS, ob->cls), v);
      case K_PROP: return call1(v, o);
    }
    if (s_eq(AS_STR(name), AS_STR(sym("__class__")))) return mkobj(T_CLS, ob->cls);
    if (s_eq(AS_STR(name), AS_STR(sym("__dict__")))) return mkobj(T_DICT, ob->a);
    noattr2(o, name);
  }
  if (o.t == T_CLS) {
    Cls *c = o.p;
    if (cls_find(c, name, &k, &v)) return k == K_CMETH ? bind(o, v) : v;
    if (s_eq(AS_STR(name), AS_STR(sym("__name__")))) return c->namev;
    noattr2(o, name);
  }
  rt_err("AttributeError", "'%s' object has no attribute '%s'", rt_tname(o), s_utf8(AS_STR(name), NULL));
}
V rt_callattr(V o, V name, int argc, V *argv, KW *kw) {
  int k; V v;
  if (o.t == T_OBJ) {
    Obj *ob = o.p; int f; v = d_lookup(ob->a, name, &f); if (f) return rt_call(v, argc, argv, kw);
    if (cls_find(ob->cls, name, &k, &v)) switch (k) {
      case K_METH: return callself(v, o, argc, argv, kw);
      case K_VAL: return rt_call(v, argc, argv, kw);
      case K_CMETH: return callself(v, mkobj(T_CLS, ob->cls), argc, argv, kw);
      case K_PROP: return rt_call(call1(v, o), argc, argv, kw);
    }
    noattr2(o, name);
  }
  if (o.t == T_CLS) {
    if (cls_find(o.p, name, &k, &v)) return k == K_CMETH ? callself(v, o, argc, argv, kw) : rt_call(v, argc, argv, kw);
    noattr2(o, name);
  }
  return rt_call(rt_getattr(o, name), argc, argv, kw);
}
void rt_setattr(V o, V name, V v) {
  if (o.t == T_OBJ) {
    Obj *ob = o.p;
    for (Cls *c = ob->cls; c; c = c->par) { int f; V s = d_lookup(c->se, name, &f); if (f) { call2(s, o, v); return; } }
    d_set(ob->a, name, v); return;
  }
  if (o.t == T_CLS) { d_set(((Cls *)o.p)->d, name, rt_tuple_n(2, ARGS(I(K_VAL), v))); return; }
  rt_err("AttributeError", "'%s' object has no attribute '%s' (only class instances take new attributes)", rt_tname(o), s_utf8(AS_STR(name), NULL));
}
BI(_supercall) {  /* super().name(args): look the method up from the parent of the class that defines the caller */
  (void)self;
  if (argv[0].t != T_CLS) rt_err("TypeError", "super() outside a class");
  Cls *cl = argv[0].p; V name = argv[1], me = argv[2]; int k; V v;
  if (cl->par && cls_find(cl->par, name, &k, &v)) {
    if (k == K_METH) return callself(v, me, argc - 3, argv + 3, kw);
    if (k == K_CMETH) return callself(v, mkobj(T_CLS, cl->par), argc - 3, argv + 3, kw);
    return k == K_PROP ? call1(v, me) : rt_call(v, argc - 3, argv + 3, kw);
  }
  if (s_eq(AS_STR(name), AS_STR(sym("__init__")))) {  /* object.__init__ / Exception.__init__(*args) */
    if (cl->isexc && me.t == T_OBJ) d_set(((Obj *)me.p)->a, sym("args"), rt_tuple_n(argc - 3, argv + 3));
    return NIL;
  }
  if (s_eq(AS_STR(name), AS_STR(sym("__str__"))) || s_eq(AS_STR(name), AS_STR(sym("__repr__")))) return rt_repr(me);
  noattr2(mkobj(T_CLS, cl), name);
}
int obj_isinstance(V x, V c) { return x.t == T_OBJ && is_sub(((Obj *)x.p)->cls, c.p); }
int obj_isexc(V x) { return x.t == T_OBJ && ((Obj *)x.p)->cls->isexc; }

static V fields_of(V o) {
  List *f = AS_LIST(((Obj *)o.p)->cls->fields); V r = rt_newtuple(f->n);
  for (int64_t i = 0; i < f->n; i++) AS_LIST(r)->d[i] = rt_getattr(o, f->d[i]);
  return r;
}
static V str_of_call(V fn, V o, const char *what) {
  V r = call1(fn, o); if (r.t != T_STR) rt_err("TypeError", "%s returned non-string (type %s)", what, rt_tname(r));
  return r;
}
V obj_repr(V o) {
  if (o.t == T_CLS) { char b[300]; snprintf(b, sizeof b, "<class '%s'>", ((Cls *)o.p)->name); return S(b); }
  Obj *ob = o.p; V fn;
  if (find_meth(o, "__repr__", &fn)) return str_of_call(fn, o, "__repr__");
  SB b; sb_init(&b); sb_puts(&b, ob->cls->name);
  if (ob->cls->fields.t != T_NIL) {
    List *f = AS_LIST(ob->cls->fields); sb_putc(&b, '(');
    for (int64_t i = 0; i < f->n; i++) { if (i) sb_puts(&b, ", "); sb_putstr(&b, f->d[i].p); sb_putc(&b, '='); sb_putstr(&b, AS_STR(rt_repr(rt_getattr(o, f->d[i])))); }
    sb_putc(&b, ')'); return sb_done(&b);
  }
  if (ob->cls->isexc) {
    int f; V a = d_lookup(ob->a, sym("args"), &f); List *l = f && a.t == T_TUPLE ? a.p : NULL;
    sb_putc(&b, '(');
    for (int64_t i = 0; l && i < l->n; i++) { if (i) sb_puts(&b, ", "); sb_putstr(&b, AS_STR(rt_repr(l->d[i]))); }
    sb_putc(&b, ')'); return sb_done(&b);
  }
  sb_init(&b); sb_puts(&b, "<__main__."); sb_puts(&b, ob->cls->name); sb_puts(&b, " object>"); return sb_done(&b);
}
V obj_str(V o) {
  if (o.t == T_OBJ) {
    Obj *ob = o.p; V fn;
    if (find_meth(o, "__str__", &fn)) return str_of_call(fn, o, "__str__");
    if (ob->cls->isexc && !find_meth(o, "__repr__", &fn)) {
      int f; V a = d_lookup(ob->a, sym("args"), &f);
      if (!f || a.t != T_TUPLE) return S("");
      List *l = a.p; if (l->n == 0) return S(""); if (l->n == 1) return rt_str(l->d[0]);
      return rt_repr(a);
    }
  }
  return obj_repr(o);
}
uint64_t obj_hash(V o) {
  if (o.t == T_CLS) return (uint64_t)(uintptr_t)o.p * 0x9e3779b97f4a7c15ULL;
  V fn;
  if (find_meth(o, "__hash__", &fn)) { V h = call1(fn, o); return rt_hash(h); }
  if (((Obj *)o.p)->cls->fields.t != T_NIL) return rt_hash(fields_of(o));
  if (find_meth(o, "__eq__", &fn)) rt_err("TypeError", "unhashable type: '%s' (it defines __eq__ but not __hash__)", obj_tname(o));
  return (uint64_t)(uintptr_t)o.p * 0x9e3779b97f4a7c15ULL;
}
int obj_eq(V a, V b) {
  V fn;
  if (find_meth(a, "__eq__", &fn)) return rt_truthy(call2(fn, a, b));
  if (find_meth(b, "__eq__", &fn)) return rt_truthy(call2(fn, b, a));
  if (a.t == T_OBJ && b.t == T_OBJ && a.p != b.p && ((Obj *)a.p)->cls == ((Obj *)b.p)->cls && ((Obj *)a.p)->cls->fields.t != T_NIL)
    return rt_eq(fields_of(a), fields_of(b));
  return a.t == b.t && a.p == b.p;
}
int obj_cmp(V a, V b) {  /* -1 / 0 / 1 through __lt__ (or __gt__, or a dataclass(order=True)) */
  V fn;
  if (find_meth(a, "__lt__", &fn)) {
    if (rt_truthy(call2(fn, a, b))) return -1;
    V g; if (find_meth(b, "__lt__", &g)) return rt_truthy(call2(g, b, a)) ? 1 : 0;
    if (find_meth(a, "__gt__", &g)) return rt_truthy(call2(g, a, b)) ? 1 : 0;
    return obj_eq(a, b) ? 0 : 1;
  }
  if (find_meth(b, "__lt__", &fn)) { if (rt_truthy(call2(fn, b, a))) return 1; return obj_eq(a, b) ? 0 : -1; }
  if (find_meth(a, "__gt__", &fn)) { if (rt_truthy(call2(fn, a, b))) return 1; return obj_eq(a, b) ? 0 : -1; }
  if (find_meth(b, "__gt__", &fn)) { if (rt_truthy(call2(fn, b, a))) return -1; return obj_eq(a, b) ? 0 : 1; }
  if (a.t == T_OBJ && b.t == T_OBJ && ((Obj *)a.p)->cls == ((Obj *)b.p)->cls && ((Obj *)a.p)->cls->order) return rt_cmp(fields_of(a), fields_of(b));
  rt_err("TypeError", "'<' not supported between instances of '%s' and '%s' (define __lt__)", rt_tname(a), rt_tname(b));
}
int obj_truthy(V o) {
  if (o.t != T_OBJ) return 1;
  V fn;
  if (find_meth(o, "__bool__", &fn)) return rt_truthy(call1(fn, o));
  if (find_meth(o, "__len__", &fn)) return rt_truthy(call1(fn, o));
  return 1;
}
int64_t obj_len(V o) {
  V fn; if (find_meth(o, "__len__", &fn)) return toint64(call1(fn, o), "__len__()");
  rt_err("TypeError", "object of type '%s' has no len()", rt_tname(o));
}
V obj_getitem(V o, V k) {
  V fn; if (find_meth(o, "__getitem__", &fn)) return call2(fn, o, k);
  rt_err("TypeError", "'%s' object is not subscriptable", rt_tname(o));
}
void obj_setitem(V o, V k, V v) {
  V fn; if (find_meth(o, "__setitem__", &fn)) { V xs[3] = {o, k, v}; rt_call(fn, 3, xs, NULL); return; }
  rt_err("TypeError", "'%s' object does not support item assignment", rt_tname(o));
}
int obj_contains(V o, V x) {
  V fn; if (find_meth(o, "__contains__", &fn)) return rt_truthy(call2(fn, o, x));
  if (find_meth(o, "__iter__", &fn)) return rt_in(x, to_list(call1(fn, o)));
  rt_err("TypeError", "argument of type '%s' is not iterable", rt_tname(o));
}
V obj_iterable(V o) {  /* __iter__ must give something iterable (a generator function's list, a list, ...) */
  V fn; if (find_meth(o, "__iter__", &fn)) { V r = call1(fn, o); if (r.t == T_OBJ && r.p == o.p) rt_err("TypeError", "__iter__ returning self (an iterator class) is not supported: write __iter__ with yield"); return r; }
  rt_err("TypeError", "'%s' object is not iterable", rt_tname(o));
}

/* ------------------------------------------------------------------ fractions */
typedef struct { mpq_t q; } Frac;
static V mkfrac(mpq_t q) { Frac *f = NEW(Frac); mpq_init(f->q); mpq_set(f->q, q); return mkobj(T_FRAC, f); }
#define FQ(v) (((Frac *)(v).p)->q)
static void to_mpq(V v, mpq_t out) {  /* out initialised */
  if (v.t == T_FRAC) mpq_set(out, FQ(v));
  else if (v.t == T_FLOAT) { if (!isfinite(v.f)) rt_err("ValueError", "cannot convert %s to Fraction", isnan(v.f) ? "NaN" : "Infinity"); mpq_set_d(out, v.f); }
  else if (isint(v)) { mpz_t z; mpz_init(z); to_mpz(v, z); mpq_set_z(out, z); mpz_clear(z); }
  else rt_err("TypeError", "unsupported type for Fraction: '%s'", rt_tname(v));
}
double frac_float(V v) { return mpq_get_d(FQ(v)); }
static V frac_parse(Str *s) {
  char *u = s_utf8(s, NULL); while (*u == ' ' || *u == '\t' || *u == '\n') u++;
  char *e = u + strlen(u); while (e > u && (e[-1] == ' ' || e[-1] == '\t' || e[-1] == '\n')) *--e = 0;
  mpq_t q; mpq_init(q);
  char *sl = strchr(u, '/');
  if (sl) {
    *sl = 0; mpz_t a, b; mpz_init(a); mpz_init(b);
    if (mpz_set_str(a, *u == '+' ? u + 1 : u, 10) || mpz_set_str(b, sl + 1, 10)) rt_err("ValueError", "Invalid literal for Fraction: '%s'", s_utf8(s, NULL));
    if (!mpz_sgn(b)) rt_err("ZeroDivisionError", "Fraction(%s, 0)", u);
    mpq_set_num(q, a); mpq_set_den(q, b); mpq_canonicalize(q); return mkfrac(q);
  }
  /* decimal: [sign] digits [. digits] [e exp] */
  int neg = 0; char *p = u; if (*p == '+' || *p == '-') neg = *p++ == '-';
  char digs[4096]; int nd = 0, frac = 0, seen = 0, dot = 0;
  for (; *p; p++) {
    if (*p >= '0' && *p <= '9') { if (nd < 4000) digs[nd++] = *p; seen = 1; if (dot) frac++; }
    else if (*p == '.' && !dot) dot = 1;
    else if (*p == '_') continue;
    else break;
  }
  long ex = 0; if (*p == 'e' || *p == 'E') { char *q2; ex = strtol(p + 1, &q2, 10); if (q2 == p + 1) seen = 0; p = q2; }
  if (!seen || *p) rt_err("ValueError", "Invalid literal for Fraction: '%s'", s_utf8(s, NULL));
  digs[nd] = 0; mpz_t z, t; mpz_init_set_str(z, digs, 10); mpz_init(t);
  long sc = ex - frac;
  if (sc >= 0) { mpz_ui_pow_ui(t, 10, (unsigned long)sc); mpz_mul(z, z, t); mpq_set_z(q, z); }
  else { mpz_ui_pow_ui(t, 10, (unsigned long)-sc); mpq_set_num(q, z); mpq_set_den(q, t); mpq_canonicalize(q); }
  if (neg) mpq_neg(q, q);
  return mkfrac(q);
}
BI(Fraction) {
  (void)self; (void)kw;
  if (argc == 0) { mpq_t q; mpq_init(q); return mkfrac(q); }
  if (argc > 2) rt_err("TypeError", "Fraction() takes at most 2 arguments (%d given)", argc);
  if (argc == 1 && argv[0].t == T_STR) return frac_parse(argv[0].p);
  mpq_t a; mpq_init(a); to_mpq(argv[0], a);
  if (argc == 2) {
    if (argv[1].t == T_FLOAT || argv[0].t == T_FLOAT) rt_err("TypeError", "both arguments should be Rational instances");
    mpq_t b; mpq_init(b); to_mpq(argv[1], b);
    if (!mpq_sgn(b)) rt_err("ZeroDivisionError", "Fraction(%s, 0)", s_utf8(AS_STR(rt_str(argv[0])), NULL));
    mpq_div(a, a, b);
  }
  return mkfrac(a);
}
static int numlike(V v) { return isnum(v) || v.t == T_FRAC; }
V frac_op(int op, V a, V b) {
  if (!numlike(a) || !numlike(b)) return NIL;
  if (a.t == T_FLOAT || b.t == T_FLOAT) {
    double x = tofloat(a), y = tofloat(b);
    switch (op) {
    case '+': return FL(x + y); case '-': return FL(x - y); case '*': return FL(x * y);
    case '/': if (y == 0) rt_err("ZeroDivisionError", "float division by zero"); return FL(x / y);
    case 'f': if (y == 0) rt_err("ZeroDivisionError", "float floor division by zero"); return FL(floor(x / y));
    case '%': if (y == 0) rt_err("ZeroDivisionError", "float modulo"); { double m = fmod(x, y); if (m && ((m < 0) != (y < 0))) m += y; return FL(m); }
    case 'p': return FL(pow(x, y));
    }
  }
  mpq_t x, y, r; mpq_init(x); mpq_init(y); mpq_init(r); to_mpq(a, x); to_mpq(b, y);
  switch (op) {
  case '+': mpq_add(r, x, y); return mkfrac(r);
  case '-': mpq_sub(r, x, y); return mkfrac(r);
  case '*': mpq_mul(r, x, y); return mkfrac(r);
  case '/': if (!mpq_sgn(y)) rt_err("ZeroDivisionError", "Fraction division by zero"); mpq_div(r, x, y); return mkfrac(r);
  case 'f': case '%': {
    if (!mpq_sgn(y)) rt_err("ZeroDivisionError", "Fraction modulo by zero");
    mpq_div(r, x, y); mpz_t q; mpz_init(q); mpz_fdiv_q(q, mpq_numref(r), mpq_denref(r));
    if (op == 'f') return big_norm(q);
    mpq_t t; mpq_init(t); mpq_set_z(t, q); mpq_mul(t, t, y); mpq_sub(r, x, t); return mkfrac(r);
  }
  case 'p': {
    if (b.t == T_FRAC && mpz_cmp_ui(mpq_denref(y), 1) != 0) return FL(pow(tofloat(a), tofloat(b)));
    if (!mpz_fits_slong_p(mpq_numref(y))) rt_err("OverflowError", "exponent too large");
    long e = mpz_get_si(mpq_numref(y));
    if (a.t != T_FRAC) { /* int ** Fraction(n, 1) */ }
    unsigned long ae = (unsigned long)(e < 0 ? -e : e);
    if (e < 0 && !mpq_sgn(x)) rt_err("ZeroDivisionError", "Fraction(0, 1) cannot be raised to a negative power");
    mpz_pow_ui(mpq_numref(r), mpq_numref(x), ae); mpz_pow_ui(mpq_denref(r), mpq_denref(x), ae); mpq_canonicalize(r);
    if (e < 0) mpq_inv(r, r);
    return mkfrac(r);
  }
  }
  return NIL;
}
int frac_cmp(V a, V b) {
  if (a.t == T_FLOAT || b.t == T_FLOAT) { double x = tofloat(a), y = tofloat(b); return x < y ? -1 : x > y; }
  mpq_t x, y; mpq_init(x); mpq_init(y); to_mpq(a, x); to_mpq(b, y); int c = mpq_cmp(x, y); return c < 0 ? -1 : c > 0;
}
int frac_eq(V a, V b) { if (!numlike(a) || !numlike(b)) return 0; if ((a.t == T_FLOAT && !isfinite(a.f)) || (b.t == T_FLOAT && !isfinite(b.f))) return 0; return frac_cmp(a, b) == 0; }
uint64_t frac_hash(V v) {
  if (mpz_cmp_ui(mpq_denref(FQ(v)), 1) == 0) { mpz_t z; mpz_init_set(z, mpq_numref(FQ(v))); return rt_hash(big_norm(z)); }
  mpz_t n, d; mpz_init_set(n, mpq_numref(FQ(v))); mpz_init_set(d, mpq_denref(FQ(v)));
  return rt_hash(big_norm(n)) * 1000003 ^ rt_hash(big_norm(d));
}
V frac_neg(V a) { mpq_t r; mpq_init(r); mpq_neg(r, FQ(a)); return mkfrac(r); }
V frac_abs(V a) { mpq_t r; mpq_init(r); mpq_abs(r, FQ(a)); return mkfrac(r); }
static V zv(mpz_srcptr z) { mpz_t t; mpz_init_set(t, z); return big_norm(t); }
V frac_trunc(V a) { mpz_t q; mpz_init(q); mpz_tdiv_q(q, mpq_numref(FQ(a)), mpq_denref(FQ(a))); return big_norm(q); }
V frac_floor(V a) { mpz_t q; mpz_init(q); mpz_fdiv_q(q, mpq_numref(FQ(a)), mpq_denref(FQ(a))); return big_norm(q); }
V frac_ceil(V a) { mpz_t q; mpz_init(q); mpz_cdiv_q(q, mpq_numref(FQ(a)), mpq_denref(FQ(a))); return big_norm(q); }
V frac_round(V a, V nd) {  /* round half to even, like Python */
  mpq_t x; mpq_init(x); mpq_set(x, FQ(a)); mpz_t p; mpz_init(p); long n = nd.t == T_NIL ? 0 : (long)toint64(nd, "ndigits");
  mpz_ui_pow_ui(p, 10, (unsigned long)(n < 0 ? -n : n));
  mpq_t s; mpq_init(s); mpq_set_z(s, p); if (n >= 0) mpq_mul(x, x, s); else mpq_div(x, x, s);
  mpz_t q, r, d2; mpz_init(q); mpz_init(r); mpz_init(d2);
  mpz_fdiv_qr(q, r, mpq_numref(x), mpq_denref(x)); mpz_mul_2exp(r, r, 1); int c = mpz_cmp(r, mpq_denref(x));
  if (c > 0 || (c == 0 && mpz_odd_p(q))) mpz_add_ui(q, q, 1);
  if (nd.t == T_NIL) return big_norm(q);
  mpq_t res; mpq_init(res); mpq_set_z(res, q); if (n >= 0) mpq_div(res, res, s); else mpq_mul(res, res, s);
  return mkfrac(res);
}
V frac_repr(V v) {
  SB b; sb_init(&b); char *n = mpz_get_str(NULL, 10, mpq_numref(FQ(v))), *d = mpz_get_str(NULL, 10, mpq_denref(FQ(v)));
  sb_puts(&b, "Fraction("); sb_puts(&b, n); sb_puts(&b, ", "); sb_puts(&b, d); sb_putc(&b, ')'); return sb_done(&b);
}
V frac_str(V v) {
  SB b; sb_init(&b); char *n = mpz_get_str(NULL, 10, mpq_numref(FQ(v)));
  sb_puts(&b, n);
  if (mpz_cmp_ui(mpq_denref(FQ(v)), 1)) { sb_putc(&b, '/'); sb_puts(&b, mpz_get_str(NULL, 10, mpq_denref(FQ(v)))); }
  return sb_done(&b);
}
V frac_meth(V o, const char *m, int argc, V *argv) {
  if (!strcmp(m, "numerator")) return zv(mpq_numref(FQ(o)));
  if (!strcmp(m, "denominator")) return zv(mpq_denref(FQ(o)));
  if (!strcmp(m, "as_integer_ratio")) return rt_tuple_n(2, ARGS(zv(mpq_numref(FQ(o))), zv(mpq_denref(FQ(o)))));
  if (!strcmp(m, "is_integer")) return B(mpz_cmp_ui(mpq_denref(FQ(o)), 1) == 0);
  if (!strcmp(m, "limit_denominator")) {  /* best approximation with denominator <= max_den (Stern-Brocot, as CPython) */
    mpz_t md; mpz_init(md); to_mpz(argc ? argv[0] : I(1000000), md);
    if (mpz_cmp(mpq_denref(FQ(o)), md) <= 0) return o;
    mpz_t p0, q0, p1, q1, n, d, a, t, q2; mpz_init_set_ui(p0, 0); mpz_init_set_ui(q0, 1); mpz_init_set_ui(p1, 1); mpz_init_set_ui(q1, 0);
    mpz_init_set(n, mpq_numref(FQ(o))); mpz_init_set(d, mpq_denref(FQ(o))); mpz_init(a); mpz_init(t); mpz_init(q2);
    for (;;) {
      mpz_fdiv_q(a, n, d); mpz_mul(q2, a, q1); mpz_add(q2, q2, q0);
      if (mpz_cmp(q2, md) > 0) break;
      mpz_mul(t, a, p1); mpz_add(t, t, p0); mpz_set(p0, p1); mpz_set(q0, q1); mpz_set(p1, t); mpz_set(q1, q2);
      mpz_mul(t, a, d); mpz_sub(t, n, t); mpz_set(n, d); mpz_set(d, t);
      if (!mpz_sgn(d)) break;
    }
    mpz_sub(t, md, q0); mpz_fdiv_q(t, t, q1);  /* k */
    mpq_t b1, b2, e1, e2; mpq_init(b1); mpq_init(b2); mpq_init(e1); mpq_init(e2);
    mpz_t pn, qn; mpz_init(pn); mpz_init(qn); mpz_mul(pn, t, p1); mpz_add(pn, pn, p0); mpz_mul(qn, t, q1); mpz_add(qn, qn, q0);
    mpq_set_num(b1, pn); mpq_set_den(b1, qn); mpq_canonicalize(b1);
    mpq_set_num(b2, p1); mpq_set_den(b2, q1); mpq_canonicalize(b2);
    mpq_sub(e1, b1, FQ(o)); mpq_abs(e1, e1); mpq_sub(e2, b2, FQ(o)); mpq_abs(e2, e2);
    return mkfrac(mpq_cmp(e2, e1) <= 0 ? b2 : b1);
  }
  rt_err("AttributeError", "'Fraction' object has no attribute '%s'", m);
}

/* ------------------------------------------------------------------ operators on instances and fractions */
static const char *const DUN[][2] = {
  ['+'] = {"__add__", "__radd__"}, ['-'] = {"__sub__", "__rsub__"}, ['*'] = {"__mul__", "__rmul__"}, ['/'] = {"__truediv__", "__rtruediv__"},
  ['f'] = {"__floordiv__", "__rfloordiv__"}, ['%'] = {"__mod__", "__rmod__"}, ['p'] = {"__pow__", "__rpow__"},
  ['&'] = {"__and__", "__rand__"}, ['|'] = {"__or__", "__ror__"}, ['^'] = {"__xor__", "__rxor__"}, ['n'] = {"__neg__", NULL}};
V ext_binop(int op, V a, V b) {
  if (a.t == T_FRAC || b.t == T_FRAC) { V r = frac_op(op, a, b); if (r.t != T_NIL) return r; }
  V fn;
  if (op == 'n') { if (find_meth(a, "__neg__", &fn)) return call1(fn, a); rt_err("TypeError", "bad operand type for unary -: '%s'", rt_tname(a)); }
  if (find_meth(a, DUN[op][0], &fn)) return call2(fn, a, b);
  if (find_meth(b, DUN[op][1], &fn)) return call2(fn, b, a);
  const char *sy = op == 'f' ? "//" : op == 'p' ? "**" : (char[]){(char)op, 0};
  rt_err("TypeError", "unsupported operand type(s) for %s: '%s' and '%s'", sy, rt_tname(a), rt_tname(b));
}

/* ------------------------------------------------------------------ copy module */
BI(_copy) {
  (void)self; (void)kw; if (argc != 1) rt_err("TypeError", "copy() takes 1 argument");
  V x = argv[0];
  if (x.t == T_OBJ) { Obj *o = x.p, *n = NEW(Obj); n->cls = o->cls; n->a = AS_DICT(copy_shallow(mkobj(T_DICT, o->a))); return mkobj(T_OBJ, n); }
  if (x.t == T_LIST || x.t == T_DICT || x.t == T_SET || x.t == T_DEQUE) return copy_shallow(x);
  return x;
}
static V deep(V x, Dict *memo) {
  switch (x.t) {
  case T_LIST: case T_TUPLE: case T_DICT: case T_SET: case T_DEQUE: case T_OBJ: break;
  default: return x;
  }
  V key = I((int64_t)(uintptr_t)x.p); int f; V seen = d_lookup(memo, key, &f); if (f) return seen;
  if (x.t == T_LIST || x.t == T_TUPLE) {
    List *l = x.p; V r = x.t == T_LIST ? rt_newlist(l->n) : rt_newtuple(l->n);
    if (x.t == T_LIST) d_set(memo, key, r);
    List *rl = r.p;
    for (int64_t i = 0; i < l->n; i++) { V y = deep(l->d[i], memo); if (x.t == T_LIST) l_push(rl, y); else rl->d[i] = y; }
    return r;
  }
  if (x.t == T_DICT || x.t == T_SET) {
    V r = copy_shallow(x); d_set(memo, key, r); Dict *d = r.p;
    if (x.t == T_DICT) for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) d->e[i].v = deep(d->e[i].v, memo);
    return r;
  }
  if (x.t == T_DEQUE) { V r = copy_shallow(x); d_set(memo, key, r); Deque *q = r.p; for (int64_t i = 0; i < q->n; i++) dq_set(q, i, deep(dq_get(q, i), memo)); return r; }
  Obj *o = x.p, *n = NEW(Obj); n->cls = o->cls; n->a = d_new(); V r = mkobj(T_OBJ, n); d_set(memo, key, r);
  for (int64_t i = 0; i < o->a->used; i++) if (o->a->e[i].k.t != T_DUMMY) d_set(n->a, o->a->e[i].k, deep(o->a->e[i].v, memo));
  return r;
}
BI(_deepcopy) { (void)self; (void)kw; if (argc != 1) rt_err("TypeError", "deepcopy() takes 1 argument"); return deep(argv[0], d_new()); }
