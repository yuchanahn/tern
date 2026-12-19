#include <setjmp.h>
/* Tern native runtime: formatting, sorting, methods and builtins. */
#include "trt_int.h"
#include <wctype.h>
#define PCRE2_CODE_UNIT_WIDTH 32
#include <pcre2.h>
#include <ctype.h>

#define BI(name) V bi_##name(Func *self, int argc, V *argv, KW *kw)
#define ARGN(lo, hi, nm) do { (void)self; if (argc < (lo) || argc > (hi)) argcount(nm, argc, lo, hi); } while (0)
static __attribute__((noreturn)) void argcount(const char *nm, int argc, int lo, int hi) {
  if (lo == hi) rt_err("TypeError", "%s() takes %d argument%s (%d given)", nm, lo, lo == 1 ? "" : "s", argc);
  rt_err("TypeError", "%s() takes %d to %d arguments (%d given)", nm, lo, hi, argc);
}
#define ARG(i, d) (argc > (i) ? argv[i] : (d))

/* ------------------------------------------------------------------ to-string */
static V int_str(V v) {
  char buf[32];
  if (v.t == T_BIG) { char *s = mpz_get_str(NULL, 10, ((Big *)v.p)->z); return s_from_ascii(s, strlen(s)); }
  int n = snprintf(buf, sizeof buf, "%lld", (long long)v.i); return s_from_ascii(buf, n);
}
static V float_str(double x) { char buf[64]; fmt_float(x, buf); return s_from_ascii(buf, strlen(buf)); }
static void repr_into(SB *b, V v);
static void time_repr_into(SB *b, V v);
static void time_str_into(SB *b, V v);
static void repr_str_into(SB *b, Str *s) {
  int hasq = 0, hasdq = 0;
  for (int64_t i = 0; i < s->n; i++) { if (s->d[i] == '\'') hasq = 1; if (s->d[i] == '"') hasdq = 1; }
  uint32_t q = (hasq && !hasdq) ? '"' : '\'';
  sb_putc(b, q);
  for (int64_t i = 0; i < s->n; i++) {
    uint32_t c = s->d[i];
    if (c == q || c == '\\') { sb_putc(b, '\\'); sb_putc(b, c); }
    else if (c == '\n') sb_puts(b, "\\n");
    else if (c == '\r') sb_puts(b, "\\r");
    else if (c == '\t') sb_puts(b, "\\t");
    else if (c < 0x20 || c == 0x7f) { char t[8]; snprintf(t, 8, "\\x%02x", c); sb_puts(b, t); }
    else sb_putc(b, c);
  }
  sb_putc(b, q);
}
static void repr_into(SB *b, V v) {
  switch (v.t) {
  case T_NIL: sb_puts(b, "None"); return;
  case T_BOOL: sb_puts(b, v.i ? "True" : "False"); return;
  case T_INT: case T_BIG: sb_putstr(b, AS_STR(int_str(v))); return;
  case T_FLOAT: { char buf[64]; fmt_float(v.f, buf); sb_puts(b, buf); return; }
  case T_STR: repr_str_into(b, v.p); return;
  case T_LIST: case T_TUPLE: {
    List *l = v.p; sb_putc(b, v.t == T_LIST ? '[' : '(');
    for (int64_t i = 0; i < l->n; i++) { if (i) sb_puts(b, ", "); repr_into(b, l->d[i]); }
    if (v.t == T_TUPLE && l->n == 1) sb_putc(b, ',');
    sb_putc(b, v.t == T_LIST ? ']' : ')'); return;
  }
  case T_DICT: case T_SET: {
    Dict *d = v.p;
    if (v.t == T_SET && !d->n) { sb_puts(b, "set()"); return; }
    sb_putc(b, '{'); int first = 1;
    for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) {
      if (!first) sb_puts(b, ", "); first = 0;
      repr_into(b, d->e[i].k);
      if (v.t == T_DICT) { sb_puts(b, ": "); repr_into(b, d->e[i].v); }
    }
    sb_putc(b, '}'); return;
  }
  case T_DEQUE: sb_puts(b, "deque("); repr_into(b, to_list(v)); sb_putc(b, ')'); return;
  case T_RANGE: { Range *r = v.p; char t[96]; if (r->s == 1) snprintf(t, 96, "range(%lld, %lld)", (long long)r->a, (long long)r->b); else snprintf(t, 96, "range(%lld, %lld, %lld)", (long long)r->a, (long long)r->b, (long long)r->s); sb_puts(b, t); return; }
  case T_FUNC: sb_puts(b, "<function "); sb_puts(b, ((Func *)v.p)->name); sb_putc(b, '>'); return;
  case T_PAT: sb_puts(b, "re.compile("); repr_str_into(b, *(Str **)v.p); sb_putc(b, ')'); return;
  case T_MATCH: sb_puts(b, "<re.Match>"); return;
  case T_DATE: case T_DTIME: case T_TDELTA: time_repr_into(b, v); return;
  case T_OBJ: case T_CLS: sb_putstr(b, AS_STR(obj_repr(v))); return;
  case T_FRAC: sb_putstr(b, AS_STR(frac_repr(v))); return;
  }
  sb_puts(b, "<?>");
}
V rt_repr(V v) { SB b; sb_init(&b); repr_into(&b, v); return sb_done(&b); }

typedef struct { V k; V v; } KV;
static void msort(KV *a, KV *tmp, int64_t n, int desc) {
  if (n < 2) return;
  if (n <= 12) {
    for (int64_t i = 1; i < n; i++) {
      KV x = a[i]; int64_t j = i;
      while (j > 0 && (desc ? rt_lt(a[j - 1].k, x.k) : rt_lt(x.k, a[j - 1].k))) { a[j] = a[j - 1]; j--; }
      a[j] = x;
    }
    return;
  }
  int64_t m = n / 2; msort(a, tmp, m, desc); msort(a + m, tmp, n - m, desc);
  if (!(desc ? rt_lt(a[m - 1].k, a[m].k) : rt_lt(a[m].k, a[m - 1].k))) return;
  memcpy(tmp, a, sizeof(KV) * m);
  int64_t i = 0, j = m, k = 0;
  while (i < m && j < n) {
    if (desc ? rt_lt(tmp[i].k, a[j].k) : rt_lt(a[j].k, tmp[i].k)) a[k++] = a[j++];
    else a[k++] = tmp[i++];
  }
  while (i < m) a[k++] = tmp[i++];
}
void sort_vals(V *xs, int64_t n, V key, int desc) {
  KV *a = ALLOC(sizeof(KV) * (n ? n : 1)), *tmp = ALLOC(sizeof(KV) * (n / 2 + 1));
  for (int64_t i = 0; i < n; i++) { a[i].v = xs[i]; a[i].k = key.t == T_NIL ? xs[i] : call1(key, xs[i]); }
  msort(a, tmp, n, desc);
  for (int64_t i = 0; i < n; i++) xs[i] = a[i].v;
}

static void fmt_into(SB *b, V v, int nested);
static void fmt_set_into(SB *b, Dict *d) {
  int64_t n = d->n, k = 0; V *keys = ALLOC(sizeof(V) * (n ? n : 1)), *vals = ALLOC(sizeof(V) * (n ? n : 1));
  for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) { keys[k] = rt_repr(d->e[i].k); vals[k] = d->e[i].k; k++; }
  KV *a = ALLOC(sizeof(KV) * (n ? n : 1)), *tmp = ALLOC(sizeof(KV) * (n / 2 + 1));
  for (int64_t i = 0; i < n; i++) { a[i].k = keys[i]; a[i].v = vals[i]; }
  msort(a, tmp, n, 0);
  sb_putc(b, '{');
  for (int64_t i = 0; i < n; i++) { if (i) sb_puts(b, ", "); fmt_into(b, a[i].v, 1); }
  sb_putc(b, '}');
}
static void fmt_into(SB *b, V v, int nested) {
  switch (v.t) {
  case T_NIL: sb_puts(b, "nil"); return;
  case T_BOOL: sb_puts(b, v.i ? "true" : "false"); return;
  case T_INT: case T_BIG: sb_putstr(b, AS_STR(int_str(v))); return;
  case T_FLOAT: { char buf[64]; fmt_float(v.f, buf); sb_puts(b, buf); return; }
  case T_STR: sb_putstr(b, v.p); return;
  case T_DEQUE: case T_RANGE: v = to_list(v); /* fallthrough */
  case T_LIST: case T_TUPLE: {
    List *l = v.p;
    if (nested) sb_putc(b, '[');
    for (int64_t i = 0; i < l->n; i++) { if (i) sb_puts(b, nested ? ", " : " "); fmt_into(b, l->d[i], 1); }
    if (nested) sb_putc(b, ']');
    return;
  }
  case T_SET: fmt_set_into(b, v.p); return;
  case T_OBJ: case T_CLS: sb_putstr(b, AS_STR(nested ? obj_repr(v) : obj_str(v))); return;
  case T_FRAC: sb_putstr(b, AS_STR(nested ? frac_repr(v) : frac_str(v))); return;
  case T_DATE: case T_DTIME: case T_TDELTA: time_str_into(b, v); return;
  case T_DICT: {
    Dict *d = v.p; sb_putc(b, '{'); int first = 1;
    for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) {
      if (!first) sb_puts(b, ", "); first = 0;
      fmt_into(b, d->e[i].k, 1); sb_puts(b, ": "); fmt_into(b, d->e[i].v, 1);
    }
    sb_putc(b, '}'); return;
  }
  }
  repr_into(b, v);
}
V fmt_tern(V v, int nested) {
  if (v.t == T_STR) return v;
  if (v.t == T_INT) return int_str(v);
  SB b; sb_init(&b); fmt_into(&b, v, nested); return sb_done(&b);
}
V rt_str(V v) {
  if (v.t == T_STR) return v;
  if (v.t == T_OBJ || v.t == T_CLS) return obj_str(v);
  if (v.t == T_FRAC) return frac_str(v);
  if (v.t == T_INT) return int_str(v);
  return fmt_tern(v, v.t == T_LIST || v.t == T_TUPLE || v.t == T_DEQUE || v.t == T_RANGE);
}
V rt_cat(int n, V *parts) {
  int64_t tot = 0;
  for (int i = 0; i < n; i++) { if (parts[i].t != T_STR) parts[i] = rt_str(parts[i]); tot += AS_STR(parts[i])->n; }
  Str *s = s_new(tot); int64_t k = 0;
  for (int i = 0; i < n; i++) { Str *p = parts[i].p; memcpy(s->d + k, p->d, 4 * p->n); k += p->n; }
  return tot == 1 ? s_char(s->d[0]) : mkobj(T_STR, s);
}

/* ------------------------------------------------------------------ format(v, spec) */
static void group_digits(char *body, char sep, int every) {
  /* body must have room for the added separators */
  char *p = body; while (*p && !(*p >= '0' && *p <= '9') && !(*p >= 'a' && *p <= 'f') && !(*p >= 'A' && *p <= 'F')) p++;
  char *e = p; while (*e && ((*e >= '0' && *e <= '9') || (every == 4 && ((*e >= 'a' && *e <= 'f') || (*e >= 'A' && *e <= 'F'))))) e++;
  int64_t nd = e - p; if (nd <= every) return;
  int64_t ns = (nd - 1) / every, rl = (int64_t)strlen(e);
  memmove(e + ns, e, rl + 1);
  char *w = e + ns - 1; int64_t c = 0;
  for (char *r = e - 1; r >= p; r--) { *w-- = *r; if (++c % every == 0 && r > p) *w-- = sep; }
}
V rt_format(V v, V specv) {
  if (specv.t != T_STR) specv = rt_str(specv);
  Str *sp = specv.p; int64_t n = sp->n, i = 0;
  if (n && v.t == T_FRAC) v = FL(frac_float(v));
  if (n && (v.t == T_OBJ || v.t == T_CLS)) v = rt_str(v);
  if (n == 0) { if (v.t == T_NIL) return rt_cstr("None"); if (v.t == T_BOOL) return rt_cstr(v.i ? "True" : "False"); return rt_str(v); }
  uint32_t fill = ' '; int align = 0, sign = '-', alt = 0, zero = 0, prec = -1, type = 0, grp = 0; int64_t width = -1;
  if (n >= 2 && strchr("<>=^", sp->d[1]) && sp->d[1]) { fill = sp->d[0]; align = sp->d[1]; i = 2; }
  else if (n >= 1 && sp->d[0] < 128 && strchr("<>=^", sp->d[0]) && sp->d[0]) { align = sp->d[0]; i = 1; }
  if (i < n && (sp->d[i] == '+' || sp->d[i] == '-' || sp->d[i] == ' ')) sign = sp->d[i++];
  if (i < n && sp->d[i] == 'z') i++;
  if (i < n && sp->d[i] == '#') { alt = 1; i++; }
  if (i < n && sp->d[i] == '0') { zero = 1; i++; }
  while (i < n && sp->d[i] >= '0' && sp->d[i] <= '9') { width = (width < 0 ? 0 : width) * 10 + sp->d[i] - '0'; i++; }
  if (i < n && (sp->d[i] == ',' || sp->d[i] == '_')) grp = sp->d[i++];
  if (i < n && sp->d[i] == '.') { i++; prec = 0; if (!(i < n && sp->d[i] >= '0' && sp->d[i] <= '9')) rt_err("ValueError", "Format specifier missing precision"); while (i < n && sp->d[i] >= '0' && sp->d[i] <= '9') prec = prec * 10 + sp->d[i++] - '0'; }
  if (i < n) type = sp->d[i++];
  if (i != n) rt_err("ValueError", "Invalid format specifier '%s' for object of type '%s'", s_utf8(sp, NULL), rt_tname(v));
  if (zero && !align) { fill = '0'; align = '='; }
  char pre[8] = ""; char bodybuf[512]; char *body = bodybuf; Str *sbody = NULL;
  if (v.t == T_STR) {
    if (type && type != 's') rt_err("ValueError", "Unknown format code '%c' for object of type 'str'", type);
    if (sign != '-' || align == '=') rt_err("ValueError", "Sign not allowed in string format specifier");
    sbody = v.p; if (prec >= 0 && prec < sbody->n) sbody = AS_STR(rt_str_n(sbody->d, prec));
    if (!align) align = '<';
  } else if (isint(v) && (!type || strchr("dnbxXoc", type)) && type != 0x7f) {
    if (type == 'c') { sbody = AS_STR(s_char((uint32_t)toint64(v, "%c arg"))); if (!align) align = '>'; goto pad; }
    if (prec >= 0) rt_err("ValueError", "Precision not allowed in integer format specifier");
    mpz_t z; mpz_init(z); to_mpz(v, z); int neg = mpz_sgn(z) < 0; mpz_abs(z, z);
    int base = type == 'b' ? 2 : type == 'o' ? 8 : (type == 'x' || type == 'X') ? 16 : 10;
    char *d = mpz_get_str(NULL, base, z); if (type == 'X') for (char *q = d; *q; q++) *q = toupper(*q);
    { size_t L = strlen(d); body = GC_MALLOC_ATOMIC(L + L / 3 + 8); memcpy(body, d, L + 1); }
    if (grp) group_digits(body, grp, base == 10 ? 3 : 4);
    int k = 0; if (neg) pre[k++] = '-'; else if (sign == '+') pre[k++] = '+'; else if (sign == ' ') pre[k++] = ' ';
    if (alt && base != 10) { pre[k++] = '0'; pre[k++] = type == 'X' ? 'X' : type; }
    pre[k] = 0;
  } else if (isnum(v)) {
    double x = tofloat(v); int t = type ? type : 0;
    if (t && !strchr("eEfFgGn%", t)) rt_err("ValueError", "Unknown format code '%c' for object of type 'float'", t);
    int neg = signbit(x) && !isnan(x); double ax = fabs(x);
    if (t == '%') { snprintf(body, sizeof bodybuf, "%.*f%%", prec < 0 ? 6 : prec, ax * 100); }
    else if (t == 0 && prec < 0) { fmt_float(ax, body); }
    else if (t == 0) {
      snprintf(body, sizeof bodybuf, "%.*g", prec == 0 ? 1 : prec, ax);
      if (!strpbrk(body, ".einf")) strcat(body, ".0");
    } else {
      char f[8]; snprintf(f, 8, "%%%s.*%c", alt ? "#" : "", t == 'n' ? 'g' : t);
      snprintf(body, sizeof bodybuf, f, prec < 0 ? 6 : prec, ax);
    }
    if (grp) group_digits(body, grp, 3);
    int k = 0; if (neg) pre[k++] = '-'; else if (sign == '+') pre[k++] = '+'; else if (sign == ' ') pre[k++] = ' ';
    pre[k] = 0;
  } else {
    rt_err("TypeError", "unsupported format string passed to %s.__format__", rt_tname(v));
  }
  if (!sbody) { if (!align) align = '>'; }
pad:;
  SB b; sb_init(&b);
  int64_t plen = strlen(pre), blen = sbody ? sbody->n : (int64_t)strlen(body), tot = plen + blen;
  int64_t padn = width > tot ? width - tot : 0, left = 0, right = 0, mid = 0;
  if (align == '<') right = padn; else if (align == '>') left = padn; else if (align == '^') { left = padn / 2; right = padn - left; } else mid = padn;
  for (int64_t j = 0; j < left; j++) sb_putc(&b, fill);
  sb_puts(&b, pre);
  for (int64_t j = 0; j < mid; j++) sb_putc(&b, fill);
  if (sbody) sb_putstr(&b, sbody); else sb_puts(&b, body);
  for (int64_t j = 0; j < right; j++) sb_putc(&b, fill);
  return sb_done(&b);
}

V copy_shallow(V v) {
  switch (v.t) {
  case T_LIST: case T_TUPLE: return l_copy(v, v.t);
  case T_DICT: case T_SET: {
    Dict *s = v.p, *d = d_new();
    for (int64_t i = 0; i < s->used; i++) if (s->e[i].k.t != T_DUMMY) d_set(d, s->e[i].k, s->e[i].v);
    d->dflt = s->dflt; d->dkind = s->dkind; return mkobj(v.t, d);
  }
  case T_DEQUE: { Deque *s = v.p, *q = dq_new(); for (int64_t i = 0; i < s->n; i++) dq_push(q, dq_get(s, i)); return mkobj(T_DEQUE, q); }
  }
  return v;
}

/* ------------------------------------------------------------------ string helpers */
static V str_split(Str *s, V sepv, int64_t maxs, int right) {
  List *out = l_new(8);
  if (sepv.t == T_NIL) {
    if (!right) {
      int64_t i = 0, n = s->n;
      while (1) {
        while (i < n && s_isspace(s->d[i])) i++;
        if (i >= n) break;
        if (maxs >= 0 && out->n == maxs) { int64_t e = n; while (e > i && s_isspace(s->d[e - 1])) e--; l_push(out, rt_str_n(s->d + i, e - i)); break; }
        int64_t j = i; while (j < n && !s_isspace(s->d[j])) j++;
        l_push(out, rt_str_n(s->d + i, j - i)); i = j;
      }
    } else {
      int64_t i = s->n;
      while (1) {
        while (i > 0 && s_isspace(s->d[i - 1])) i--;
        if (i <= 0) break;
        if (maxs >= 0 && out->n == maxs) { int64_t b = 0; while (b < i && s_isspace(s->d[b])) b++; l_push(out, rt_str_n(s->d + b, i - b)); break; }
        int64_t j = i; while (j > 0 && !s_isspace(s->d[j - 1])) j--;
        l_push(out, rt_str_n(s->d + j, i - j)); i = j;
      }
      for (int64_t a = 0, b = out->n - 1; a < b; a++, b--) { V t = out->d[a]; out->d[a] = out->d[b]; out->d[b] = t; }
    }
    return mkobj(T_LIST, out);
  }
  if (sepv.t != T_STR) rt_err("TypeError", "must be str or None, not %s", rt_tname(sepv));
  Str *sep = sepv.p; if (!sep->n) rt_err("ValueError", "empty separator");
  if (!right) {
    int64_t st = 0;
    for (int64_t i = 0; i + sep->n <= s->n;) {
      if ((maxs < 0 || out->n < maxs) && !memcmp(s->d + i, sep->d, 4 * sep->n)) { l_push(out, rt_str_n(s->d + st, i - st)); i += sep->n; st = i; }
      else i++;
    }
    l_push(out, rt_str_n(s->d + st, s->n - st));
  } else {
    int64_t en = s->n;
    for (int64_t i = s->n - sep->n; i >= 0;) {
      if ((maxs < 0 || out->n < maxs) && !memcmp(s->d + i, sep->d, 4 * sep->n)) { l_push(out, rt_str_n(s->d + i + sep->n, en - i - sep->n)); en = i; i -= sep->n; }
      else i--;
    }
    l_push(out, rt_str_n(s->d, en));
    for (int64_t a = 0, b = out->n - 1; a < b; a++, b--) { V t = out->d[a]; out->d[a] = out->d[b]; out->d[b] = t; }
  }
  return mkobj(T_LIST, out);
}
static int in_chars(uint32_t c, V chars) {
  if (chars.t == T_NIL) return s_isspace(c);
  Str *s = AS_STR(chars); for (int64_t i = 0; i < s->n; i++) if (s->d[i] == c) return 1;
  return 0;
}
static V str_strip(Str *s, V chars, int l, int r) {
  int64_t a = 0, b = s->n;
  if (l) while (a < b && in_chars(s->d[a], chars)) a++;
  if (r) while (b > a && in_chars(s->d[b - 1], chars)) b--;
  if (a == 0 && b == s->n) return mkobj(T_STR, s);
  return rt_str_n(s->d + a, b - a);
}
static int64_t str_find(Str *h, Str *nd, int64_t st, int64_t en, int rev) {
  if (st < 0) { st += h->n; if (st < 0) st = 0; }
  if (en < 0) { en += h->n; if (en < 0) en = 0; } if (en > h->n) en = h->n;
  if (!rev) { for (int64_t i = st; i + nd->n <= en; i++) if (!memcmp(h->d + i, nd->d, 4 * nd->n)) return i; }
  else { for (int64_t i = en - nd->n; i >= st; i--) if (!memcmp(h->d + i, nd->d, 4 * nd->n)) return i; }
  return -1;
}
static int64_t str_count(Str *h, Str *nd) {
  if (!nd->n) return h->n + 1;
  int64_t c = 0; for (int64_t i = 0; i + nd->n <= h->n;) { if (!memcmp(h->d + i, nd->d, 4 * nd->n)) { c++; i += nd->n; } else i++; }
  return c;
}
static V str_replace(Str *s, Str *a, Str *b, int64_t cnt) {
  SB o; sb_init(&o); int64_t done = 0;
  if (!a->n) {
    for (int64_t i = 0; i <= s->n; i++) { if (cnt < 0 || done < cnt) { sb_putstr(&o, b); done++; } if (i < s->n) sb_putc(&o, s->d[i]); }
    return sb_done(&o);
  }
  for (int64_t i = 0; i < s->n;) {
    if ((cnt < 0 || done < cnt) && i + a->n <= s->n && !memcmp(s->d + i, a->d, 4 * a->n)) { sb_putstr(&o, b); i += a->n; done++; }
    else sb_putc(&o, s->d[i++]);
  }
  return sb_done(&o);
}
static int sw_one(Str *s, Str *p, int64_t st, int end) {
  if (p->n > s->n - st) return 0;
  return end ? !memcmp(s->d + s->n - p->n, p->d, 4 * p->n) : !memcmp(s->d + st, p->d, 4 * p->n);
}
static V str_sw2(Str *s, V p, int end, int64_t st) {
  if (st > s->n) return FALSE_;
  if (p.t == T_TUPLE) { List *l = p.p; for (int64_t i = 0; i < l->n; i++) if (sw_one(s, l->d[i].p, st, end)) return TRUE_; return FALSE_; }
  if (p.t != T_STR) rt_err("TypeError", "startswith/endswith first arg must be str or a tuple of str");
  return B(sw_one(s, p.p, st, end));
}
static V str_sw(Str *s, V p, int end) { return str_sw2(s, p, end, 0);
}
static V str_pred(Str *s, int (*f)(uint32_t)) { if (!s->n) return FALSE_; for (int64_t i = 0; i < s->n; i++) if (!f(s->d[i])) return FALSE_; return TRUE_; }
static int p_digit(uint32_t c) { return (c >= '0' && c <= '9') || (c > 127 && iswdigit(c)); }
static int p_alpha(uint32_t c) { return (c < 128) ? ((c | 32) >= 'a' && (c | 32) <= 'z') : iswalpha(c); }
static int p_alnum(uint32_t c) { return p_digit(c) || p_alpha(c); }
static int p_space(uint32_t c) { return s_isspace(c); }
static V str_map(Str *s, int mode) {   /* 0 lower 1 upper 2 swapcase 3 title 4 capitalize */
  Str *r = s_new(s->n); int prev_alpha = 0;
  for (int64_t i = 0; i < s->n; i++) {
    uint32_t c = s->d[i];
    if (mode == 0) c = towlower(c); else if (mode == 1) c = towupper(c);
    else if (mode == 2) c = iswupper(c) ? towlower(c) : towupper(c);
    else if (mode == 3) { c = prev_alpha ? towlower(c) : towupper(c); prev_alpha = p_alpha(s->d[i]); }
    else c = i == 0 ? towupper(c) : towlower(c);
    r->d[i] = c;
  }
  return s->n == 1 ? s_char(r->d[0]) : mkobj(T_STR, r);
}
static int has_case(Str *s, int up) {
  int cased = 0;
  for (int64_t i = 0; i < s->n; i++) { uint32_t c = s->d[i]; if (iswupper(c)) { if (!up) return 0; cased = 1; } else if (iswlower(c)) { if (up) return 0; cased = 1; } }
  return cased;
}
static V str_pad(Str *s, int64_t w, V fillv, int mode) {
  uint32_t f = fillv.t == T_STR ? AS_STR(fillv)->d[0] : ' ';
  if (w <= s->n) return mkobj(T_STR, s);
  int64_t p = w - s->n, l = mode == 0 ? 0 : mode == 1 ? p : (p / 2 + (p & w & 1));
  SB b; sb_init(&b);
  for (int64_t i = 0; i < l; i++) sb_putc(&b, f);
  sb_putstr(&b, s);
  for (int64_t i = 0; i < p - l; i++) sb_putc(&b, f);
  return sb_done(&b);
}

/* ------------------------------------------------------------------ methods */
static const char *MNAMES[] = {
  "split", "rsplit", "strip", "lstrip", "rstrip", "lower", "upper", "isdigit", "isalpha", "isalnum", "isspace", "isascii",
  "isupper", "islower", "isnumeric", "isdecimal", "startswith", "endswith", "find", "rfind", "index", "rindex", "count",
  "replace", "ljust", "rjust", "center", "zfill", "title", "capitalize", "swapcase", "splitlines", "partition", "rpartition",
  "append", "extend", "pop", "insert", "remove", "clear", "copy", "reverse", "get", "keys", "values", "items",
  "setdefault", "update", "popitem", "add", "discard", "union", "intersection", "difference", "symmetric_difference",
  "issubset", "issuperset", "isdisjoint", "appendleft", "popleft", "extendleft", "rotate", "join", "sort", "removeprefix", "removesuffix", "casefold", NULL};
enum { M_split, M_rsplit, M_strip, M_lstrip, M_rstrip, M_lower, M_upper, M_isdigit, M_isalpha, M_isalnum, M_isspace, M_isascii,
  M_isupper, M_islower, M_isnumeric, M_isdecimal, M_startswith, M_endswith, M_find, M_rfind, M_index, M_rindex, M_count,
  M_replace, M_ljust, M_rjust, M_center, M_zfill, M_title, M_capitalize, M_swapcase, M_splitlines, M_partition, M_rpartition,
  M_append, M_extend, M_pop, M_insert, M_remove, M_clear, M_copy, M_reverse, M_get, M_keys, M_values, M_items,
  M_setdefault, M_update, M_popitem, M_add, M_discard, M_union, M_intersection, M_difference, M_symmetric_difference,
  M_issubset, M_issuperset, M_isdisjoint, M_appendleft, M_popleft, M_extendleft, M_rotate, M_join, M_sort, M_removeprefix, M_removesuffix, M_casefold, M_COUNT };
static const char *extra_names[256]; static int n_extra;
int rt_mid(const char *name) {
  for (int i = 0; MNAMES[i]; i++) if (!strcmp(MNAMES[i], name)) return i;
  for (int i = 0; i < n_extra; i++) if (!strcmp(extra_names[i], name)) return M_COUNT + i;
  if (n_extra < 256) extra_names[n_extra++] = name;
  return M_COUNT + n_extra - 1;
}
static const char *mname(int mid) { return mid < M_COUNT ? MNAMES[mid] : extra_names[mid - M_COUNT]; }
static __attribute__((noreturn)) void noattr(V o, int mid) { rt_err("AttributeError", "'%s' object has no attribute '%s'", rt_tname(o), mname(mid)); }
#define MARGS(lo, hi) do { if (argc < (lo) || argc > (hi)) rt_err("TypeError", "%s() takes %d to %d arguments (%d given)", mname(mid), lo, hi, argc); } while (0)
static int64_t i64(V v) { return toint64(v, "argument"); }
V bi_sort(Func *self, int argc, V *argv, KW *kw);
V bi_join(Func *self, int argc, V *argv, KW *kw);
V bi_count(Func *self, int argc, V *argv, KW *kw);

static V meth_str(Str *s, V o, int mid, int argc, V *argv, KW *kw) {
  switch (mid) {
  case M_split: case M_rsplit: MARGS(0, 2); return str_split(s, kwget(kw, "sep", ARG(0, NIL)), i64(kwget(kw, "maxsplit", ARG(1, I(-1)))), mid == M_rsplit);
  case M_strip: MARGS(0, 1); return str_strip(s, ARG(0, NIL), 1, 1);
  case M_lstrip: MARGS(0, 1); return str_strip(s, ARG(0, NIL), 1, 0);
  case M_rstrip: MARGS(0, 1); return str_strip(s, ARG(0, NIL), 0, 1);
  case M_lower: return str_map(s, 0);
  case M_upper: return str_map(s, 1);
  case M_swapcase: return str_map(s, 2);
  case M_title: return str_map(s, 3);
  case M_capitalize: return str_map(s, 4);
  case M_isdigit: case M_isnumeric: case M_isdecimal: return str_pred(s, p_digit);
  case M_isalpha: return str_pred(s, p_alpha);
  case M_isalnum: return str_pred(s, p_alnum);
  case M_isspace: return str_pred(s, p_space);
  case M_isascii: for (int64_t i = 0; i < s->n; i++) if (s->d[i] > 127) return FALSE_; return TRUE_;
  case M_isupper: return B(has_case(s, 1));
  case M_islower: return B(has_case(s, 0));
  case M_startswith: MARGS(1, 3); if (argc == 2) { int64_t st = i64(argv[1]); if (st < 0) { st += s->n; if (st < 0) st = 0; } return str_sw2(s, argv[0], 0, st); }
    { Str *t = s; if (argc > 1) t = AS_STR(rt_slice(o, argv[1], ARG(2, NIL), NIL)); return str_sw(t, argv[0], 0); }
  case M_endswith: MARGS(1, 3); if (argc > 1) return str_sw(AS_STR(rt_slice(o, argv[1], ARG(2, NIL), NIL)), argv[0], 1); return str_sw(s, argv[0], 1);
  case M_casefold: return str_map(s, 0);
  case M_removeprefix: case M_removesuffix: {
    MARGS(1, 1); if (argv[0].t != T_STR) rt_err("TypeError", "must be str, not %s", rt_tname(argv[0]));
    Str *p = argv[0].p; int end = mid == M_removesuffix;
    if (p->n == 0 || !rt_truthy(str_sw(s, argv[0], end))) return o;
    return end ? rt_str_n(s->d, s->n - p->n) : rt_str_n(s->d + p->n, s->n - p->n);
  }
  case M_find: case M_rfind: case M_index: case M_rindex: {
    MARGS(1, 3); if (argv[0].t != T_STR) rt_err("TypeError", "must be str, not %s", rt_tname(argv[0]));
    int64_t r = str_find(s, argv[0].p, argc > 1 ? i64(argv[1]) : 0, argc > 2 ? i64(argv[2]) : s->n, mid == M_rfind || mid == M_rindex);
    if (r < 0 && (mid == M_index || mid == M_rindex)) rt_err("ValueError", "substring not found");
    return I(r);
  }
  case M_count: {
    MARGS(1, 3); if (argv[0].t != T_STR) rt_err("TypeError", "must be str, not %s", rt_tname(argv[0]));
    if (argc == 1) return I(str_count(s, argv[0].p));
    return I(str_count(AS_STR(rt_slice(o, argv[1], argc > 2 ? argv[2] : NIL, NIL)), argv[0].p));
  }
  case M_replace: MARGS(2, 3); if (argv[0].t != T_STR || argv[1].t != T_STR) rt_err("TypeError", "replace() arguments must be str"); return str_replace(s, argv[0].p, argv[1].p, argc > 2 ? i64(argv[2]) : -1);
  case M_ljust: MARGS(1, 2); return str_pad(s, i64(argv[0]), ARG(1, NIL), 0);
  case M_rjust: MARGS(1, 2); return str_pad(s, i64(argv[0]), ARG(1, NIL), 1);
  case M_center: MARGS(1, 2); return str_pad(s, i64(argv[0]), ARG(1, NIL), 2);
  case M_zfill: {
    MARGS(1, 1); int64_t w = i64(argv[0]); if (w <= s->n) return o;
    SB b; sb_init(&b); int64_t st = 0;
    if (s->n && (s->d[0] == '-' || s->d[0] == '+')) { sb_putc(&b, s->d[0]); st = 1; }
    for (int64_t i = 0; i < w - s->n; i++) sb_putc(&b, '0');
    for (int64_t i = st; i < s->n; i++) sb_putc(&b, s->d[i]);
    return sb_done(&b);
  }
  case M_splitlines: {
    List *out = l_new(8); int64_t st = 0;
    for (int64_t i = 0; i < s->n; i++) {
      uint32_t c = s->d[i];
      if (c == '\n' || c == '\r' || c == 0x0b || c == 0x0c || c == 0x1c || c == 0x1d || c == 0x1e || c == 0x85 || c == 0x2028 || c == 0x2029) {
        l_push(out, rt_str_n(s->d + st, i - st));
        if (c == '\r' && i + 1 < s->n && s->d[i + 1] == '\n') i++;
        st = i + 1;
      }
    }
    if (st < s->n) l_push(out, rt_str_n(s->d + st, s->n - st));
    return mkobj(T_LIST, out);
  }
  case M_partition: case M_rpartition: {
    MARGS(1, 1); Str *sep = argv[0].p; int64_t r = str_find(s, sep, 0, s->n, mid == M_rpartition);
    if (r < 0) return mid == M_partition ? rt_tuple_n(3, ARGS(o, rt_str_n(NULL, 0), rt_str_n(NULL, 0))) : rt_tuple_n(3, ARGS(rt_str_n(NULL, 0), rt_str_n(NULL, 0), o));
    return rt_tuple_n(3, ARGS(rt_str_n(s->d, r), argv[0], rt_str_n(s->d + r + sep->n, s->n - r - sep->n)));
  }
  case M_join: { V a[2] = {o, ARG(0, NIL)}; return bi_join(NULL, 2, a, NULL); }
  }
  if (mid >= M_COUNT && !strcmp(mname(mid), "args")) return rt_tuple_n(1, ARGS(o)); /* a caught built-in error is its message */
  if (mid >= M_COUNT && (!strcmp(mname(mid), "encode") || !strcmp(mname(mid), "decode"))) return o; /* str is text; bytes are not modelled */
  noattr(o, mid);
}
static void list_reverse(List *l) { for (int64_t a = 0, b = l->n - 1; a < b; a++, b--) { V t = l->d[a]; l->d[a] = l->d[b]; l->d[b] = t; } }
static V meth_list(V o, int mid, int argc, V *argv, KW *kw) {
  List *l = o.p; int tuple = o.t == T_TUPLE;
  switch (mid) {
  case M_index: {
    MARGS(1, 3); int64_t st = argc > 1 ? i64(argv[1]) : 0, en = argc > 2 ? i64(argv[2]) : l->n;
    if (st < 0) st += l->n; if (en < 0) en += l->n; if (en > l->n) en = l->n;
    for (int64_t i = st < 0 ? 0 : st; i < en; i++) if (rt_eq(l->d[i], argv[0])) return I(i);
    rt_err("ValueError", "%s is not in list", s_utf8(AS_STR(rt_repr(argv[0])), NULL));
  }
  case M_count: { MARGS(1, 1); int64_t c = 0; for (int64_t i = 0; i < l->n; i++) c += rt_eq(l->d[i], argv[0]); return I(c); }
  }
  if (tuple) noattr(o, mid);
  switch (mid) {
  case M_append: MARGS(1, 1); l_push(l, argv[0]); return NIL;
  case M_extend: MARGS(1, 1); rt_iadd(o, argv[0]); return NIL;
  case M_pop: {
    MARGS(0, 1); if (!l->n) rt_err("IndexError", "pop from empty list");
    int64_t i = argc ? i64(argv[0]) : -1; if (i < 0) i += l->n;
    if (i < 0 || i >= l->n) rt_err("IndexError", "pop index out of range");
    V x = l->d[i]; memmove(l->d + i, l->d + i + 1, sizeof(V) * (l->n - i - 1)); l->n--; return x;
  }
  case M_insert: {
    MARGS(2, 2); int64_t i = i64(argv[0]); if (i < 0) { i += l->n; if (i < 0) i = 0; } if (i > l->n) i = l->n;
    l_push(l, NIL); memmove(l->d + i + 1, l->d + i, sizeof(V) * (l->n - 1 - i)); l->d[i] = argv[1]; return NIL;
  }
  case M_remove:
    MARGS(1, 1);
    for (int64_t i = 0; i < l->n; i++) if (rt_eq(l->d[i], argv[0])) { memmove(l->d + i, l->d + i + 1, sizeof(V) * (l->n - i - 1)); l->n--; return NIL; }
    rt_err("ValueError", "list.remove(x): x not in list");
  case M_clear: l->n = 0; return NIL;
  case M_copy: return l_copy(o, T_LIST);
  case M_reverse: list_reverse(l); return NIL;
  case M_sort: MARGS(0, 0); if (o.t != T_LIST) break; sort_vals(l->d, l->n, kwget(kw, "key", NIL), rt_truthy(kwget(kw, "reverse", FALSE_))); return NIL;
  }
  noattr(o, mid);
}
static V meth_dict(V o, int mid, int argc, V *argv, KW *kw) {
  Dict *d = o.p; int f;
  if (o.t == T_DICT) switch (mid) {
  case M_get: { MARGS(1, 2); V v = d_lookup(d, argv[0], &f); return f ? v : ARG(1, NIL); }
  case M_keys: case M_values: case M_items: {
    List *l = l_new(d->n);
    for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY)
      l_push(l, mid == M_keys ? d->e[i].k : mid == M_values ? d->e[i].v : rt_tuple_n(2, ARGS(d->e[i].k, d->e[i].v)));
    return mkobj(T_LIST, l);
  }
  case M_pop: {
    MARGS(1, 2); V v; if (d_del(d, argv[0], &v)) return v;
    if (argc > 1) return argv[1];
    rt_err("KeyError", "%s", s_utf8(AS_STR(rt_repr(argv[0])), NULL));
  }
  case M_setdefault: { MARGS(1, 2); V v = d_lookup(d, argv[0], &f); if (f) return v; d_set(d, argv[0], ARG(1, NIL)); return ARG(1, NIL); }
  case M_update: {
    MARGS(0, 1);
    if (argc) {
      if (argv[0].t == T_DICT) { Dict *s = argv[0].p; for (int64_t i = 0; i < s->used; i++) if (s->e[i].k.t != T_DUMMY) d_set(d, s->e[i].k, s->e[i].v); }
      else { It it; V x, kv[2]; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) { rt_unpack(x, 2, kv); d_set(d, kv[0], kv[1]); } }
    }
    if (kw) for (int i = 0; i < kw->n; i++) d_set(d, rt_cstr(kw->names[i]), kw->vals[i]);
    return NIL;
  }
  case M_popitem: {
    if (!rt_truthy(kwget(kw, "last", ARG(0, TRUE_))))
      for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) { V k = d->e[i].k, v = d->e[i].v; d_del(d, k, NULL); return rt_tuple_n(2, ARGS(k, v)); }
    for (int64_t i = d->used - 1; i >= 0; i--) if (d->e[i].k.t != T_DUMMY) { V k = d->e[i].k, v = d->e[i].v; d_del(d, k, NULL); return rt_tuple_n(2, ARGS(k, v)); }
    rt_err("KeyError", "popitem(): dictionary is empty");
  }
  case M_clear: { Dict *n = d_new(); n->dflt = d->dflt; n->dkind = d->dkind; *d = *n; return NIL; }
  case M_copy: return copy_shallow(o);
  }
  else switch (mid) {
  case M_add: MARGS(1, 1); d_set(d, argv[0], NIL); return NIL;
  case M_remove: MARGS(1, 1); if (!d_del(d, argv[0], NULL)) rt_err("KeyError", "%s", s_utf8(AS_STR(rt_repr(argv[0])), NULL)); return NIL;
  case M_discard: MARGS(1, 1); d_del(d, argv[0], NULL); return NIL;
  case M_pop: for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) { V k = d->e[i].k; d_del(d, k, NULL); return k; } rt_err("KeyError", "pop from an empty set");
  case M_update: for (int a = 0; a < argc; a++) { It it; V x; rt_iter(&it, argv[a]); while (rt_next(&it, &x)) d_set(d, x, NIL); } return NIL;
  case M_union: case M_intersection: case M_difference: case M_symmetric_difference: {
    V r = o;
    for (int a = 0; a < argc; a++) {
      V other = argv[a]; if (other.t != T_SET) { V s = rt_newset(); It it; V x; rt_iter(&it, other); while (rt_next(&it, &x)) d_set(s.p, x, NIL); other = s; }
      r = mid == M_union ? rt_bor(r, other) : mid == M_intersection ? rt_band(r, other) : mid == M_difference ? rt_sub(r, other) : rt_bxor(r, other);
    }
    return r.p == o.p ? copy_shallow(o) : r;
  }
  case M_issubset: case M_issuperset: case M_isdisjoint: {
    MARGS(1, 1); V other = argv[0]; if (other.t != T_SET) { V s = rt_newset(); It it; V x; rt_iter(&it, other); while (rt_next(&it, &x)) d_set(s.p, x, NIL); other = s; }
    Dict *a = mid == M_issuperset ? other.p : d, *b = mid == M_issuperset ? d : other.p;
    for (int64_t i = 0; i < a->used; i++) if (a->e[i].k.t != T_DUMMY) { d_lookup(b, a->e[i].k, &f); if (mid == M_isdisjoint ? f : !f) return FALSE_; }
    return TRUE_;
  }
  case M_clear: { Dict *n = d_new(); *d = *n; return NIL; }
  case M_copy: return copy_shallow(o);
  }
  if (o.t == T_DICT && !strcmp(mname(mid), "move_to_end")) {  /* OrderedDict */
    MARGS(1, 2); V k = argv[0], v; if (!d_del(d, k, &v)) rt_err("KeyError", "%s", s_utf8(AS_STR(rt_repr(k)), NULL));
    if (rt_truthy(kwget(kw, "last", ARG(1, TRUE_)))) { d_set(d, k, v); return NIL; }
    Dict *n = d_new(); n->dflt = d->dflt; n->dkind = d->dkind; d_set(n, k, v);
    for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) d_set(n, d->e[i].k, d->e[i].v);
    *d = *n; return NIL;
  }
  noattr(o, mid);
}
static V meth_deque(V o, int mid, int argc, V *argv, KW *kw) {
  Deque *q = o.p; (void)kw;
  switch (mid) {
  case M_append: MARGS(1, 1); dq_push(q, argv[0]); return NIL;
  case M_appendleft: MARGS(1, 1); dq_pushleft(q, argv[0]); return NIL;
  case M_pop: return dq_pop(q);
  case M_popleft: return dq_popleft(q);
  case M_extend: { MARGS(1, 1); It it; V x; V src = to_list(argv[0]); rt_iter(&it, src); while (rt_next(&it, &x)) dq_push(q, x); return NIL; }
  case M_extendleft: { MARGS(1, 1); It it; V x; V src = to_list(argv[0]); rt_iter(&it, src); while (rt_next(&it, &x)) dq_pushleft(q, x); return NIL; }
  case M_clear: q->n = 0; q->head = 0; return NIL;
  case M_copy: return copy_shallow(o);
  case M_rotate: { int64_t k = argc ? i64(argv[0]) : 1; if (!q->n) return NIL; k %= q->n; if (k < 0) k += q->n; while (k--) dq_pushleft(q, dq_pop(q)); return NIL; }
  case M_remove: for (int64_t i = 0; i < q->n; i++) if (rt_eq(dq_get(q, i), argv[0])) { for (int64_t j = i; j + 1 < q->n; j++) dq_set(q, j, dq_get(q, j + 1)); q->n--; return NIL; } rt_err("ValueError", "deque.remove(x): x not in deque");
  case M_index: for (int64_t i = 0; i < q->n; i++) if (rt_eq(dq_get(q, i), argv[0])) return I(i); rt_err("ValueError", "x is not in deque");
  case M_count: { int64_t c = 0; for (int64_t i = 0; i < q->n; i++) c += rt_eq(dq_get(q, i), argv[0]); return I(c); }
  case M_reverse: { for (int64_t a = 0, b = q->n - 1; a < b; a++, b--) { V t = dq_get(q, a); dq_set(q, a, dq_get(q, b)); dq_set(q, b, t); } return NIL; }
  }
  noattr(o, mid);
}
static V meth_pat(V o, int mid, int argc, V *argv, KW *kw);
static V meth_time(V o, int mid, int argc, V *argv, KW *kw);
static Str *pat_of(V v, const char *who);
#define PATV(v) ((V){.t = T_STR, .p = pat_of((v), "re")})
static V meth_match(V o, int mid, int argc, V *argv, KW *kw);
V rt_meth(V o, int mid, int argc, V *argv, KW *kw) {
  switch (o.t) {
  case T_STR: return meth_str(o.p, o, mid, argc, argv, kw);
  case T_LIST: case T_TUPLE: return meth_list(o, mid, argc, argv, kw);
  case T_DICT: case T_SET: return meth_dict(o, mid, argc, argv, kw);
  case T_DEQUE: return meth_deque(o, mid, argc, argv, kw);
  case T_PAT: return meth_pat(o, mid, argc, argv, kw);
  case T_DATE: case T_DTIME: case T_TDELTA: return meth_time(o, mid, argc, argv, kw);
  case T_MATCH: return meth_match(o, mid, argc, argv, kw);
  case T_OBJ: case T_CLS: return rt_callattr(o, rt_cstr(mname(mid)), argc, argv, kw);
  case T_FRAC: return frac_meth(o, mname(mid), argc, argv);
  case T_INT: case T_BOOL: case T_BIG:
    if (!strcmp(mname(mid), "bit_length")) { mpz_t z; mpz_init(z); to_mpz(o, z); return I(mpz_sgn(z) ? (int64_t)mpz_sizeinbase(z, 2) : 0); }
    if (!strcmp(mname(mid), "bit_count")) { mpz_t z; mpz_init(z); to_mpz(o, z); mpz_abs(z, z); return I((int64_t)mpz_popcount(z)); }
    break;
  case T_FLOAT:
    if (!strcmp(mname(mid), "is_integer")) return B(o.f == floor(o.f));
    break;
  case T_FUNC:  /* threading.Thread(target=f): start() runs f, join() does nothing */
    if (!strcmp(mname(mid), "start")) { rt_call(o, 0, NULL, NULL); return NIL; }
    if (!strcmp(mname(mid), "join") || !strcmp(mname(mid), "daemon")) return NIL;
    if (!strcmp(mname(mid), "__name__")) { const char *n = ((Func *)o.p)->name; return rt_cstr(!strcmp(n, "dd") ? "defaultdict" : n); }
    break;
  }
  noattr(o, mid);
}

/* ------------------------------------------------------------------ builtins */
static int is_rows(V v) {
  if (v.t != T_LIST && v.t != T_TUPLE && v.t != T_DEQUE) return 0;
  if (v.t == T_DEQUE) v = to_list(v);
  List *l = v.p; if (!l->n) return 0;
  for (int64_t i = 0; i < l->n; i++) if (!isseq(l->d[i])) return 0;
  return 1;
}
BI(print) {
  V sep = kwget(kw, "sep", NIL), end = kwget(kw, "end", NIL);
  for (int i = 0; i < argc; i++) {
    if (i) { if (sep.t == T_STR) out_str(sep.p); else out_write(" ", 1); }
    V a = argv[i];
    if (is_rows(a)) {
      if (a.t == T_DEQUE) a = to_list(a);
      List *l = a.p;
      for (int64_t j = 0; j < l->n; j++) { if (j) out_write("\n", 1); out_str(AS_STR(fmt_tern(l->d[j], 0))); }
    } else out_str(AS_STR(fmt_tern(a, 0)));
  }
  if (end.t == T_STR) out_str(end.p); else out_write("\n", 1);
  return NIL;
}
BI(str) { ARGN(0, 1, "str"); return argc ? rt_str(argv[0]) : rt_str_n(NULL, 0); }
BI(repr) { ARGN(1, 1, "repr"); return rt_repr(argv[0]); }
BI(len) { ARGN(1, 1, "len"); return I(rt_len(argv[0])); }
BI(int) {
  ARGN(0, 2, "int"); V x = ARG(0, I(0)); V basev = kwget(kw, "base", ARG(1, NIL));
  if (basev.t != T_NIL) { if (x.t != T_STR) rt_err("TypeError", "int() can't convert non-string with explicit base"); return int_from_str(x.p, (int)i64(basev)); }
  switch (x.t) {
  case T_INT: case T_BIG: return x;
  case T_BOOL: return I(x.i);
  case T_FRAC: return frac_trunc(x);
  case T_FLOAT: {
    if (isnan(x.f)) rt_err("ValueError", "cannot convert float NaN to integer");
    if (isinf(x.f)) rt_err("OverflowError", "cannot convert float infinity to integer");
    if (fabs(x.f) < 9e18) return I((int64_t)x.f);
    mpz_t z; mpz_init(z); mpz_set_d(z, x.f); return big_norm(z);
  }
  case T_STR: return int_from_str(x.p, 10);
  }
  rt_err("TypeError", "int() argument must be a string or a number, not '%s'", rt_tname(x));
}
static double parse_float_x(Str *s, int *ok) {
  char *u = s_utf8(s, NULL); char *p = u; while (*p && isspace((unsigned char)*p)) p++;
  char *e = p + strlen(p); while (e > p && isspace((unsigned char)e[-1])) *--e = 0;
  char clean[512]; int k = 0; for (char *q = p; *q && k < 500; q++) if (*q != '_') clean[k++] = *q; clean[k] = 0;
  char *end; double d = strtod(clean, &end);
  if (!*clean || *end || (clean[0] == '0' && (clean[1] | 32) == 'x')) {
    if (ok) { *ok = 0; return 0; }
    rt_err("ValueError", "could not convert string to float: '%s'", u);
  }
  if (ok) *ok = 1;
  return d;
}
static double parse_float(Str *s) { return parse_float_x(s, NULL); }
BI(float) {
  ARGN(0, 1, "float"); V x = ARG(0, I(0));
  if (x.t == T_STR) return FL(parse_float(x.p));
  return FL(tofloat(x));
}
BI(bool) { ARGN(0, 1, "bool"); return B(argc && rt_truthy(argv[0])); }
BI(list) { ARGN(0, 1, "list"); return argc ? to_list(argv[0]) : rt_newlist(0); }
BI(tuple) { ARGN(0, 1, "tuple"); V r = argc ? to_list(argv[0]) : rt_newlist(0); r.t = T_TUPLE; return r; }
BI(set) { ARGN(0, 1, "set"); V s = rt_newset(); if (argc) { It it; V x; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) d_set(s.p, x, NIL); } return s; }
BI(dict) {
  ARGN(0, 1, "dict"); V d = rt_newdict();
  if (argc) {
    if (argv[0].t == T_DICT) { V c = copy_shallow(argv[0]); AS_DICT(c)->dkind = 0; return c; }
    It it; V x, kv[2]; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) { rt_unpack(x, 2, kv); d_set(d.p, kv[0], kv[1]); }
  }
  if (kw) for (int i = 0; i < kw->n; i++) d_set(d.p, rt_cstr(kw->names[i]), kw->vals[i]);
  return d;
}
BI(sorted) {
  ARGN(1, 1, "sorted"); V l = to_list(argv[0]);
  sort_vals(AS_LIST(l)->d, AS_LIST(l)->n, kwget(kw, "key", NIL), rt_truthy(kwget(kw, "reverse", FALSE_)));
  return l;
}
BI(reversed) { ARGN(1, 1, "reversed"); V l = to_list(argv[0]); list_reverse(l.p); return l; }
BI(enumerate) {
  ARGN(1, 2, "enumerate"); int64_t st = i64(kwget(kw, "start", ARG(1, I(0))));
  V src = to_list(argv[0]); List *s = src.p, *r = l_new(s->n);
  for (int64_t i = 0; i < s->n; i++) l_push(r, rt_tuple_n(2, ARGS(I(st + i), s->d[i])));
  return mkobj(T_LIST, r);
}
BI(enum) { return bi_enumerate(self, argc, argv, kw); }
BI(zip) {
  (void)self; (void)kw; if (!argc) return rt_newlist(0);
  V *ls = ALLOC(sizeof(V) * argc); int64_t m = INT64_MAX;
  for (int i = 0; i < argc; i++) { ls[i] = isseq(argv[i]) ? argv[i] : to_list(argv[i]); if (AS_LIST(ls[i])->n < m) m = AS_LIST(ls[i])->n; }
  List *r = l_new(m);
  for (int64_t j = 0; j < m; j++) { V t = rt_newtuple(argc); for (int i = 0; i < argc; i++) AS_LIST(t)->d[i] = AS_LIST(ls[i])->d[j]; l_push(r, t); }
  return mkobj(T_LIST, r);
}
BI(range) {
  ARGN(1, 3, "range"); Range *r = NEW(Range);
  if (argc == 1) { r->a = 0; r->b = i64(argv[0]); r->s = 1; }
  else { r->a = i64(argv[0]); r->b = i64(argv[1]); r->s = argc > 2 ? i64(argv[2]) : 1; }
  if (!r->s) rt_err("ValueError", "range() arg 3 must not be zero");
  return mkobj(T_RANGE, r);
}
BI(ord) { ARGN(1, 1, "ord"); if (argv[0].t != T_STR || AS_STR(argv[0])->n != 1) rt_err("TypeError", "ord() expected a character"); return I(AS_STR(argv[0])->d[0]); }
BI(chr) { ARGN(1, 1, "chr"); int64_t c = i64(argv[0]); if (c < 0 || c > 0x10ffff) rt_err("ValueError", "chr() arg not in range(0x110000)"); return s_char((uint32_t)c); }
static V radix(V x, int base, const char *pfx) {
  mpz_t z; mpz_init(z); to_mpz(x, z); int neg = mpz_sgn(z) < 0; mpz_abs(z, z);
  char *d = mpz_get_str(NULL, base, z); SB b; sb_init(&b); if (neg) sb_putc(&b, '-'); sb_puts(&b, pfx); sb_puts(&b, d); return sb_done(&b);
}
BI(bin) { ARGN(1, 1, "bin"); return radix(argv[0], 2, "0b"); }
BI(hex) { ARGN(1, 1, "hex"); return radix(argv[0], 16, "0x"); }
BI(oct) { ARGN(1, 1, "oct"); return radix(argv[0], 8, "0o"); }
BI(pow) {
  ARGN(2, 3, "pow");
  if (argc == 2) return rt_pow(argv[0], argv[1]);
  if (!isint(argv[0]) || !isint(argv[1]) || !isint(argv[2])) rt_err("TypeError", "pow() 3rd argument not allowed unless all arguments are integers");
  mpz_t a, b, m, r; mpz_init(a); mpz_init(b); mpz_init(m); mpz_init(r); to_mpz(argv[0], a); to_mpz(argv[1], b); to_mpz(argv[2], m);
  if (!mpz_sgn(m)) rt_err("ValueError", "pow() 3rd argument cannot be 0");
  mpz_t am; mpz_init(am); mpz_abs(am, m);
  if (mpz_sgn(b) < 0) { if (!mpz_invert(a, a, am)) rt_err("ValueError", "base is not invertible for the given modulus"); mpz_neg(b, b); }
  mpz_powm(r, a, b, am);
  if (mpz_sgn(m) < 0 && mpz_sgn(r)) mpz_add(r, r, m);
  return big_norm(r);
}
BI(divmod) { ARGN(2, 2, "divmod"); return rt_tuple_n(2, ARGS(rt_floordiv(argv[0], argv[1]), rt_mod(argv[0], argv[1]))); }
BI(abs) {
  ARGN(1, 1, "abs"); V x = argv[0];
  if (x.t == T_FRAC) return frac_abs(x);
  if (x.t == T_OBJ) return rt_callattr(x, rt_cstr("__abs__"), 0, NULL, NULL);
  if (x.t == T_FLOAT) return FL(fabs(x.f));
  if (x.t == T_BOOL) return I(x.i);
  if (x.t == T_INT && x.i != INT64_MIN) return I(x.i < 0 ? -x.i : x.i);
  if (isint(x)) { mpz_t z; mpz_init(z); to_mpz(x, z); mpz_abs(z, z); return big_norm(z); }
  rt_err("TypeError", "bad operand type for abs(): '%s'", rt_tname(x));
}
BI(round) {
  ARGN(1, 2, "round"); V x = argv[0]; V nd = kwget(kw, "ndigits", ARG(1, NIL));
  if (x.t == T_FRAC) return frac_round(x, nd);
  if (isint(x)) {
    if (nd.t == T_NIL || i64(nd) >= 0) return x.t == T_BOOL ? I(x.i) : x;
    mpz_t z, p, q, r; mpz_init(z); mpz_init(p); mpz_init(q); mpz_init(r); to_mpz(x, z); mpz_ui_pow_ui(p, 10, -i64(nd));
    mpz_fdiv_qr(q, r, z, p); mpz_mul_2exp(r, r, 1); int c = mpz_cmp(r, p);
    if (c > 0 || (c == 0 && mpz_odd_p(q))) mpz_add_ui(q, q, 1);
    mpz_mul(q, q, p); return big_norm(q);
  }
  double f = tofloat(x);
  if (nd.t == T_NIL) {
    if (isnan(f)) rt_err("ValueError", "cannot convert float NaN to integer");
    if (isinf(f)) rt_err("OverflowError", "cannot convert float infinity to integer");
    double r = nearbyint(f);
    if (fabs(r) < 9e18) return I((int64_t)r);
    mpz_t z; mpz_init(z); mpz_set_d(z, r); return big_norm(z);
  }
  int64_t n = i64(nd);
  if (isnan(f) || isinf(f) || n > 300) return FL(f);
  if (n >= 0) { char buf[400]; snprintf(buf, sizeof buf, "%.*f", (int)n, f); return FL(strtod(buf, NULL)); }
  double p = pow(10.0, (double)-n); double y = nearbyint(f / p) * p; return FL(y);
}
BI(sum) {
  ARGN(1, 2, "sum"); V acc = kwget(kw, "start", ARG(1, I(0)));
  It it; V x; rt_iter(&it, argv[0]);
  int fmode = 0; double fs = 0, c = 0;
  while (rt_next(&it, &x)) {
    if (!fmode && acc.t == T_FLOAT && (x.t == T_FLOAT || x.t == T_INT || x.t == T_BOOL)) { fmode = 1; fs = acc.f; c = 0; }
    if (fmode) {
      if (x.t == T_FLOAT || x.t == T_INT || x.t == T_BOOL) {
        double v = x.t == T_FLOAT ? x.f : (double)x.i, t = fs + v;
        if (fabs(fs) >= fabs(v)) c += (fs - t) + v; else c += (v - t) + fs;
        fs = t; continue;
      }
      acc = FL(c && isfinite(c) ? fs + c : fs); fmode = 0;
    }
    acc = rt_add(acc, x);
    if (acc.t == T_FLOAT) { fmode = 1; fs = acc.f; c = 0; }
  }
  if (fmode) return FL(c && isfinite(c) ? fs + c : fs);
  return acc;
}
static V minmax(int argc, V *argv, KW *kw, int ismax, const char *nm) {
  V key = kwget(kw, "key", NIL); V dflt = kwget(kw, "default", (V){.t = T_DUMMY});
  V src = argc == 1 ? argv[0] : rt_list_n(argc, argv);
  if (!argc) rt_err("TypeError", "%s expected at least 1 argument, got 0", nm);
  It it; V x, best = NIL, bk = NIL; int have = 0; rt_iter(&it, src);
  while (rt_next(&it, &x)) {
    V k = key.t == T_NIL ? x : call1(key, x);
    if (!have || (ismax ? rt_lt(bk, k) : rt_lt(k, bk))) { best = x; bk = k; have = 1; }
  }
  if (!have) { if (dflt.t != T_DUMMY) return dflt; rt_err("ValueError", "%s() iterable argument is empty", nm); }
  return best;
}
BI(max) { (void)self; return minmax(argc, argv, kw, 1, "max"); }
BI(min) { (void)self; return minmax(argc, argv, kw, 0, "min"); }
BI(any) { ARGN(1, 2, "any"); It it; V x; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) if (rt_truthy(argc > 1 ? call1(argv[1], x) : x)) return TRUE_; return FALSE_; }
BI(all) { ARGN(1, 2, "all"); It it; V x; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) if (!rt_truthy(argc > 1 ? call1(argv[1], x) : x)) return FALSE_; return TRUE_; }
BI(hash) { ARGN(1, 1, "hash"); return I((int64_t)(rt_hash(argv[0]) >> 2)); }

/* ---- Tern input */
BI(ints) {
  ARGN(1, 1, "ints"); if (argv[0].t != T_STR) rt_err("TypeError", "ints() needs a string");
  Str *s = argv[0].p; List *r = l_new(16); int64_t n = s->n;
  for (int64_t i = 0; i < n;) {
    int64_t st = -1;
    /* '-' is a sign only when it does not follow a letter or digit: "2020-01-05" -> 2020 1 5, "x=-3" -> -3 */
    if (s->d[i] == '-' && i + 1 < n && s->d[i + 1] >= '0' && s->d[i + 1] <= '9' && !(i > 0 && (iswalnum(s->d[i - 1]) || s->d[i - 1] == '_'))) st = i;
    else if (s->d[i] >= '0' && s->d[i] <= '9') st = i;
    if (st < 0) { i++; continue; }
    int64_t j = st + 1; while (j < n && s->d[j] >= '0' && s->d[j] <= '9') j++;
    int neg = s->d[st] == '-'; int64_t a = st + neg;
    if (j - a <= 18) { int64_t v = 0; for (int64_t k = a; k < j; k++) v = v * 10 + (s->d[k] - '0'); l_push(r, I(neg ? -v : v)); }
    else { char *b = ALLOCA_(j - st + 1); for (int64_t k = st; k < j; k++) b[k - st] = s->d[k]; b[j - st] = 0; mpz_t z; mpz_init_set_str(z, b, 10); l_push(r, big_norm(z)); }
    i = j;
  }
  return mkobj(T_LIST, r);
}
static int dg(Str *s, int64_t i) { return i < s->n && s->d[i] >= '0' && s->d[i] <= '9'; }
BI(nums) {
  ARGN(1, 1, "nums"); Str *s = argv[0].p; List *r = l_new(16); int64_t n = s->n;
  for (int64_t i = 0; i < n;) {
    int64_t st = -1;
    if (s->d[i] == '-' && dg(s, i + 1) && !(i > 0 && (iswalnum(s->d[i - 1]) || s->d[i - 1] == '_'))) st = i; else if (dg(s, i)) st = i;
    if (st < 0) { i++; continue; }
    int64_t j = st + 1; while (dg(s, j)) j++;
    if (j < n && s->d[j] == '.' && dg(s, j + 1)) { j += 2; while (dg(s, j)) j++; }
    if (j < n && (s->d[j] == 'e' || s->d[j] == 'E')) { int64_t k = j + 1; if (k < n && (s->d[k] == '+' || s->d[k] == '-')) k++; if (dg(s, k)) { j = k; while (dg(s, j)) j++; } }
    char b[400]; int64_t m = j - st < 399 ? j - st : 399; for (int64_t k = 0; k < m; k++) b[k] = s->d[st + k]; b[m] = 0;
    l_push(r, FL(strtod(b, NULL))); i = j;
  }
  return mkobj(T_LIST, r);
}
BI(lines) {
  ARGN(1, 1, "lines"); Str *s = argv[0].p; List *r = l_new(16); int64_t st = 0;
  for (int64_t i = 0; i <= s->n; i++) {
    if (i == s->n || s->d[i] == '\n') {
      if (i == s->n && st == s->n) break;
      int64_t e = i; if (e > st && s->d[e - 1] == '\r') e--;
      l_push(r, rt_str_n(s->d + st, e - st)); st = i + 1;
    }
  }
  return mkobj(T_LIST, r);
}
BI(words) { ARGN(1, 1, "words"); return str_split(argv[0].p, NIL, -1, 0); }

/* ---- regex: PCRE2 on the UTF-32 string itself, so positions are character indices (Python re syntax) */
typedef struct { Str *pat; int anch; pcre2_code *re; pcre2_match_data *md; int ngroups; } Rx;
#define NRXC 64
static Rx rxc[NRXC]; static int nrx, rxnext;
static int str_same(Str *a, Str *b) { return a == b || (a->n == b->n && !memcmp(a->d, b->d, 4 * a->n)); }
static Rx *rx_get2(Str *p, int anch) {  /* anch: 0 search, 1 match at position, 2 whole string */
  for (int i = 0; i < nrx; i++) if (rxc[i].anch == anch && str_same(rxc[i].pat, p)) return &rxc[i];
  Rx *r;
  if (nrx < NRXC) r = &rxc[nrx++]; else { r = &rxc[rxnext]; rxnext = (rxnext + 1) % NRXC; pcre2_code_free(r->re); pcre2_match_data_free(r->md); }
  /* Python's \Z is PCRE's \z */
  uint32_t *pt = GC_MALLOC_ATOMIC(4 * (p->n + 1)); int64_t k = 0;
  for (int64_t i = 0; i < p->n; i++) {
    if (p->d[i] == '\\' && i + 1 < p->n) { pt[k++] = '\\'; pt[k++] = p->d[i + 1] == 'Z' ? 'z' : p->d[i + 1]; i++; }
    else pt[k++] = p->d[i];
  }
  int ec; PCRE2_SIZE eo;
  uint32_t opt = PCRE2_UTF | PCRE2_UCP | (anch ? PCRE2_ANCHORED : 0) | (anch == 2 ? PCRE2_ENDANCHORED : 0);
  r->re = pcre2_compile((PCRE2_SPTR)pt, k, opt, &ec, &eo, NULL);
  if (!r->re) {
    PCRE2_UCHAR eb[256]; pcre2_get_error_message(ec, eb, 256); char cb[256]; int j = 0; for (; eb[j] && j < 255; j++) cb[j] = (char)eb[j]; cb[j] = 0;
    if (r == &rxc[nrx - 1]) nrx--;
    rt_err("ValueError", "bad regex '%s' at %d: %s", s_utf8(p, NULL), (int)eo, cb);
  }
  pcre2_jit_compile(r->re, PCRE2_JIT_COMPLETE);
  r->md = pcre2_match_data_create_from_pattern(r->re, NULL);
  uint32_t cap; pcre2_pattern_info(r->re, PCRE2_INFO_CAPTURECOUNT, &cap); r->ngroups = cap;
  r->pat = p; r->anch = anch;
  return r;
}
static Rx *rx_get(Str *p) { return rx_get2(p, 0); }
static int rx_exec(Rx *r, Str *s, int64_t pos) {  /* > 0 on a match */
  int rc = pcre2_match(r->re, (PCRE2_SPTR)s->d, s->n, pos, PCRE2_NO_UTF_CHECK, r->md, NULL);
  if (rc < -1) rt_err("ValueError", "regex match failed (%d)", rc);
  return rc > 0;
}
static V rx_grp(Str *s, PCRE2_SIZE *ov, int g) { return ov[2 * g] == PCRE2_UNSET ? rt_str_n(NULL, 0) : rt_str_n(s->d + ov[2 * g], ov[2 * g + 1] - ov[2 * g]); }
static V rx_value(Rx *r, Str *s) {  /* the matched text, or the group (tuple of groups) if any */
  PCRE2_SIZE *ov = pcre2_get_ovector_pointer(r->md);
  if (r->ngroups == 0) return rx_grp(s, ov, 0);
  if (r->ngroups == 1) return rx_grp(s, ov, 1);
  V t = rt_newtuple(r->ngroups);
  for (int g = 1; g <= r->ngroups; g++) AS_LIST(t)->d[g - 1] = rx_grp(s, ov, g);
  return t;
}
BI(findall) {
  if (argc && argv[0].t == T_PAT) return meth_pat(argv[0], rt_mid("findall"), argc - 1, argv + 1, kw);
  ARGN(2, 2, "findall"); if (argv[0].t != T_STR || argv[1].t != T_STR) rt_err("TypeError", "findall(s, pattern) needs strings");
  Rx *r = rx_get(argv[1].p); Str *s = argv[0].p; List *out = l_new(8); int64_t pos = 0;
  while (pos <= s->n && rx_exec(r, s, pos)) {
    l_push(out, rx_value(r, s));
    PCRE2_SIZE *ov = pcre2_get_ovector_pointer(r->md);
    pos = ov[1] == ov[0] ? (int64_t)ov[1] + 1 : (int64_t)ov[1];
  }
  return mkobj(T_LIST, out);
}

/* ---- Tern collections */
static int callable(V v) { return v.t == T_FUNC; }
BI(map) {
  ARGN(2, 2, "map"); V xs = argv[0], f = argv[1]; if (callable(xs) && !callable(f)) { V t = xs; xs = f; f = t; }
  It it; V x; List *r = l_new(xs.t == T_LIST ? AS_LIST(xs)->n : 8); rt_iter(&it, xs);
  while (rt_next(&it, &x)) l_push(r, call1(f, x));
  return mkobj(T_LIST, r);
}
BI(filter) {
  ARGN(2, 2, "filter"); V xs = argv[0], f = argv[1]; if (callable(xs) && !callable(f)) { V t = xs; xs = f; f = t; }
  It it; V x; List *r = l_new(8); rt_iter(&it, xs);
  while (rt_next(&it, &x)) if (rt_truthy(f.t == T_NIL ? x : call1(f, x))) l_push(r, x);
  return mkobj(T_LIST, r);
}
BI(sort) {
  ARGN(1, 3, "sort"); V l = to_list(argv[0]);
  V key = kwget(kw, "key", ARG(1, NIL)); V desc = kwget(kw, "desc", kwget(kw, "reverse", ARG(2, FALSE_)));
  sort_vals(AS_LIST(l)->d, AS_LIST(l)->n, key, rt_truthy(desc)); return l;
}
BI(rev) {
  ARGN(1, 1, "rev");
  if (argv[0].t == T_STR) { Str *s = argv[0].p, *r = s_new(s->n); for (int64_t i = 0; i < s->n; i++) r->d[i] = s->d[s->n - 1 - i]; return s->n == 1 ? argv[0] : mkobj(T_STR, r); }
  V l = to_list(argv[0]); list_reverse(l.p); return l;
}
BI(fold) { ARGN(3, 3, "fold"); V acc = argv[1]; It it; V x; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) acc = call2(argv[2], acc, x); return acc; }
BI(scan) {
  ARGN(3, 3, "scan"); V acc = argv[1]; List *r = l_new(8); l_push(r, acc);
  It it; V x; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) { acc = call2(argv[2], acc, x); l_push(r, acc); }
  return mkobj(T_LIST, r);
}
BI(count) {
  ARGN(2, 4, "count"); V xs = argv[0], v = argv[1];
  if (argc > 2) return rt_meth(xs, M_count, argc - 1, argv + 1, kw);  /* Python's s.count(sub, start, end) */
  if (callable(v)) { int64_t c = 0; It it; V x; rt_iter(&it, xs); while (rt_next(&it, &x)) c += rt_truthy(call1(v, x)); return I(c); }
  if (xs.t == T_STR) { if (v.t != T_STR) rt_err("TypeError", "must be str, not %s", rt_tname(v)); return I(str_count(xs.p, v.p)); }
  int64_t c = 0; It it; V x; rt_iter(&it, xs); while (rt_next(&it, &x)) c += rt_eq(x, v); return I(c);
}
BI(uniq) {
  ARGN(1, 1, "uniq"); Dict *d = d_new(); It it; V x; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) d_set(d, x, NIL);
  List *r = l_new(d->n); for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) l_push(r, d->e[i].k);
  return mkobj(T_LIST, r);
}
BI(flat) {
  ARGN(1, 1, "flat"); List *r = l_new(8); It it, jt; V x, y; rt_iter(&it, argv[0]);
  while (rt_next(&it, &x)) { rt_iter(&jt, x); while (rt_next(&jt, &y)) l_push(r, y); }
  return mkobj(T_LIST, r);
}
BI(take) { ARGN(2, 2, "take"); return rt_slice(to_list(argv[0]), NIL, argv[1], NIL); }
BI(drop) { ARGN(2, 2, "drop"); return rt_slice(to_list(argv[0]), argv[1], NIL, NIL); }
BI(first) {
  ARGN(1, 1, "first"); It it; V x; rt_iter(&it, argv[0]); if (rt_next(&it, &x)) return x;
  rt_err("TernError", "first() of empty collection");
}
BI(_pynext) {
  ARGN(1, 2, "next"); It it; V x; rt_iter(&it, argv[0]); if (rt_next(&it, &x)) return x;
  if (argc > 1) return argv[1];
  rt_err("StopIteration", "");
}
BI(last) {
  ARGN(1, 1, "last"); V xs = argv[0];
  if (isseq(xs) || xs.t == T_STR || xs.t == T_DEQUE) return rt_getitem(xs, I(-1));
  V l = to_list(xs); if (!AS_LIST(l)->n) rt_err("TernError", "last() of empty collection");
  return AS_LIST(l)->d[AS_LIST(l)->n - 1];
}
static V chunk_win(V xs, int64_t n, int win) {
  int64_t len = rt_len(xs); List *r = l_new(8);
  if (!win) { if (n <= 0) rt_err("ValueError", "range() arg 3 must not be zero"); for (int64_t i = 0; i < len; i += n) l_push(r, rt_slice(xs, I(i), I(i + n), NIL)); }
  else for (int64_t i = 0; i < len - n + 1; i++) l_push(r, rt_slice(xs, I(i), I(i + n), NIL));
  return mkobj(T_LIST, r);
}
BI(chunks) { ARGN(2, 2, "chunks"); return chunk_win(argv[0], i64(argv[1]), 0); }
BI(window) { ARGN(2, 2, "window"); return chunk_win(argv[0], i64(argv[1]), 1); }
BI(pairs) {
  ARGN(1, 1, "pairs"); int64_t n = rt_len(argv[0]); List *r = l_new(n);
  for (int64_t i = 0; i + 1 < n; i++) l_push(r, rt_tuple_n(2, ARGS(rt_getitem(argv[0], I(i)), rt_getitem(argv[0], I(i + 1)))));
  return mkobj(T_LIST, r);
}
static V argbest(V xs, int ismax) {
  int64_t n = rt_len(xs); if (!n) rt_err("ValueError", "%s() arg is an empty sequence", ismax ? "max" : "min");
  int64_t bi = 0; V b = rt_getitem(xs, I(0));
  for (int64_t i = 1; i < n; i++) { V x = rt_getitem(xs, I(i)); if (ismax ? rt_lt(b, x) : rt_lt(x, b)) { b = x; bi = i; } }
  return I(bi);
}
BI(argmax) { ARGN(1, 1, "argmax"); return argbest(argv[0], 1); }
BI(argmin) { ARGN(1, 1, "argmin"); return argbest(argv[0], 0); }
BI(push) {
  (void)self; (void)kw; if (argc < 1) rt_err("TypeError", "push() needs a list");
  for (int i = 1; i < argc; i++) {
    if (argv[0].t == T_SET) d_set(argv[0].p, argv[i], NIL); else rt_append(argv[0], argv[i]);
  }
  return argv[0];
}
BI(tally) {
  ARGN(1, 1, "tally"); Dict *d = d_new(); It it; V x; rt_iter(&it, argv[0]);
  while (rt_next(&it, &x)) { int f; V c = d_lookup(d, x, &f); d_set(d, x, f ? rt_add(c, I(1)) : I(1)); }
  return mkobj(T_DICT, d);
}
BI(group) {
  if (argc && argv[0].t == T_MATCH) return meth_match(argv[0], rt_mid("group"), argc - 1, argv + 1, kw);
  ARGN(2, 2, "group"); Dict *d = d_new(); It it; V x; rt_iter(&it, argv[0]);
  while (rt_next(&it, &x)) { V k = call1(argv[1], x); int f; V l = d_lookup(d, k, &f); if (!f) { l = rt_newlist(4); d_set(d, k, l); } l_push(l.p, x); }
  return mkobj(T_DICT, d);
}
BI(runs) {
  ARGN(1, 2, "runs"); List *r = l_new(8); It it; V x; rt_iter(&it, argv[0]);
  while (rt_next(&it, &x)) {
    V k = argc > 1 && argv[1].t != T_NIL ? call1(argv[1], x) : x;
    if (r->n && rt_eq(AS_LIST(r->d[r->n - 1])->d[0], k)) { List *p = AS_LIST(r->d[r->n - 1]); p->d[1] = rt_add(p->d[1], I(1)); }
    else l_push(r, rt_list_n(2, ARGS(k, I(1))));
  }
  return mkobj(T_LIST, r);
}
BI(bisect) {
  ARGN(2, 3, "bisect"); int right = rt_truthy(kwget(kw, "right", ARG(2, FALSE_)));
  int64_t lo = 0, hi = rt_len(argv[0]); V v = argv[1];
  while (lo < hi) { int64_t m = (lo + hi) / 2; V x = rt_getitem(argv[0], I(m)); if (right ? rt_lt(v, x) : !rt_lt(x, v)) hi = m; else lo = m + 1; }
  return I(lo);
}
BI(join) {
  if (argc == 1 && argv[0].t == T_FUNC) return NIL;  /* threading.Thread(...).join() */
  ARGN(1, 2, "join"); V xs = argv[0], sep = kwget(kw, "sep", ARG(1, rt_str_n(NULL, 0)));
  if (xs.t == T_STR && sep.t != T_STR) { V t = xs; xs = sep; sep = t; }
  if (sep.t != T_STR) rt_err("TypeError", "join() separator must be a string");
  SB b; sb_init(&b); It it; V x; int first = 1; rt_iter(&it, xs);
  while (rt_next(&it, &x)) { if (!first) sb_putstr(&b, sep.p); first = 0; sb_putstr(&b, AS_STR(x.t == T_STR ? x : rt_str(x))); }
  return sb_done(&b);
}
BI(fill) {
  ARGN(1, 2, "fill"); int64_t n = i64(argv[0]); V v = ARG(1, I(0)); List *r = l_new(n);
  int cp = v.t == T_LIST || v.t == T_DICT || v.t == T_SET;
  for (int64_t i = 0; i < n; i++) l_push(r, cp ? copy_shallow(v) : v);
  return mkobj(T_LIST, r);
}
BI(grid) {
  ARGN(2, 3, "grid"); int64_t rn = i64(argv[0]); List *r = l_new(rn);
  for (int64_t i = 0; i < rn; i++) { V a[2] = {argv[1], ARG(2, I(0))}; l_push(r, bi_fill(NULL, 2, a, NULL)); }
  return mkobj(T_LIST, r);
}
BI(dd) {
  ARGN(0, 1, "dd"); Dict *d = d_new(); V v = ARG(0, I(0));
  d->dflt = v; d->dkind = callable(v) ? 2 : 1; return mkobj(T_DICT, d);
}
static void sift_down(List *h, int64_t st, int64_t pos) {
  V nw = h->d[pos];
  while (pos > st) { int64_t pp = (pos - 1) >> 1; V p = h->d[pp]; if (rt_lt(nw, p)) { h->d[pos] = p; pos = pp; continue; } break; }
  h->d[pos] = nw;
}
static void sift_up(List *h, int64_t pos) {
  int64_t end = h->n, st = pos; V nw = h->d[pos]; int64_t c = 2 * pos + 1;
  while (c < end) { int64_t r = c + 1; if (r < end && !rt_lt(h->d[c], h->d[r])) c = r; h->d[pos] = h->d[c]; pos = c; c = 2 * pos + 1; }
  h->d[pos] = nw; sift_down(h, st, pos);
}
static List *heaplist(V h) { if (h.t != T_LIST) rt_err("TypeError", "heap argument must be a list"); return h.p; }
BI(heap) { ARGN(0, 1, "heap"); V l = argc ? to_list(argv[0]) : rt_newlist(0); List *h = l.p; for (int64_t i = h->n / 2 - 1; i >= 0; i--) sift_up(h, i); return l; }
BI(hpush) { ARGN(2, 2, "hpush"); List *h = heaplist(argv[0]); l_push(h, argv[1]); sift_down(h, 0, h->n - 1); return argv[0]; }
BI(hpop) {
  ARGN(1, 1, "hpop"); List *h = heaplist(argv[0]); if (!h->n) rt_err("IndexError", "index out of range");
  V last = h->d[--h->n]; if (!h->n) return last;
  V r = h->d[0]; h->d[0] = last; sift_up(h, 0); return r;
}
BI(hpeek) { ARGN(1, 1, "hpeek"); return rt_getitem(argv[0], I(0)); }
BI(deque) { ARGN(0, 1, "deque"); Deque *q = dq_new(); if (argc) { It it; V x; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) dq_push(q, x); } return mkobj(T_DEQUE, q); }

/* ---- math */
BI(gcd) {
  (void)self; (void)kw; mpz_t g, x; mpz_init(g); mpz_init(x);
  for (int i = 0; i < argc; i++) { if (!isint(argv[i])) rt_err("TypeError", "gcd() needs integers"); to_mpz(argv[i], x); mpz_gcd(g, g, x); }
  return big_norm(g);
}
BI(lcm) {
  (void)self; (void)kw; mpz_t g, x; mpz_init_set_ui(g, 1); mpz_init(x);
  for (int i = 0; i < argc; i++) { to_mpz(argv[i], x); if (!mpz_sgn(x)) { mpz_set_ui(g, 0); break; } mpz_lcm(g, g, x); }
  return big_norm(g);
}
BI(sqrt) { ARGN(1, 1, "sqrt"); double x = tofloat(argv[0]); if (x < 0) rt_err("ValueError", "math domain error"); return FL(sqrt(x)); }
BI(isqrt) {
  ARGN(1, 1, "isqrt"); if (!isint(argv[0])) rt_err("TypeError", "isqrt() needs an integer");
  mpz_t z; mpz_init(z); to_mpz(argv[0], z); if (mpz_sgn(z) < 0) rt_err("ValueError", "isqrt() argument must be nonnegative");
  mpz_sqrt(z, z); return big_norm(z);
}
static V fl2int(double r) { if (fabs(r) < 9e18) return I((int64_t)r); mpz_t z; mpz_init(z); mpz_set_d(z, r); return big_norm(z); }
BI(floor) { ARGN(1, 1, "floor"); if (argv[0].t == T_FRAC) return frac_floor(argv[0]); if (isint(argv[0])) return argv[0].t == T_BOOL ? I(argv[0].i) : argv[0]; return fl2int(floor(tofloat(argv[0]))); }
BI(ceil) { ARGN(1, 1, "ceil"); if (argv[0].t == T_FRAC) return frac_ceil(argv[0]); if (isint(argv[0])) return argv[0].t == T_BOOL ? I(argv[0].i) : argv[0]; return fl2int(ceil(tofloat(argv[0]))); }
BI(sign) { ARGN(1, 1, "sign"); V x = argv[0]; return I(rt_lt(I(0), x) - rt_lt(x, I(0))); }
static void perm_rec(List *src, int64_t r, int64_t *idx, int *used, int64_t depth, List *out, int combo, int64_t start) {
  if (depth == r) { V t = rt_newtuple(r); for (int64_t i = 0; i < r; i++) AS_LIST(t)->d[i] = src->d[idx[i]]; l_push(out, t); return; }
  for (int64_t i = combo ? start : 0; i < src->n; i++) {
    if (!combo && used[i]) continue;
    used[i] = 1; idx[depth] = i; perm_rec(src, r, idx, used, depth + 1, out, combo, i + 1); used[i] = 0;
  }
}
BI(perms) {
  ARGN(1, 2, "perms"); V l = to_list(argv[0]); List *src = l.p; int64_t r = argc > 1 && argv[1].t != T_NIL ? i64(argv[1]) : src->n;
  List *out = l_new(8); if (r > src->n || r < 0) return mkobj(T_LIST, out);
  int64_t *idx = ALLOCA_(8 * (r + 1)); int *used = ALLOCA_(sizeof(int) * (src->n + 1)); memset(used, 0, sizeof(int) * (src->n + 1));
  perm_rec(src, r, idx, used, 0, out, 0, 0); return mkobj(T_LIST, out);
}
BI(combos) {
  ARGN(2, 2, "combos"); V l = to_list(argv[0]); List *src = l.p; int64_t r = i64(argv[1]);
  List *out = l_new(8); if (r > src->n || r < 0) return mkobj(T_LIST, out);
  int64_t *idx = ALLOCA_(8 * (r + 1)); int *used = ALLOCA_(sizeof(int) * (src->n + 1)); memset(used, 0, sizeof(int) * (src->n + 1));
  perm_rec(src, r, idx, used, 0, out, 1, 0); return mkobj(T_LIST, out);
}
BI(product) {
  (void)self; int64_t rep = i64(kwget(kw, "repeat", I(1)));
  int n = argc * rep; V *ls = ALLOC(sizeof(V) * (n ? n : 1));
  for (int k = 0; k < rep; k++) for (int i = 0; i < argc; i++) ls[k * argc + i] = to_list(argv[i]);
  List *out = l_new(8); l_push(out, rt_newtuple(0));
  for (int i = 0; i < n; i++) {
    List *nx = l_new(out->n * (AS_LIST(ls[i])->n + 1));
    for (int64_t a = 0; a < out->n; a++) for (int64_t b = 0; b < AS_LIST(ls[i])->n; b++) { V t = l_copy(out->d[a], T_TUPLE); l_push(t.p, AS_LIST(ls[i])->d[b]); l_push(nx, t); }
    out = nx;
  }
  return mkobj(T_LIST, out);
}
BI(exit) { ARGN(0, 1, "exit"); out_flush(); exit(argc && isint(argv[0]) ? (int)argv[0].i : 0); }
BI(fail) { ARGN(0, 1, "fail"); V m = argc ? rt_str(argv[0]) : rt_cstr("fail"); rt_err("TernError", "%s", s_utf8(m.p, NULL)); }

/* ---- v2 builtins */
BI(toint) {  /* int or nil: "12" -> 12, " -3 " -> -3, "1.5"/"x"/"" -> nil */
  ARGN(1, 1, "toint"); V x = argv[0];
  if (x.t == T_INT || x.t == T_BIG) return x;
  if (x.t == T_BOOL) return I(x.i);
  if (x.t == T_FLOAT) return (isfinite(x.f) && x.f == floor(x.f)) ? bi_int(NULL, 1, &x, NULL) : NIL;
  if (x.t != T_STR) return NIL;
  return int_parse(x.p, 10, 1);
}
BI(tonum) {  /* float or nil */
  ARGN(1, 1, "tonum"); V x = argv[0];
  if (isnum(x)) return FL(tofloat(x));
  if (x.t != T_STR) return NIL;
  int ok; double d = parse_float_x(x.p, &ok); return ok ? FL(d) : NIL;
}
static int64_t fdiv64(int64_t a, int64_t b) { int64_t q = a / b; return (a % b != 0 && ((a < 0) != (b < 0))) ? q - 1 : q; }
BI(days) {  /* days since 1970-01-01 in the proleptic Gregorian calendar (Hinnant's days_from_civil) */
  if (argc == 1 && argv[0].t == T_TDELTA) return meth_time(argv[0], rt_mid("days"), 0, NULL, NULL);
  ARGN(3, 3, "days"); int64_t y = i64(argv[0]), m = i64(argv[1]), d = i64(argv[2]);
  if (m < 1 || m > 12) rt_err("ValueError", "month must be in 1..12");
  y -= m <= 2; int64_t era = fdiv64(y, 400); int64_t yoe = y - era * 400;
  int64_t doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
  int64_t doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
  return I(era * 146097 + doe - 719468);
}
BI(ymd) {  /* inverse of days: (y, m, d) */
  ARGN(1, 1, "ymd"); int64_t z = i64(argv[0]) + 719468;
  int64_t era = fdiv64(z, 146097); int64_t doe = z - era * 146097;
  int64_t yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
  int64_t y = yoe + era * 400, doy = doe - (365 * yoe + yoe / 4 - yoe / 100), mp = (5 * doy + 2) / 153;
  int64_t d = doy - (153 * mp + 2) / 5 + 1, m = mp < 10 ? mp + 3 : mp - 9;
  V r = rt_newtuple(3); List *l = r.p; l->d[0] = I(y + (m <= 2)); l->d[1] = I(m); l->d[2] = I(d); return r;
}
BI(puts) {  /* each element on its own line, formatted as print formats it */
  ARGN(1, 1, "puts"); V xs = argv[0];
  if (!(xs.t == T_LIST || xs.t == T_TUPLE || xs.t == T_SET || xs.t == T_DEQUE || xs.t == T_RANGE || xs.t == T_DICT)) return bi_print(NULL, 1, &xs, NULL);
  It it; V x; rt_iter(&it, xs);
  while (rt_next(&it, &x)) bi_print(NULL, 1, &x, NULL);
  return NIL;
}

static int has_brace(Str *s) { for (int64_t i = 0; i < s->n; i++) if (s->d[i] == '{' || s->d[i] == '}') return 1; return 0; }
static V str_format(Str *t, int argc, V *argv, KW *kw);
static V fmt_field(Str *t, int64_t a, int64_t b, int argc, V *argv, KW *kw, int *autoi) {
  /* t[a:b] is the inside of {...}: field[!conv][:spec] */
  int64_t i = a, depth = 0; while (i < b && t->d[i] != '!' && !(t->d[i] == ':' && !depth)) { if (t->d[i] == '[') depth++; else if (t->d[i] == ']') depth--; i++; }
  int64_t fe = i; uint32_t conv = 0; if (i < b && t->d[i] == '!') { conv = i + 1 < b ? t->d[i + 1] : 0; i += 2; }
  V spec = rt_str_n(NULL, 0); if (i < b && t->d[i] == ':') { V sp = rt_str_n(t->d + i + 1, b - i - 1); spec = has_brace(sp.p) ? str_format(sp.p, argc, argv, kw) : sp; }
  int64_t ne = a; while (ne < fe && t->d[ne] != '[' && t->d[ne] != '.') ne++;
  V v;
  if (ne == a) { if (*autoi < 0) rt_err("ValueError", "cannot switch from manual field numbering to automatic"); if (1 + *autoi >= argc) rt_err("IndexError", "Replacement index %d out of range", *autoi); v = argv[1 + (*autoi)++]; }
  else {
    int dig = 1; for (int64_t k = a; k < ne; k++) if (t->d[k] < '0' || t->d[k] > '9') dig = 0;
    if (dig) { int64_t ix = 0; for (int64_t k = a; k < ne; k++) ix = ix * 10 + (t->d[k] - '0'); if (1 + ix >= argc) rt_err("IndexError", "Replacement index %d out of range", (int)ix); v = argv[1 + ix]; }
    else { char nm[128]; int64_t L = ne - a < 127 ? ne - a : 127; for (int64_t k = 0; k < L; k++) nm[k] = (char)t->d[a + k]; nm[L] = 0;
      V miss = (V){.t = T_DUMMY}; v = kwget(kw, nm, miss); if (v.t == T_DUMMY) rt_err("KeyError", "'%s'", nm); }
  }
  while (ne < fe) {  /* [key] / [index] */
    if (t->d[ne] == '[') { int64_t e = ne + 1; while (e < fe && t->d[e] != ']') e++; V k = rt_str_n(t->d + ne + 1, e - ne - 1);
      int dig = AS_STR(k)->n > 0; for (int64_t q = 0; q < AS_STR(k)->n; q++) if (AS_STR(k)->d[q] < '0' || AS_STR(k)->d[q] > '9') dig = 0;
      int64_t ix = 0; if (dig) for (int64_t q = 0; q < AS_STR(k)->n; q++) ix = ix * 10 + (AS_STR(k)->d[q] - '0');
      v = rt_getitem(v, dig ? I(ix) : k); ne = e + 1; }
    else rt_err("ValueError", "format: attribute fields are not supported");
  }
  if (conv == 'r') v = rt_repr(v); else if (conv == 's') v = rt_str(v);
  return rt_format(v, spec);
}
static V str_format(Str *t, int argc, V *argv, KW *kw) {
  SB b; sb_init(&b); int autoi = 0;
  for (int64_t i = 0; i < t->n; i++) {
    uint32_t c = t->d[i];
    if (c == '{' && i + 1 < t->n && t->d[i + 1] == '{') { sb_putc(&b, '{'); i++; continue; }
    if (c == '}' && i + 1 < t->n && t->d[i + 1] == '}') { sb_putc(&b, '}'); i++; continue; }
    if (c == '{') {
      int64_t j = i + 1, d = 1; while (j < t->n && d) { if (t->d[j] == '{') d++; else if (t->d[j] == '}') d--; if (d) j++; }
      if (j >= t->n) rt_err("ValueError", "Single '{' encountered in format string");
      V r = fmt_field(t, i + 1, j, argc, argv, kw, &autoi); sb_putstr(&b, r.p); i = j; continue;
    }
    if (c == '}') rt_err("ValueError", "Single '}' encountered in format string");
    sb_putc(&b, c);
  }
  return sb_done(&b);
}
BI(format) {  /* format(v, spec) builtin, or "template".format(args) when called on a template */
  (void)self;
  if (argc >= 1 && argv[0].t == T_STR && (argc != 2 || argv[1].t != T_STR || has_brace(argv[0].p) || (kw && kw->n))) return str_format(argv[0].p, argc, argv, kw);
  ARGN(1, 2, "format"); return rt_format(argv[0], ARG(1, rt_str_n(NULL, 0)));
}
V bi_Fraction(Func *, int, V *, KW *);
static V type_of(V x) {
  switch (x.t) {
  case T_FRAC: return rt_bifunc(bi_Fraction, "Fraction");
  case T_OBJ: return rt_getattr(x, rt_cstr("__class__"));
  case T_INT: case T_BIG: return rt_bifunc(bi_int, "int");
  case T_BOOL: return rt_bifunc(bi_bool, "bool");
  case T_FLOAT: return rt_bifunc(bi_float, "float");
  case T_STR: return rt_bifunc(bi_str, "str");
  case T_LIST: return rt_bifunc(bi_list, "list");
  case T_TUPLE: return rt_bifunc(bi_tuple, "tuple");
  case T_DICT: return rt_bifunc(bi_dict, "dict");
  case T_SET: return rt_bifunc(bi_set, "set");
  case T_DEQUE: return rt_bifunc(bi_deque, "deque");
  case T_RANGE: return rt_bifunc(bi_range, "range");
  }
  return NIL;
}
BI(type) { ARGN(1, 1, "type"); V t = type_of(argv[0]); return t.t == T_FUNC || t.t == T_CLS ? t : rt_cstr(rt_tname(argv[0])); }
static int inst1(V x, V t) {
  if (t.t == T_CLS) return obj_isinstance(x, t);
  if (t.t != T_FUNC) rt_err("TypeError", "isinstance() arg 2 must be a type or tuple of types");
  FnPtr f = AS_FUNC(t)->fn;
  if (f == bi_int) return x.t == T_INT || x.t == T_BIG || x.t == T_BOOL;
  V tx = type_of(x); return tx.t == T_FUNC && AS_FUNC(tx)->fn == f;
}
BI(isinstance) {
  ARGN(2, 2, "isinstance"); V t = argv[1];
  if (t.t == T_TUPLE) { List *l = t.p; for (int64_t i = 0; i < l->n; i++) if (inst1(argv[0], l->d[i])) return TRUE_; return FALSE_; }
  return B(inst1(argv[0], t));
}

/* ---- v3: anchored regex match, regex replace, catch, JSON */
BI(match) {  /* s.match(re, i=0): the match starting exactly at i (findall-style value), or nil */
  if (argc && argv[0].t == T_PAT) return meth_pat(argv[0], rt_mid("match"), argc - 1, argv + 1, kw);
  ARGN(2, 3, "match"); if (argv[0].t != T_STR || argv[1].t != T_STR) rt_err("TypeError", "match(s, pattern, i) needs strings");
  Str *s = argv[0].p; int64_t i = argc > 2 ? toint64(argv[2], "match position") : 0;
  if (i < 0) i += s->n; if (i < 0 || i > s->n) return NIL;
  Rx *r = rx_get2(argv[1].p, 1);
  return rx_exec(r, s, i) ? rx_value(r, s) : NIL;
}
BI(fullmatch) {  /* s.fullmatch(re): the whole string matches -> findall-style value, else nil */
  if (argc && argv[0].t == T_PAT) return meth_pat(argv[0], rt_mid("fullmatch"), argc - 1, argv + 1, kw);
  ARGN(2, 2, "fullmatch"); if (argv[0].t != T_STR || argv[1].t != T_STR) rt_err("TypeError", "fullmatch(s, pattern) needs strings");
  Rx *r = rx_get2(argv[1].p, 2);
  return rx_exec(r, argv[0].p, 0) ? rx_value(r, argv[0].p) : NIL;
}
BI(like) {  /* s.like(re): true if the whole string matches */
  ARGN(2, 2, "like"); if (argv[0].t != T_STR || argv[1].t != T_STR) rt_err("TypeError", "like(s, pattern) needs strings");
  return rx_exec(rx_get2(argv[1].p, 2), argv[0].p, 0) ? TRUE_ : FALSE_;
}
BI(search) {  /* s.search(re): first match anywhere (findall-style value), or nil */
  if (argc && argv[0].t == T_PAT) return meth_pat(argv[0], rt_mid("search"), argc - 1, argv + 1, kw);
  ARGN(2, 2, "search"); if (argv[0].t != T_STR || argv[1].t != T_STR) rt_err("TypeError", "search(s, pattern) needs strings");
  Rx *r = rx_get(argv[1].p);
  return rx_exec(r, argv[0].p, 0) ? rx_value(r, argv[0].p) : NIL;
}
BI(sub) {  /* s.sub(re, repl, count=0): repl is a Python-style template (\1 \g<1> \g<name>) or a function of the findall-style value */
  if (argc && argv[0].t == T_PAT) return meth_pat(argv[0], rt_mid("sub"), argc - 1, argv + 1, kw);
  ARGN(3, 4, "sub"); if (argv[0].t != T_STR || argv[1].t != T_STR) rt_err("TypeError", "sub(s, pattern, repl) needs strings");
  Rx *r = rx_get(argv[1].p); V repl = argv[2]; int64_t lim = argc > 3 ? toint64(argv[3], "count") : 0;
  if (repl.t != T_FUNC && repl.t != T_STR) rt_err("TypeError", "sub() replacement must be a string or a function");
  Str *s = argv[0].p; int64_t pos = 0, last = 0, done = 0; SB b; sb_init(&b);
  while (pos <= s->n && (!lim || done < lim) && rx_exec(r, s, pos)) {
    PCRE2_SIZE *ov = pcre2_get_ovector_pointer(r->md); int64_t so = ov[0], eo = ov[1];
    V pre = rt_str_n(s->d + last, so - last); sb_putstr(&b, pre.p);
    if (repl.t == T_FUNC) { V x = call1(repl, rx_value(r, s)); sb_putstr(&b, AS_STR(x.t == T_STR ? x : rt_str(x))); }
    else {
      Str *rs = repl.p;
      for (int64_t k = 0; k < rs->n; k++) {
        uint32_t c = rs->d[k];
        if (c != '\\' || k + 1 >= rs->n) { sb_putc(&b, c); continue; }
        uint32_t e = rs->d[++k]; int g = -1;
        if (e >= '0' && e <= '9') { g = e - '0'; if (k + 1 < rs->n && rs->d[k + 1] >= '0' && rs->d[k + 1] <= '9' && g * 10 + (int)(rs->d[k + 1] - '0') <= r->ngroups) g = g * 10 + (rs->d[++k] - '0'); }
        else if (e == 'g' && k + 1 < rs->n && rs->d[k + 1] == '<') {
          int64_t j = k + 2; while (j < rs->n && rs->d[j] != '>') j++;
          if (j >= rs->n) rt_err("ValueError", "sub(): missing > in \\g<");
          int dig = j > k + 2; for (int64_t q = k + 2; q < j; q++) if (rs->d[q] < '0' || rs->d[q] > '9') dig = 0;
          if (dig) { g = 0; for (int64_t q = k + 2; q < j; q++) g = g * 10 + (rs->d[q] - '0'); }
          else { uint32_t nm[64]; int64_t L = j - k - 2; if (L > 63) L = 63; for (int64_t q = 0; q < L; q++) nm[q] = rs->d[k + 2 + q]; nm[L] = 0;
                 g = pcre2_substring_number_from_name(r->re, (PCRE2_SPTR)nm); if (g < 0) rt_err("IndexError", "unknown group name in sub()"); }
          k = j;
        }
        else if (e == 'n') { sb_putc(&b, '\n'); continue; } else if (e == 't') { sb_putc(&b, '\t'); continue; }
        else if (e == '\\') { sb_putc(&b, '\\'); continue; }
        else { sb_putc(&b, '\\'); sb_putc(&b, e); continue; }
        if (g > r->ngroups) rt_err("IndexError", "sub(): invalid group reference %d", g);
        V t = rx_grp(s, ov, g); sb_putstr(&b, t.p);
      }
    }
    done++; last = eo;
    if (eo == so) { if (eo < s->n) sb_putc(&b, s->d[eo]); last = eo + 1; pos = eo + 1; } else pos = eo;
  }
  if (last < s->n) { V t = rt_str_n(s->d + last, s->n - last); sb_putstr(&b, t.p); }
  return sb_done(&b);
}

jmp_buf *rt_catch_top; V rt_caught;
BI(catch) {  /* catch(f, h=nil): f(), or on any runtime error / fail(): h(msg) if h is a function, else h */
  ARGN(1, 2, "catch");
  volatile V f = argv[0], h = argc > 1 ? argv[1] : NIL; jmp_buf *volatile prev = rt_catch_top; volatile int line = rt_line;
  jmp_buf jb; rt_catch_top = &jb;
  if (!setjmp(jb)) { V r = rt_call(f, 0, NULL, NULL); rt_catch_top = prev; return r; }
  rt_catch_top = prev; rt_line = line;
  V hh = h; return hh.t == T_FUNC ? call1(hh, rt_caught) : hh;
}

/* JSON */
typedef struct { Str *s; int64_t i; } JP;
static void jws(JP *p) { while (p->i < p->s->n && (p->s->d[p->i] == ' ' || p->s->d[p->i] == '\t' || p->s->d[p->i] == '\n' || p->s->d[p->i] == '\r')) p->i++; }
__attribute__((noreturn)) static void jerr(JP *p, const char *what) { rt_err("ValueError", "bad JSON at char %lld: %s", (long long)p->i, what); }
static int jlit(JP *p, const char *w) { int64_t n = strlen(w); if (p->i + n > p->s->n) return 0; for (int64_t k = 0; k < n; k++) if (p->s->d[p->i + k] != (uint32_t)w[k]) return 0; p->i += n; return 1; }
static int hexv(uint32_t c) { return c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : c >= 'A' && c <= 'F' ? c - 'A' + 10 : -1; }
static uint32_t j4(JP *p) { uint32_t v = 0; for (int k = 0; k < 4; k++) { if (p->i >= p->s->n || hexv(p->s->d[p->i]) < 0) jerr(p, "bad \\u escape"); v = v * 16 + hexv(p->s->d[p->i++]); } return v; }
static V jstr(JP *p) {
  p->i++; SB b; sb_init(&b);
  for (;;) {
    if (p->i >= p->s->n) jerr(p, "unterminated string");
    uint32_t c = p->s->d[p->i++];
    if (c == '"') break;
    if (c < 0x20) jerr(p, "control character in string");
    if (c != '\\') { sb_putc(&b, c); continue; }
    if (p->i >= p->s->n) jerr(p, "unterminated string");
    c = p->s->d[p->i++];
    switch (c) {
    case '"': case '\\': case '/': sb_putc(&b, c); break;
    case 'b': sb_putc(&b, 8); break; case 'f': sb_putc(&b, 12); break; case 'n': sb_putc(&b, 10); break;
    case 'r': sb_putc(&b, 13); break; case 't': sb_putc(&b, 9); break;
    case 'u': { uint32_t u = j4(p);
      if (u >= 0xD800 && u < 0xDC00 && p->i + 1 < p->s->n && p->s->d[p->i] == '\\' && p->s->d[p->i + 1] == 'u') {
        int64_t save = p->i; p->i += 2; uint32_t lo = j4(p);
        if (lo >= 0xDC00 && lo < 0xE000) u = 0x10000 + ((u - 0xD800) << 10) + (lo - 0xDC00); else p->i = save;
      }
      sb_putc(&b, u); break; }
    default: p->i--; jerr(p, "bad escape");
    }
  }
  return sb_done(&b);
}
static V jval(JP *p, int depth) {
  jws(p); if (p->i >= p->s->n) jerr(p, "expected a value");
  if (depth > 10000) jerr(p, "nested too deeply");
  uint32_t c = p->s->d[p->i];
  if (c == '{') {
    p->i++; Dict *d = d_new(); jws(p);
    if (p->i < p->s->n && p->s->d[p->i] == '}') { p->i++; return mkobj(T_DICT, d); }
    for (;;) {
      jws(p); if (p->i >= p->s->n || p->s->d[p->i] != '"') jerr(p, "expected a string key");
      V k = jstr(p); jws(p); if (p->i >= p->s->n || p->s->d[p->i] != ':') jerr(p, "expected ':'"); p->i++;
      d_set(d, k, jval(p, depth + 1)); jws(p);
      if (p->i < p->s->n && p->s->d[p->i] == ',') { p->i++; continue; }
      if (p->i < p->s->n && p->s->d[p->i] == '}') { p->i++; return mkobj(T_DICT, d); }
      jerr(p, "expected ',' or '}'");
    }
  }
  if (c == '[') {
    p->i++; List *l = l_new(4); jws(p);
    if (p->i < p->s->n && p->s->d[p->i] == ']') { p->i++; return mkobj(T_LIST, l); }
    for (;;) {
      l_push(l, jval(p, depth + 1)); jws(p);
      if (p->i < p->s->n && p->s->d[p->i] == ',') { p->i++; continue; }
      if (p->i < p->s->n && p->s->d[p->i] == ']') { p->i++; return mkobj(T_LIST, l); }
      jerr(p, "expected ',' or ']'");
    }
  }
  if (c == '"') return jstr(p);
  if (jlit(p, "true")) return TRUE_;
  if (jlit(p, "false")) return FALSE_;
  if (jlit(p, "null")) return NIL;
  if (jlit(p, "NaN")) return FL(NAN);
  if (jlit(p, "Infinity")) return FL(INFINITY);
  if (jlit(p, "-Infinity")) return FL(-INFINITY);
  if (c == '-' || (c >= '0' && c <= '9')) {
    int64_t st = p->i; int fl = 0; if (c == '-') p->i++;
    if (p->i >= p->s->n || !(p->s->d[p->i] >= '0' && p->s->d[p->i] <= '9')) jerr(p, "bad number");
    if (p->s->d[p->i] == '0') p->i++; else while (p->i < p->s->n && p->s->d[p->i] >= '0' && p->s->d[p->i] <= '9') p->i++;
    if (p->i < p->s->n && p->s->d[p->i] == '.') { fl = 1; p->i++; int64_t a = p->i; while (p->i < p->s->n && p->s->d[p->i] >= '0' && p->s->d[p->i] <= '9') p->i++; if (a == p->i) jerr(p, "bad number"); }
    if (p->i < p->s->n && (p->s->d[p->i] == 'e' || p->s->d[p->i] == 'E')) { fl = 1; p->i++; if (p->i < p->s->n && (p->s->d[p->i] == '+' || p->s->d[p->i] == '-')) p->i++; int64_t a = p->i; while (p->i < p->s->n && p->s->d[p->i] >= '0' && p->s->d[p->i] <= '9') p->i++; if (a == p->i) jerr(p, "bad number"); }
    Str *ns = AS_STR(rt_str_n(p->s->d + st, p->i - st));
    if (!fl) return int_parse(ns, 10, 0);
    char *u = s_utf8(ns, NULL); return FL(strtod(u, NULL));
  }
  jerr(p, "unexpected character");
}
BI(json) {
  ARGN(1, 1, "json"); if (argv[0].t != T_STR) rt_err("TypeError", "json() needs a string");
  JP p = {argv[0].p, 0}; V v = jval(&p, 0); jws(&p);
  if (p.i != p.s->n) jerr(&p, "extra data");
  return v;
}
static int J_SORT, J_ASCII = 1;
static void jq(SB *b, Str *s) {
  sb_putc(b, '"');
  for (int64_t i = 0; i < s->n; i++) {
    uint32_t c = s->d[i]; char t[16];
    switch (c) {
    case '"': sb_puts(b, "\\\""); break; case '\\': sb_puts(b, "\\\\"); break;
    case '\n': sb_puts(b, "\\n"); break; case '\r': sb_puts(b, "\\r"); break; case '\t': sb_puts(b, "\\t"); break;
    case 8: sb_puts(b, "\\b"); break; case 12: sb_puts(b, "\\f"); break;
    default:
      if (c >= 127 && !J_ASCII) sb_putc(b, c);
      else if (c < 0x20 || (c > 126 && c < 0x10000)) { snprintf(t, sizeof t, "\\u%04x", c); sb_puts(b, t); }
      else if (c >= 0x10000) { uint32_t v = c - 0x10000; snprintf(t, sizeof t, "\\u%04x\\u%04x", 0xD800 + (v >> 10), 0xDC00 + (v & 0x3FF)); sb_puts(b, t); }
      else sb_putc(b, c);
    }
  }
  sb_putc(b, '"');
}
static void json_nl(SB *b, int64_t ind, int64_t lvl) { sb_putc(b, '\n'); for (int64_t k = 0; k < ind * lvl; k++) sb_putc(b, ' '); }
static void jkey(SB *b, V k) {
  if (k.t == T_STR) { jq(b, k.p); return; }
  if (k.t == T_NIL) { sb_puts(b, "\"null\""); return; }
  if (k.t == T_BOOL) { sb_puts(b, k.i ? "\"true\"" : "\"false\""); return; }
  if (isnum(k)) { sb_putc(b, '"'); sb_putstr(b, AS_STR(rt_str(k))); sb_putc(b, '"'); return; }
  rt_err("TypeError", "keys must be str, int, float, bool or nil, not %s", rt_tname(k));
}
static void jdump(SB *b, V v, int64_t ind, int64_t lvl, int depth) {
  if (depth > 10000) rt_err("ValueError", "tojson: nested too deeply (circular?)");
  switch (v.t) {
  case T_NIL: sb_puts(b, "null"); return;
  case T_BOOL: sb_puts(b, v.i ? "true" : "false"); return;
  case T_INT: case T_BIG: sb_putstr(b, AS_STR(rt_str(v))); return;
  case T_FLOAT: if (isnan(v.f)) sb_puts(b, "NaN"); else if (isinf(v.f)) sb_puts(b, v.f > 0 ? "Infinity" : "-Infinity"); else sb_putstr(b, AS_STR(rt_str(v))); return;
  case T_STR: jq(b, v.p); return;
  case T_LIST: case T_TUPLE: {
    List *l = v.p; if (!l->n) { sb_puts(b, "[]"); return; }
    sb_putc(b, '[');
    for (int64_t i = 0; i < l->n; i++) { if (i) sb_puts(b, ind >= 0 ? "," : ", "); if (ind >= 0) json_nl(b, ind, lvl + 1); jdump(b, l->d[i], ind, lvl + 1, depth + 1); }
    if (ind >= 0) json_nl(b, ind, lvl); sb_putc(b, ']'); return;
  }
  case T_DICT: {
    Dict *d = v.p; if (!d->n) { sb_puts(b, "{}"); return; }
    sb_putc(b, '{');
    V *ks = GC_MALLOC(sizeof(V) * d->n); int64_t n = 0;
    for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) ks[n++] = d->e[i].k;
    if (J_SORT) sort_vals(ks, n, NIL, 0);
    for (int64_t i = 0; i < n; i++) {
      if (i) sb_puts(b, ind >= 0 ? "," : ", ");
      if (ind >= 0) json_nl(b, ind, lvl + 1);
      int f; V val = d_lookup(d, ks[i], &f);
      jkey(b, ks[i]); sb_puts(b, ": "); jdump(b, val, ind, lvl + 1, depth + 1);
    }
    if (ind >= 0) json_nl(b, ind, lvl); sb_putc(b, '}'); return;
  }
  default: rt_err("TypeError", "Object of type %s is not JSON serializable", rt_tname(v));
  }
}
BI(tojson) {  /* like Python json.dumps(x, indent=...) with its defaults (ensure_ascii, ", " / ": ") */
  ARGN(1, 2, "tojson"); V iv = kwget(kw, "indent", ARG(1, NIL));
  int64_t ind = iv.t == T_NIL ? -1 : toint64(iv, "indent"); if (ind < -1) ind = 0;
  J_SORT = rt_truthy(kwget(kw, "sort_keys", FALSE_)); J_ASCII = rt_truthy(kwget(kw, "ensure_ascii", TRUE_));
  SB b; sb_init(&b); jdump(&b, argv[0], ind, 0, 0); J_SORT = 0; J_ASCII = 1; return sb_done(&b);
}

/* ---- v4: Python-compatible names (stdin, heapq, bisect, collections, functools, itertools, math, re) */
static int64_t in_pos;  /* read cursor for input() / sys.stdin.readline(); IN is always the whole input */
static Str *in_str(void) { return AS_STR(rt_IN()); }
static V in_line(int keepnl) {
  Str *s = in_str(); if (in_pos >= s->n) return NIL;
  int64_t j = in_pos; while (j < s->n && s->d[j] != '\n') j++;
  int64_t e = j < s->n && keepnl ? j + 1 : j; V r = rt_str_n(s->d + in_pos, e - in_pos); in_pos = j < s->n ? j + 1 : j; return r;
}
BI(input) { ARGN(0, 1, "input"); V r = in_line(0); if (r.t == T_NIL) rt_err("EOFError", "EOF when reading a line");
  Str *x = r.p; if (x->n && x->d[x->n - 1] == '\r') r = rt_str_n(x->d, x->n - 1); return r; }
BI(_readline) { ARGN(0, 1, "readline"); V r = in_line(1); return r.t == T_NIL ? rt_str_n(NULL, 0) : r; }
BI(_readlines) { ARGN(0, 1, "readlines"); List *l = l_new(16); V r; while ((r = in_line(1)).t != T_NIL) l_push(l, r); return mkobj(T_LIST, l); }
BI(_rest) { ARGN(0, 1, "read"); Str *s = in_str(); V r = rt_str_n(s->d + in_pos, s->n - in_pos); in_pos = s->n; return r; }
BI(_write) { ARGN(1, 1, "write"); V s = rt_str(argv[0]); out_str(s.p); return I(AS_STR(s)->n); }
BI(_nop) { (void)self; (void)argc; (void)argv; (void)kw; return NIL; }
BI(_zipstar) { ARGN(1, 1, "zip"); V l = to_list(argv[0]); return bi_zip(NULL, AS_LIST(l)->n, AS_LIST(l)->d, NULL); }
BI(heapify) { ARGN(1, 1, "heapify"); List *h = heaplist(argv[0]); for (int64_t i = h->n / 2 - 1; i >= 0; i--) sift_up(h, i); return NIL; }
static V nbest(Func *self, int argc, V *argv, KW *kw, int largest) {
  (void)self; int64_t n = i64(argv[0]); V l = to_list(argv[1]); V c = l_copy(l, T_LIST);
  sort_vals(AS_LIST(c)->d, AS_LIST(c)->n, kwget(kw, "key", NIL), largest);
  if (n < 0) n = 0; if (AS_LIST(c)->n > n) AS_LIST(c)->n = n; return c;
}
BI(nlargest) { ARGN(2, 2, "nlargest"); return nbest(self, argc, argv, kw, 1); }
BI(nsmallest) { ARGN(2, 2, "nsmallest"); return nbest(self, argc, argv, kw, 0); }
static int64_t bis(int argc, V *argv, KW *kw, int right) {
  int64_t lo = argc > 2 ? i64(argv[2]) : i64(kwget(kw, "lo", I(0))), hi = argc > 3 ? i64(argv[3]) : rt_len(argv[0]);
  V hk = kwget(kw, "hi", NIL); if (hk.t != T_NIL) hi = i64(hk);
  V key = kwget(kw, "key", NIL); V v = argv[1];
  while (lo < hi) { int64_t m = (lo + hi) / 2; V x = rt_getitem(argv[0], I(m)); if (key.t != T_NIL) x = call1(key, x);
    if (right ? rt_lt(v, x) : !rt_lt(x, v)) hi = m; else lo = m + 1; }
  return lo;
}
BI(bisect_left) { ARGN(2, 4, "bisect_left"); (void)self; return I(bis(argc, argv, kw, 0)); }
BI(bisect_right) { ARGN(2, 4, "bisect_right"); (void)self; return I(bis(argc, argv, kw, 1)); }
BI(insort) { ARGN(2, 4, "insort"); int64_t i = bis(argc, argv, kw, 1); List *l = AS_LIST(argv[0]); l_push(l, NIL);
  memmove(l->d + i + 1, l->d + i, sizeof(V) * (l->n - 1 - i)); l->d[i] = argv[1]; return NIL; }
BI(Counter) {
  ARGN(0, 1, "Counter"); Dict *d = d_new(); d->dflt = I(0); d->dkind = 1;
  if (argc) {
    if (argv[0].t == T_DICT) { Dict *s = AS_DICT(argv[0]); for (int64_t i = 0; i < s->used; i++) if (s->e[i].k.t != T_DUMMY) d_set(d, s->e[i].k, s->e[i].v); }
    else { It it; V x; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) { int f; V c = d_lookup(d, x, &f); d_set(d, x, f ? rt_add(c, I(1)) : I(1)); } }
  }
  return mkobj(T_DICT, d);
}
static Dict *MC_d;
static int mc_cmp(const void *a, const void *b) {
  int64_t i = *(const int64_t *)a, j = *(const int64_t *)b; int c = rt_cmp(MC_d->e[j].v, MC_d->e[i].v);
  return c ? c : (i < j ? -1 : i > j);
}
BI(most_common) {
  ARGN(1, 2, "most_common"); if (argv[0].t != T_DICT) rt_err("TypeError", "most_common() needs a dict");
  Dict *d = AS_DICT(argv[0]); int64_t *ix = ALLOC(sizeof(int64_t) * (d->used + 1)), k = 0;
  for (int64_t i = 0; i < d->used; i++) if (d->e[i].k.t != T_DUMMY) ix[k++] = i;
  MC_d = d; qsort(ix, k, sizeof(int64_t), mc_cmp);
  int64_t n = argc > 1 && argv[1].t != T_NIL ? i64(argv[1]) : k; if (n > k) n = k; if (n < 0) n = 0;
  List *r = l_new(n); for (int64_t i = 0; i < n; i++) l_push(r, rt_list_n(2, ARGS(d->e[ix[i]].k, d->e[ix[i]].v))); 
  for (int64_t i = 0; i < r->n; i++) r->d[i] = l_copy(r->d[i], T_TUPLE);
  return mkobj(T_LIST, r);
}
BI(reduce) {
  ARGN(2, 3, "reduce"); It it; V x, acc; rt_iter(&it, argv[1]);
  if (argc > 2) acc = argv[2]; else if (!rt_next(&it, &acc)) rt_err("TypeError", "reduce() of empty iterable with no initial value");
  while (rt_next(&it, &x)) acc = call2(argv[0], acc, x); return acc;
}
BI(accumulate) {
  ARGN(1, 2, "accumulate"); V f = ARG(1, NIL); V ini = kwget(kw, "initial", NIL); List *r = l_new(16); It it; V x, acc; int have = 0;
  if (ini.t != T_NIL) { acc = ini; have = 1; l_push(r, acc); }
  rt_iter(&it, argv[0]);
  while (rt_next(&it, &x)) { acc = !have ? x : f.t == T_NIL ? rt_add(acc, x) : call2(f, acc, x); have = 1; l_push(r, acc); }
  return mkobj(T_LIST, r);
}
BI(groupby) {  /* list of (key, [items]) for consecutive runs */
  ARGN(1, 2, "groupby"); V key = kwget(kw, "key", ARG(1, NIL)); List *r = l_new(8); It it; V x, ck = NIL; List *cur = NULL;
  rt_iter(&it, argv[0]);
  while (rt_next(&it, &x)) {
    V k = key.t == T_NIL ? x : call1(key, x);
    if (!cur || !rt_eq(k, ck)) { V g = rt_newlist(4); cur = g.p; ck = k; V t = rt_newtuple(2); AS_LIST(t)->d[0] = k; AS_LIST(t)->d[1] = g; l_push(r, t); }
    l_push(cur, x);
  }
  return mkobj(T_LIST, r);
}
#define MATH1(nm, fn) BI(nm) { ARGN(1, 1, #nm); return FL(fn(tofloat(argv[0]))); }
static double mlog(double x) { if (x <= 0) rt_err("ValueError", "math domain error"); return log(x); }
BI(log) { ARGN(1, 2, "log"); double r;
  if (isint(argv[0]) && argv[0].t == T_BIG) { mpz_t z; mpz_init(z); to_mpz(argv[0], z); if (mpz_sgn(z) <= 0) rt_err("ValueError", "math domain error");
    long ex; double m = mpz_get_d_2exp(&ex, z); r = log(m) + ex * log(2.0); }
  else r = mlog(tofloat(argv[0]));
  return FL(argc > 1 ? r / mlog(tofloat(argv[1])) : r); }
BI(log2) { ARGN(1, 1, "log2"); V a[2] = {argv[0], I(2)}; return bi_log(NULL, 2, a, NULL); }
BI(log10) { ARGN(1, 1, "log10"); V a[2] = {argv[0], I(10)}; return bi_log(NULL, 2, a, NULL); }
MATH1(exp, exp) MATH1(sin, sin) MATH1(cos, cos) MATH1(tan, tan) MATH1(atan, atan)
BI(atan2) { ARGN(2, 2, "atan2"); return FL(atan2(tofloat(argv[0]), tofloat(argv[1]))); }
BI(hypot) { (void)self; (void)kw; double s = 0; for (int i = 0; i < argc; i++) { double x = tofloat(argv[i]); s += x * x; } return FL(sqrt(s)); }
BI(factorial) { ARGN(1, 1, "factorial"); int64_t n = i64(argv[0]); if (n < 0) rt_err("ValueError", "factorial() not defined for negative values"); mpz_t z; mpz_init(z); mpz_fac_ui(z, n); return big_norm(z); }
BI(comb) { ARGN(2, 2, "comb"); int64_t n = i64(argv[0]), k = i64(argv[1]); if (k < 0 || n < 0) rt_err("ValueError", "comb() needs non-negative integers"); mpz_t z; mpz_init(z); if (k <= n) mpz_bin_uiui(z, n, k); return big_norm(z); }
BI(prod) { ARGN(1, 1, "prod"); V acc = kwget(kw, "start", I(1)); It it; V x; rt_iter(&it, argv[0]); while (rt_next(&it, &x)) acc = rt_mul(acc, x); return acc; }
/* re.findall(p, s) / re.sub(p, repl, s, count) / re.split(p, s, maxsplit) take the pattern first */
BI(_re_findall) { ARGN(2, 3, "re.findall"); V a[2] = {argv[1], PATV(argv[0])}; return bi_findall(NULL, 2, a, NULL); }
BI(_re_sub) { ARGN(3, 4, "re.sub"); V c = kwget(kw, "count", ARG(3, I(0))); V a[4] = {argv[2], PATV(argv[0]), argv[1], c}; return bi_sub(NULL, 4, a, NULL); }
BI(_re_split) {
  ARGN(2, 3, "re.split"); int64_t lim = i64(kwget(kw, "maxsplit", ARG(2, I(0)))); Rx *r = rx_get(pat_of(argv[0], "re.split")); Str *s = argv[1].p;
  List *out = l_new(8); int64_t pos = 0, last = 0, done = 0;
  while (pos <= s->n && (!lim || done < lim) && rx_exec(r, s, pos)) {
    PCRE2_SIZE *ov = pcre2_get_ovector_pointer(r->md);
    l_push(out, rt_str_n(s->d + last, ov[0] - last));
    for (int g = 1; g <= r->ngroups; g++) l_push(out, ov[2 * g] == PCRE2_UNSET ? NIL : rx_grp(s, ov, g));
    last = ov[1]; pos = ov[1] == ov[0] ? (int64_t)ov[1] + 1 : (int64_t)ov[1]; done++;
  }
  l_push(out, rt_str_n(s->d + last, s->n - last));
  return mkobj(T_LIST, out);
}

/* ---- Python re objects: re.compile(p) -> Pattern, .match/.search/.fullmatch/.finditer -> Match (v4) */
typedef struct { Str *pat; } Pat;
typedef struct { Str *s, *pat; int ng; int64_t pos, endpos; PCRE2_SIZE ov[]; } Mat;
static Str *re_flags(Str *p, V flags) {  /* re.I/M/S/X as inline modifiers */
  int64_t f = flags.t == T_NIL ? 0 : i64(flags); if (!f) return p;
  char pre[16]; int k = 0; pre[k++] = '('; pre[k++] = '?';
  if (f & 2) pre[k++] = 'i'; if (f & 8) pre[k++] = 'm'; if (f & 16) pre[k++] = 's'; if (f & 64) pre[k++] = 'x';
  if (k == 2) return p; pre[k++] = ')'; pre[k] = 0;
  V a = rt_cstr(pre); return AS_STR(rt_add(a, (V){.t = T_STR, .p = p}));
}
static Str *pat_of(V v, const char *who) {
  if (v.t == T_PAT) return ((Pat *)v.p)->pat;
  if (v.t == T_STR) return v.p;
  rt_err("TypeError", "%s: pattern must be a string or re.compile(...)", who);
}
static V mk_match(Rx *r, Str *s, Str *pat, int64_t pos, int64_t endpos) {
  Mat *m = GC_MALLOC(sizeof(Mat) + sizeof(PCRE2_SIZE) * 2 * (r->ngroups + 1));
  m->s = s; m->pat = pat; m->ng = r->ngroups; m->pos = pos; m->endpos = endpos;
  memcpy(m->ov, pcre2_get_ovector_pointer(r->md), sizeof(PCRE2_SIZE) * 2 * (r->ngroups + 1));
  return (V){.t = T_MATCH, .p = m};
}
static V re_do(Str *pat, int anch, V sv, V posv, V endv) {  /* anch 0 search, 1 match, 2 fullmatch */
  if (sv.t != T_STR) rt_err("TypeError", "expected string");
  Str *s = sv.p; int64_t pos = posv.t == T_NIL ? 0 : i64(posv), end = endv.t == T_NIL ? s->n : i64(endv);
  if (pos < 0) pos = 0; if (end > s->n) end = s->n; if (end < 0) end = 0; if (pos > end) return NIL;
  Str *t = s; if (end < s->n) t = AS_STR(rt_str_n(s->d, end));
  Rx *r = rx_get2(pat, anch);
  if (anch == 2 && pos > 0) {  /* fullmatch from pos: anchored at pos, must reach end */
    if (!rx_exec(r, t, pos)) return NIL;
  } else if (!rx_exec(r, t, pos)) return NIL;
  return mk_match(r, s, pat, pos, end);
}
static V re_finditer(Str *pat, V sv) {
  if (sv.t != T_STR) rt_err("TypeError", "finditer(): expected string");
  Str *s = sv.p; Rx *r = rx_get(pat); List *out = l_new(8); int64_t pos = 0;
  while (pos <= s->n && rx_exec(r, s, pos)) {
    l_push(out, mk_match(r, s, pat, 0, s->n));
    PCRE2_SIZE *ov = pcre2_get_ovector_pointer(r->md);
    pos = ov[1] == ov[0] ? (int64_t)ov[1] + 1 : (int64_t)ov[1];
  }
  return mkobj(T_LIST, out);
}
BI(_re_compile) { ARGN(1, 2, "re.compile"); if (argv[0].t == T_PAT) return argv[0]; Pat *p = GC_MALLOC(sizeof(Pat)); p->pat = re_flags(pat_of(argv[0], "re.compile"), kwget(kw, "flags", ARG(1, NIL))); return (V){.t = T_PAT, .p = p}; }
static Str *pf(int argc, V *argv, KW *kw, int fi) { return re_flags(pat_of(argv[0], "re"), kwget(kw, "flags", ARG(fi, NIL))); }
BI(_re_match) { ARGN(2, 3, "re.match"); return re_do(pf(argc, argv, kw, 2), 1, argv[1], NIL, NIL); }
BI(_re_search) { ARGN(2, 3, "re.search"); return re_do(pf(argc, argv, kw, 2), 0, argv[1], NIL, NIL); }
BI(_re_fullmatch) { ARGN(2, 3, "re.fullmatch"); return re_do(pf(argc, argv, kw, 2), 2, argv[1], NIL, NIL); }
BI(_re_finditer) { ARGN(2, 3, "re.finditer"); return re_finditer(pf(argc, argv, kw, 2), argv[1]); }
BI(_re_escape) {
  ARGN(1, 1, "re.escape"); Str *s = argv[0].p; SB b; sb_init(&b);
  for (int64_t i = 0; i < s->n; i++) { uint32_t c = s->d[i]; if (c < 128 && !isalnum((int)c) && c != '_') sb_putc(&b, '\\'); sb_putc(&b, c); }
  return sb_done(&b);
}
static V meth_pat(V o, int mid, int argc, V *argv, KW *kw) {
  Str *pat = ((Pat *)o.p)->pat; V P = (V){.t = T_STR, .p = pat}; const char *n = mname(mid);
  if (!strcmp(n, "match") || !strcmp(n, "search") || !strcmp(n, "fullmatch")) {
    MARGS(1, 3); int anch = n[0] == 's' ? 0 : n[0] == 'f' ? 2 : 1;
    return re_do(pat, anch, argv[0], kwget(kw, "pos", ARG(1, NIL)), kwget(kw, "endpos", ARG(2, NIL)));
  }
  if (!strcmp(n, "findall")) { MARGS(1, 1); V a[2] = {argv[0], P}; return bi_findall(NULL, 2, a, NULL); }
  if (!strcmp(n, "finditer")) { MARGS(1, 1); return re_finditer(pat, argv[0]); }
  if (!strcmp(n, "sub")) { MARGS(2, 3); V c = kwget(kw, "count", ARG(2, I(0))); V a[4] = {argv[1], P, argv[0], c}; return bi_sub(NULL, 4, a, NULL); }
  if (!strcmp(n, "split")) { MARGS(1, 2); V a[3] = {P, argv[0], kwget(kw, "maxsplit", ARG(1, I(0)))}; return bi__re_split(NULL, 3, a, NULL); }
  if (!strcmp(n, "pattern")) return P;
  noattr(o, mid);
}
static int mgrp_index(Mat *m, V g) {
  if (g.t == T_STR) {
    Rx *r = rx_get(m->pat); Str *s = g.p; uint32_t nm[64]; int64_t L = s->n > 63 ? 63 : s->n;
    for (int64_t q = 0; q < L; q++) nm[q] = s->d[q]; nm[L] = 0;
    int k = pcre2_substring_number_from_name(r->re, (PCRE2_SPTR)nm); if (k < 0) rt_err("IndexError", "no such group"); return k;
  }
  int64_t k = i64(g); if (k < 0 || k > m->ng) rt_err("IndexError", "no such group"); return (int)k;
}
static V mgrp(Mat *m, int g, V dflt) { return m->ov[2 * g] == PCRE2_UNSET ? dflt : rx_grp(m->s, m->ov, g); }
V rt_match_item(V o, V g) { Mat *m = o.p; return mgrp(m, mgrp_index(m, g), NIL); }
static V meth_match(V o, int mid, int argc, V *argv, KW *kw) {
  Mat *m = o.p; const char *n = mname(mid);
  if (!strcmp(n, "group")) {
    if (argc == 0) return mgrp(m, 0, NIL);
    if (argc == 1) return mgrp(m, mgrp_index(m, argv[0]), NIL);
    V t = rt_newtuple(argc); for (int i = 0; i < argc; i++) AS_LIST(t)->d[i] = mgrp(m, mgrp_index(m, argv[i]), NIL); return t;
  }
  if (!strcmp(n, "groups")) { MARGS(0, 1); V d = kwget(kw, "default", ARG(0, NIL)); V t = rt_newtuple(m->ng); for (int g = 1; g <= m->ng; g++) AS_LIST(t)->d[g - 1] = mgrp(m, g, d); return t; }
  if (!strcmp(n, "groupdict")) {
    MARGS(0, 1); V d = kwget(kw, "default", ARG(0, NIL)); Rx *r = rx_get(m->pat); V out = rt_newdict();
    uint32_t cnt, esz; PCRE2_SPTR tab; pcre2_pattern_info(r->re, PCRE2_INFO_NAMECOUNT, &cnt); pcre2_pattern_info(r->re, PCRE2_INFO_NAMEENTRYSIZE, &esz); pcre2_pattern_info(r->re, PCRE2_INFO_NAMETABLE, &tab);
    for (uint32_t i = 0; i < cnt; i++) { PCRE2_SPTR e = tab + i * esz; int g = (int)e[0]; int64_t L = 0; while (e[1 + L]) L++; rt_setitem(out, rt_str_n((const uint32_t *)e + 1, L), mgrp(m, g, d)); }
    return out;
  }
  if (!strcmp(n, "start") || !strcmp(n, "end") || !strcmp(n, "span")) {
    MARGS(0, 1); int g = argc ? mgrp_index(m, argv[0]) : 0;
    int64_t a = m->ov[2 * g] == PCRE2_UNSET ? -1 : (int64_t)m->ov[2 * g], b = m->ov[2 * g] == PCRE2_UNSET ? -1 : (int64_t)m->ov[2 * g + 1];
    if (n[0] == 's' && n[1] == 't') return I(a); if (n[0] == 'e') return I(b); return rt_tuple_n(2, ARGS(I(a), I(b)));
  }
  if (!strcmp(n, "string")) return (V){.t = T_STR, .p = m->s};
  if (!strcmp(n, "pos")) return I(m->pos);
  if (!strcmp(n, "lastindex")) { for (int g = m->ng; g >= 1; g--) if (m->ov[2 * g] != PCRE2_UNSET) return I(g); return NIL; }
  noattr(o, mid);
}

/* bytes are modelled as lists of ints; threading only for the stack-size idiom: Thread(target=f).start() calls f */
BI(_bytearray) { (void)kw; if (argc == 0) return rt_newlist(0); if (argv[0].t == T_INT) { int64_t n = argv[0].i; V l = rt_newlist(n); for (int64_t i = 0; i < n; i++) rt_append(l, I(0)); return l; }
  if (argv[0].t == T_STR) { Str *s = argv[0].p; V l = rt_newlist(s->n); for (int64_t i = 0; i < s->n; i++) rt_append(l, I(s->d[i])); return l; }
  V a[1] = {argv[0]}; return bi_list(NULL, 1, a, NULL); }
BI(_thread) { (void)self; V f = kwget(kw, "target", ARG(0, NIL)); if (f.t != T_FUNC) rt_err("TypeError", "Thread(target=f) needs a function"); return f; }

/* Python `is`: same type and same value for scalars, same object otherwise (so 1 is True is false) */
static int same_obj(V a, V b) {
  if (a.t != b.t) return 0;
  switch (a.t) { case T_NIL: return 1; case T_BOOL: case T_INT: return a.i == b.i; case T_FLOAT: return a.f == b.f; case T_STR: return a.p == b.p || rt_eq(a, b); default: return a.p == b.p; }
}
BI(_is) { ARGN(2, 2, "is"); return B(same_obj(argv[0], argv[1])); }
BI(_isnot) { ARGN(2, 2, "is not"); return B(!same_obj(argv[0], argv[1])); }

/* ---- datetime (v4): date = ordinal day (0001-01-01 is 1), datetime = seconds since 0001-01-01 00:00, timedelta = seconds.
   No time zones and no microseconds. */
static int64_t ord_from_ymd(int64_t y, int64_t m, int64_t d) {
  if (m < 1 || m > 12) rt_err("ValueError", "month must be in 1..12");
  static const int dim[] = {31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31};
  int leap = (y % 4 == 0 && y % 100 != 0) || y % 400 == 0;
  if (d < 1 || d > dim[m - 1] + (m == 2 && leap)) rt_err("ValueError", "day is out of range for month");
  int64_t yy = y - (m <= 2); int64_t era = fdiv64(yy, 400); int64_t yoe = yy - era * 400;
  int64_t doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
  return era * 146097 + yoe * 365 + yoe / 4 - yoe / 100 + doy - 719468 + 719163;
}
static void ymd_from_ord(int64_t o, int64_t *Y, int64_t *M, int64_t *D) {
  int64_t z = o - 719163 + 719468; int64_t era = fdiv64(z, 146097); int64_t doe = z - era * 146097;
  int64_t yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
  int64_t y = yoe + era * 400, doy = doe - (365 * yoe + yoe / 4 - yoe / 100), mp = (5 * doy + 2) / 153;
  *D = doy - (153 * mp + 2) / 5 + 1; *M = mp < 10 ? mp + 3 : mp - 9; *Y = y + (*M <= 2);
}
#define DATE(o) ((V){.t = T_DATE, .i = (o)})
#define DTIME(x) ((V){.t = T_DTIME, .i = (x)})
#define TDELTA(x) ((V){.t = T_TDELTA, .i = (x)})
static int64_t secs_of(V v) { if (v.t == T_FLOAT) return (int64_t)llround(v.f); return i64(v); }
static void time_str_into(SB *b, V v) {
  char t[96]; int64_t Y, M, D;
  if (v.t == T_DATE) { ymd_from_ord(v.i, &Y, &M, &D); snprintf(t, 96, "%04lld-%02lld-%02lld", (long long)Y, (long long)M, (long long)D); }
  else if (v.t == T_DTIME) { int64_t o = fdiv64(v.i, 86400), r = v.i - o * 86400; ymd_from_ord(o + 1, &Y, &M, &D);
    snprintf(t, 96, "%04lld-%02lld-%02lld %02lld:%02lld:%02lld", (long long)Y, (long long)M, (long long)D, (long long)(r / 3600), (long long)(r / 60 % 60), (long long)(r % 60)); }
  else { int64_t d = fdiv64(v.i, 86400), r = v.i - d * 86400; char dd[48] = "";
    if (d) snprintf(dd, 48, "%lld day%s, ", (long long)d, (d == 1 || d == -1) ? "" : "s");
    snprintf(t, 96, "%s%lld:%02lld:%02lld", dd, (long long)(r / 3600), (long long)(r / 60 % 60), (long long)(r % 60)); }
  sb_puts(b, t);
}
static void time_repr_into(SB *b, V v) {
  char t[128]; int64_t Y, M, D;
  if (v.t == T_DATE) { ymd_from_ord(v.i, &Y, &M, &D); snprintf(t, 128, "datetime.date(%lld, %lld, %lld)", (long long)Y, (long long)M, (long long)D); }
  else if (v.t == T_DTIME) { int64_t o = fdiv64(v.i, 86400), r = v.i - o * 86400; ymd_from_ord(o + 1, &Y, &M, &D);
    snprintf(t, 128, "datetime.datetime(%lld, %lld, %lld, %lld, %lld%s", (long long)Y, (long long)M, (long long)D, (long long)(r / 3600), (long long)(r / 60 % 60), r % 60 ? "" : ")");
    if (r % 60) { char u[16]; snprintf(u, 16, ", %lld)", (long long)(r % 60)); strcat(t, u); } }
  else { int64_t d = fdiv64(v.i, 86400), r = v.i - d * 86400;
    if (!v.i) strcpy(t, "datetime.timedelta(0)");
    else if (!r) snprintf(t, 128, "datetime.timedelta(days=%lld)", (long long)d);
    else if (!d) snprintf(t, 128, "datetime.timedelta(seconds=%lld)", (long long)r);
    else snprintf(t, 128, "datetime.timedelta(days=%lld, seconds=%lld)", (long long)d, (long long)r); }
  sb_puts(b, t);
}
V rt_time_op(char op, V a, V b) {
  const char *on = op == '+' ? "+" : op == '-' ? "-" : op == '*' ? "*" : op == '/' ? "/" : "//";
  if (op == '+') {
    if (b.t == T_TDELTA && a.t != T_TDELTA) { V t = a; a = b; b = t; }  /* td + x */
    if (a.t == T_TDELTA && b.t == T_TDELTA) return TDELTA(a.i + b.i);
    if (a.t == T_TDELTA && b.t == T_DATE) return DATE(b.i + fdiv64(a.i, 86400));
    if (a.t == T_TDELTA && b.t == T_DTIME) return DTIME(b.i + a.i);
  } else if (op == '-') {
    if (a.t == b.t && a.t == T_DATE) return TDELTA((a.i - b.i) * 86400);
    if (a.t == b.t && (a.t == T_DTIME || a.t == T_TDELTA)) return TDELTA(a.i - b.i);
    if (b.t == T_TDELTA && a.t == T_DATE) return DATE(a.i - fdiv64(b.i, 86400));
    if (b.t == T_TDELTA && a.t == T_DTIME) return DTIME(a.i - b.i);
  } else if (op == '*') {
    if (b.t == T_TDELTA) { V t = a; a = b; b = t; }
    if (a.t == T_TDELTA && (b.t == T_INT || b.t == T_BOOL)) return TDELTA(a.i * b.i);
    if (a.t == T_TDELTA && b.t == T_FLOAT) return TDELTA((int64_t)llround(a.i * b.f));
  } else if (a.t == T_TDELTA) {
    if (b.t == T_TDELTA) { if (!b.i) rt_err("ZeroDivisionError", "division by zero"); return op == '/' ? FL((double)a.i / b.i) : I(fdiv64(a.i, b.i)); }
    if (b.t == T_INT) { if (!b.i) rt_err("ZeroDivisionError", "division by zero"); return TDELTA(op == '/' ? (int64_t)llround((double)a.i / b.i) : fdiv64(a.i, b.i)); }
  }
  rt_err("TypeError", "unsupported operand type(s) for %s: '%s' and '%s'", on, rt_tname(a), rt_tname(b));
}
BI(_date) { (void)self; V y = kwget(kw, "year", ARG(0, NIL)), m = kwget(kw, "month", ARG(1, NIL)), d = kwget(kw, "day", ARG(2, NIL));
  if (y.t == T_NIL || m.t == T_NIL || d.t == T_NIL) rt_err("TypeError", "date(year, month, day) needs three integers");
  return DATE(ord_from_ymd(i64(y), i64(m), i64(d))); }
BI(_datetime) { (void)self; V y = kwget(kw, "year", ARG(0, NIL)), m = kwget(kw, "month", ARG(1, NIL)), d = kwget(kw, "day", ARG(2, NIL));
  if (y.t == T_NIL || m.t == T_NIL || d.t == T_NIL) rt_err("TypeError", "datetime(year, month, day, hour=0, minute=0, second=0)");
  int64_t h = i64(kwget(kw, "hour", ARG(3, I(0)))), mi = i64(kwget(kw, "minute", ARG(4, I(0)))), se = i64(kwget(kw, "second", ARG(5, I(0))));
  if (h < 0 || h > 23 || mi < 0 || mi > 59 || se < 0 || se > 59) rt_err("ValueError", "hour, minute or second out of range");
  return DTIME((ord_from_ymd(i64(y), i64(m), i64(d)) - 1) * 86400 + h * 3600 + mi * 60 + se); }
BI(_timedelta) { (void)self; static const char *nm[] = {"days", "seconds", "microseconds", "milliseconds", "minutes", "hours", "weeks"};
  static const double mul[] = {86400, 1, 1e-6, 1e-3, 60, 3600, 604800}; double tot = 0; int64_t itot = 0; int fl = 0;
  for (int k = 0; k < 7; k++) { V x = kwget(kw, nm[k], ARG(k, I(0))); if (x.t == T_FLOAT || k == 2 || k == 3) { fl = 1; tot += tofloat(x) * mul[k]; } else itot += i64(x) * (int64_t)mul[k]; }
  return TDELTA(itot + (fl ? (int64_t)llround(tot) : 0)); }
BI(_d_fromord) { ARGN(1, 1, "date.fromordinal"); return DATE(i64(argv[0])); }
static int64_t num_at(Str *s, int64_t *i, int w) { int64_t v = 0, k = 0; while (*i < s->n && k < w && s->d[*i] >= '0' && s->d[*i] <= '9') { v = v * 10 + (s->d[*i] - '0'); (*i)++; k++; } if (!k) rt_err("ValueError", "invalid isoformat string"); return v; }
static V iso_parse(Str *s, int want_dt) {
  int64_t i = 0, y = num_at(s, &i, 4); if (i < s->n && s->d[i] == '-') i++; int64_t m = num_at(s, &i, 2); if (i < s->n && s->d[i] == '-') i++; int64_t d = num_at(s, &i, 2);
  int64_t o = ord_from_ymd(y, m, d), h = 0, mi = 0, se = 0;
  if (i < s->n && (s->d[i] == 'T' || s->d[i] == ' ')) { i++; h = num_at(s, &i, 2); if (i < s->n && s->d[i] == ':') { i++; mi = num_at(s, &i, 2); } if (i < s->n && s->d[i] == ':') { i++; se = num_at(s, &i, 2); } }
  return want_dt ? DTIME((o - 1) * 86400 + h * 3600 + mi * 60 + se) : DATE(o);
}
BI(_d_fromiso) { ARGN(1, 1, "date.fromisoformat"); return iso_parse(argv[0].p, 0); }
BI(_dt_fromiso) { ARGN(1, 1, "datetime.fromisoformat"); return iso_parse(argv[0].p, 1); }
static const char *WDN[] = {"Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"};
static const char *MON[] = {"January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"};
static V strftime_tm(V v, Str *f) {
  int64_t secs = v.t == T_DATE ? (v.i - 1) * 86400 : v.i, o = fdiv64(secs, 86400) + 1, r = secs - (o - 1) * 86400, Y, M, D; ymd_from_ord(o, &Y, &M, &D);
  SB b; sb_init(&b); char t[64];
  for (int64_t i = 0; i < f->n; i++) {
    uint32_t c = f->d[i]; if (c != '%' || i + 1 >= f->n) { sb_putc(&b, c); continue; }
    c = f->d[++i]; t[0] = 0;
    switch (c) {
    case 'Y': snprintf(t, 64, "%04lld", (long long)Y); break; case 'y': snprintf(t, 64, "%02lld", (long long)(Y % 100)); break;
    case 'm': snprintf(t, 64, "%02lld", (long long)M); break; case 'd': snprintf(t, 64, "%02lld", (long long)D); break;
    case 'H': snprintf(t, 64, "%02lld", (long long)(r / 3600)); break; case 'M': snprintf(t, 64, "%02lld", (long long)(r / 60 % 60)); break;
    case 'S': snprintf(t, 64, "%02lld", (long long)(r % 60)); break;
    case 'I': snprintf(t, 64, "%02lld", (long long)((r / 3600 + 11) % 12 + 1)); break; case 'p': strcpy(t, r / 3600 < 12 ? "AM" : "PM"); break;
    case 'A': strcpy(t, WDN[(o + 6) % 7]); break; case 'a': snprintf(t, 64, "%.3s", WDN[(o + 6) % 7]); break;
    case 'B': strcpy(t, MON[M - 1]); break; case 'b': snprintf(t, 64, "%.3s", MON[M - 1]); break;
    case 'j': snprintf(t, 64, "%03lld", (long long)(o - ord_from_ymd(Y, 1, 1) + 1)); break;
    case 'w': snprintf(t, 64, "%lld", (long long)((o % 7))); break; case 'u': snprintf(t, 64, "%lld", (long long)((o + 6) % 7 + 1)); break;
    case '%': strcpy(t, "%"); break;
    default: rt_err("ValueError", "strftime: %%%c is not supported", (char)c);
    }
    sb_puts(&b, t);
  }
  return sb_done(&b);
}
BI(_dt_strptime) {  /* %Y %m %d %H %M %S %y %b %B %j and literal text */
  ARGN(2, 2, "datetime.strptime"); Str *s = argv[0].p, *f = argv[1].p; int64_t i = 0, Y = 1900, M = 1, D = 1, h = 0, mi = 0, se = 0;
  for (int64_t k = 0; k < f->n; k++) {
    uint32_t c = f->d[k];
    if (c != '%' || k + 1 >= f->n) { if (i >= s->n || s->d[i] != c) rt_err("ValueError", "time data does not match format"); i++; continue; }
    c = f->d[++k];
    switch (c) {
    case 'Y': Y = num_at(s, &i, 4); break; case 'y': Y = num_at(s, &i, 2); Y += Y < 69 ? 2000 : 1900; break;
    case 'm': M = num_at(s, &i, 2); break; case 'd': D = num_at(s, &i, 2); break;
    case 'H': h = num_at(s, &i, 2); break; case 'M': mi = num_at(s, &i, 2); break; case 'S': se = num_at(s, &i, 2); break;
    case 'b': case 'B': { int found = 0; for (int q = 0; q < 12 && !found; q++) { size_t L = c == 'b' ? 3 : strlen(MON[q]); if (i + (int64_t)L > s->n) continue; int ok = 1; for (size_t z = 0; z < L; z++) if (tolower((int)s->d[i + z]) != tolower(MON[q][z])) ok = 0; if (ok) { M = q + 1; i += L; found = 1; } } if (!found) rt_err("ValueError", "time data does not match format"); break; }
    case '%': if (i >= s->n || s->d[i] != '%') rt_err("ValueError", "time data does not match format"); i++; break;
    default: rt_err("ValueError", "strptime: %%%c is not supported", (char)c);
    }
  }
  if (i != s->n) rt_err("ValueError", "unconverted data remains");
  return DTIME((ord_from_ymd(Y, M, D) - 1) * 86400 + h * 3600 + mi * 60 + se);
}
BI(_monthrange) { ARGN(2, 2, "calendar.monthrange"); int64_t y = i64(argv[0]), m = i64(argv[1]); int64_t o = ord_from_ymd(y, m, 1);
  int64_t n = (m == 12 ? ord_from_ymd(y + 1, 1, 1) : ord_from_ymd(y, m + 1, 1)) - o; return rt_tuple_n(2, ARGS(I((o + 6) % 7), I(n))); }
BI(_isleap) { ARGN(1, 1, "calendar.isleap"); int64_t y = i64(argv[0]); return B((y % 4 == 0 && y % 100 != 0) || y % 400 == 0); }
BI(_weekday3) { ARGN(3, 3, "calendar.weekday"); return I((ord_from_ymd(i64(argv[0]), i64(argv[1]), i64(argv[2])) + 6) % 7); }
static V meth_time(V o, int mid, int argc, V *argv, KW *kw) {
  const char *n = mname(mid); int64_t Y, M, D, secs = o.t == T_DATE ? (o.i - 1) * 86400 : o.i, od = fdiv64(secs, 86400) + 1, r = secs - (od - 1) * 86400;
  if (o.t == T_TDELTA) {
    if (!strcmp(n, "days")) return I(fdiv64(o.i, 86400));
    if (!strcmp(n, "seconds")) return I(o.i - fdiv64(o.i, 86400) * 86400);
    if (!strcmp(n, "microseconds")) return I(0);
    if (!strcmp(n, "total_seconds")) return FL((double)o.i);
    noattr(o, mid);
  }
  ymd_from_ord(od, &Y, &M, &D);
  if (!strcmp(n, "year")) return I(Y); if (!strcmp(n, "month")) return I(M); if (!strcmp(n, "day")) return I(D);
  if (!strcmp(n, "weekday")) return I((od + 6) % 7); if (!strcmp(n, "isoweekday")) return I((od + 6) % 7 + 1);
  if (!strcmp(n, "toordinal")) return I(od);
  if (!strcmp(n, "strftime")) { MARGS(1, 1); return strftime_tm(o, argv[0].p); }
  if (!strcmp(n, "isoformat")) { SB b; sb_init(&b); time_str_into(&b, o); V t = sb_done(&b); if (o.t == T_DTIME) AS_STR(t)->d[10] = 'T'; return t; }
  if (!strcmp(n, "isocalendar")) {
    int64_t wd = (od + 6) % 7, th = od - wd + 3, ty, tm, tdd; ymd_from_ord(th, &ty, &tm, &tdd);
    return rt_tuple_n(3, ARGS(I(ty), I((th - ord_from_ymd(ty, 1, 1)) / 7 + 1), I(wd + 1)));
  }
  if (!strcmp(n, "replace")) {
    int64_t y2 = i64(kwget(kw, "year", ARG(0, I(Y)))), m2 = i64(kwget(kw, "month", ARG(1, I(M)))), d2 = i64(kwget(kw, "day", ARG(2, I(D))));
    int64_t o2 = ord_from_ymd(y2, m2, d2);
    if (o.t == T_DATE) return DATE(o2);
    int64_t h = i64(kwget(kw, "hour", ARG(3, I(r / 3600)))), mi = i64(kwget(kw, "minute", ARG(4, I(r / 60 % 60)))), se = i64(kwget(kw, "second", ARG(5, I(r % 60))));
    return DTIME((o2 - 1) * 86400 + h * 3600 + mi * 60 + se);
  }
  if (o.t == T_DTIME) {
    if (!strcmp(n, "hour")) return I(r / 3600); if (!strcmp(n, "minute")) return I(r / 60 % 60); if (!strcmp(n, "second")) return I(r % 60);
    if (!strcmp(n, "microsecond")) return I(0);
    if (!strcmp(n, "date")) return DATE(od);
  }
  noattr(o, mid);
}
BI(_apply) { (void)self; if (argc != 2) rt_err("TypeError", "f(*args) needs one list"); List *l = AS_LIST(argv[1]); return rt_call(argv[0], (int)l->n, l->d, kw); }

/* exception classes: built-in hierarchy plus class X(Parent): pass */
static const char *EXC_TAB[][2] = {{"Exception", "BaseException"}, {"ArithmeticError", "Exception"}, {"ZeroDivisionError", "ArithmeticError"}, {"OverflowError", "ArithmeticError"},
  {"LookupError", "Exception"}, {"IndexError", "LookupError"}, {"KeyError", "LookupError"}, {"ValueError", "Exception"}, {"UnicodeDecodeError", "ValueError"}, {"JSONDecodeError", "ValueError"},
  {"TypeError", "Exception"}, {"RuntimeError", "Exception"}, {"RecursionError", "RuntimeError"}, {"NotImplementedError", "RuntimeError"}, {"AssertionError", "Exception"},
  {"AttributeError", "Exception"}, {"NameError", "Exception"}, {"StopIteration", "Exception"}, {"EOFError", "Exception"}, {"OSError", "Exception"}, {"IOError", "Exception"}, {"TernError", "Exception"}};
static const char *uexc[256][2]; static int n_uexc;
void rt_exc_register(const char *name, const char *parent) { if (n_uexc < 256) { uexc[n_uexc][0] = name; uexc[n_uexc][1] = parent; n_uexc++; } }
static const char *exc_parent(const char *t) {
  for (int i = n_uexc - 1; i >= 0; i--) if (!strcmp(uexc[i][0], t)) return uexc[i][1];
  for (size_t i = 0; i < sizeof EXC_TAB / sizeof EXC_TAB[0]; i++) if (!strcmp(EXC_TAB[i][0], t)) return EXC_TAB[i][1];
  return strcmp(t, "BaseException") ? "Exception" : NULL;
}
int rt_exc_match(const char *cls) {
  if (!strcmp(cls, "BaseException")) return 1;
  for (const char *t = rt_exc_type ? rt_exc_type : "Exception"; t; t = exc_parent(t)) if (!strcmp(t, cls)) return 1;
  return 0;
}
void rt_raise(const char *type, V msg) { V m = msg.t == T_STR ? msg : rt_str(msg); rt_err(type, "%s", s_utf8(AS_STR(m), NULL)); }
void rt_err_v(const char *type, V msgv);
void rt_raise_val(V v) {  /* raise e (an exception object, an exception class, or any value) */
  if (v.t == T_CLS) v = rt_call(v, 0, NULL, NULL);
  if (obj_isexc(v)) rt_err_v(obj_tname(v), v);
  rt_raise(rt_exc_type ? rt_exc_type : "Exception", rt_str(v));
}
void rt_reraise(void) {
  if (rt_exc_msg.t == T_OBJ) rt_err_v(rt_exc_type ? rt_exc_type : "Exception", rt_exc_msg); rt_raise(rt_exc_type ? rt_exc_type : "Exception", rt_exc_msg.t == T_STR ? rt_exc_msg : rt_cstr("")); }
BI(finditer) {  /* s.finditer(re): re.finditer(re, s) as a list of match objects */
  if (argc && argv[0].t == T_PAT) return meth_pat(argv[0], rt_mid("finditer"), argc - 1, argv + 1, kw);
  ARGN(2, 2, "finditer"); if (argv[0].t != T_STR) rt_err("TypeError", "finditer(s, pattern) needs a string");
  return re_finditer(pf(1, argv + 1, NULL, 2), argv[0]);
}
