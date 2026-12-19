"""ti: Tern items, a prototype code store where the unit is an item, not a file.

A program is a set of items in a SQLite database. Each item is one top-level definition
(function, constant, class, or a loose statement) with its leading comments, a stable name,
an order key, tags, a content hash, computed dependencies and its own history.
Files exist only as views: `export` writes the whole program, `pack` writes the context an
agent needs to change one item.

  python items/ti.py [--db PATH] COMMAND ...
  import FILE            replace the store with the items of FILE (round-trips byte for byte;
                         items are stored with LF, export restores the file's line endings)
  export                 the whole program, items in order
  ls [-k KIND] [-t TAG]  name, kind, lines, tags
  show NAME...           item text
  deps NAME / callers NAME
  pack NAME [-c]         NAME, everything it depends on (transitively), with -c its callers too
  grep REGEX             items whose text matches
  put NAME [--after X]   replace (or add) NAME with text from stdin
  rm NAME
  log NAME               the item's history
  stats                  sizes, and pack size against the whole program
"""
import argparse, hashlib, os, re, sqlite3, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB = os.environ.get("TERN_ITEMS", os.path.join(HERE, "ternc.db"))
STEP = 1024.0

SCHEMA = """
create table if not exists items(name text primary key, kind text, ord real, text text, tail text, hash text, updated real);
create table if not exists tags(name text, tag text);
create table if not exists deps(src text, dst text);
create table if not exists history(name text, ts real, hash text, text text);
create table if not exists meta(k text primary key, v text);
create index if not exists deps_dst on deps(dst);
create index if not exists hist_name on history(name);
"""

R_FN = re.compile(r"^(?:memo\s+)?([A-Za-z_]\w*)\s*\(.*\)\s*=(?![=])")
R_DEF = re.compile(r"^(?:def|class)\s+([A-Za-z_]\w*)")
R_VAR = re.compile(r"^([A-Za-z_]\w*)\s*=(?![=])")
R_SECTION = re.compile(r"^#\s*-{4,}\s*(.+?)\s*$")
R_STR = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'')
R_ID = re.compile(r"[A-Za-z_]\w*")


def lines_of(src):
    parts = src.split("\n")
    out = [p + "\n" for p in parts[:-1]]
    if parts[-1]:
        out.append(parts[-1])
    return out


def classify(line):
    for r, kind in ((R_DEF, None), (R_FN, "fn"), (R_VAR, "var")):
        m = r.match(line)
        if m:
            if kind is None:
                kind = "class" if line.startswith("class") else "fn"
            return m.group(1), kind
    return None, "stmt"


def is_start(line):
    """A top-level line that begins a new item (not a comment, blank or continuation)."""
    return bool(line) and not line[0].isspace() and line[0] not in "#)]}"


def split_items(src):
    """Split source into items. An item owns its leading comment lines; blank lines and
    comments separated from the next item by a blank line stay with the item before."""
    ls = lines_of(src)
    starts = [i for i, l in enumerate(ls) if is_start(l)]
    cuts = []
    for s in starts:
        j = s
        while j > 0 and ls[j - 1].startswith("#"):
            j -= 1
        cuts.append(j)
    if not cuts or cuts[0] != 0:
        cuts.insert(0, 0)
    cuts.append(len(ls))
    items, section, n_stmt, seen = [], None, 0, {}
    for a, b in zip(cuts, cuts[1:]):
        chunk = ls[a:b]
        head = next((l for l in chunk if is_start(l)), None)
        for l in chunk:
            m = R_SECTION.match(l)
            if m:
                section = m.group(1)
        if head is None:
            name, kind = "_header", "doc"
        else:
            name, kind = classify(head)
            if name is None:
                n_stmt += 1
                name = "_stmt%d" % n_stmt
        if name in seen:
            seen[name] += 1
            name = "%s#%d" % (name, seen[name])
        else:
            seen[name] = 1
        body = "".join(chunk)
        text = body.rstrip("\n") + "\n" if body.strip() else body
        items.append((name, kind, text, body[len(text):], [section] if section else []))
    return items


def idents(text):
    code = "\n".join(l.split("#", 1)[0] for l in R_STR.sub('""', text).split("\n"))
    return set(R_ID.findall(code))


def open_db(path):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db


def h(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def base(name):
    return name.split("#", 1)[0]


def recompute_deps(db):
    rows = db.execute("select name, text from items").fetchall()
    by_base = {}
    for n, _ in rows:
        by_base.setdefault(base(n), []).append(n)
    db.execute("delete from deps")
    for n, t in rows:
        for i in idents(t):
            for dst in by_base.get(i, []):
                if dst != n:
                    db.execute("insert into deps values (?, ?)", (n, dst))


def save(db, name, kind, ord_, text, tail, tags, now):
    db.execute("insert or replace into items values (?, ?, ?, ?, ?, ?, ?)", (name, kind, ord_, text, tail, h(text), now))
    db.execute("delete from tags where name = ?", (name,))
    for t in tags:
        db.execute("insert into tags values (?, ?)", (name, t))
    db.execute("insert into history values (?, ?, ?, ?)", (name, now, h(text), text))


def read_src(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8")


def cmd_import(db, a):
    src = read_src(a.file)
    eol = "\r\n" if "\r\n" in src else "\n"
    src = src.replace("\r\n", "\n") if eol == "\r\n" else src
    for t in ("items", "tags", "deps", "history", "meta"):
        db.execute("delete from " + t)
    now = time.time()
    for k, (name, kind, text, tail, tags) in enumerate(split_items(src)):
        save(db, name, kind, (k + 1) * STEP, text, tail, tags, now)
    db.execute("insert into meta values ('eol', ?)", (eol,))
    recompute_deps(db)
    db.commit()
    ok = export_text(db) == src
    print("%d items from %s; round trip %s" % (k + 1, a.file, "identical" if ok else "DIFFERS"))
    return 0 if ok else 1


def export_text(db):
    return "".join(t + g for t, g in db.execute("select text, tail from items order by ord"))


def write_out(s):
    sys.stdout.buffer.write(s.encode("utf-8"))


def need(db, name):
    r = db.execute("select name from items where name = ?", (name,)).fetchone()
    if not r:
        sys.exit("ti: no item %r" % name)
    return name


def cmd_export(db, a):
    r = db.execute("select v from meta where k = 'eol'").fetchone()
    out = export_text(db)
    write_out(out.replace("\n", r[0]) if r and r[0] != "\n" else out)


def cmd_ls(db, a):
    q = "select i.name, i.kind, i.text, group_concat(t.tag) from items i left join tags t on t.name = i.name"
    q += " group by i.name order by i.ord"
    for n, k, t, tg in db.execute(q):
        if a.k and k != a.k or a.t and a.t not in (tg or "").split(","):
            continue
        print("%-24s %-5s %4d  %s" % (n, k, t.count("\n"), tg or ""))


def cmd_show(db, a):
    for n in a.names:
        need(db, n)
        write_out(db.execute("select text from items where name = ?", (n,)).fetchone()[0])


def cmd_deps(db, a):
    for (d,) in db.execute("select dst from deps where src = ? order by dst", (need(db, a.name),)):
        print(d)


def cmd_callers(db, a):
    for (d,) in db.execute("select src from deps where dst = ? order by src", (need(db, a.name),)):
        print(d)


def closure(db, name, callers):
    seen, todo = {name}, [name]
    while todo:
        n = todo.pop()
        for (d,) in db.execute("select dst from deps where src = ?", (n,)):
            if d not in seen:
                seen.add(d)
                todo.append(d)
    if callers:
        seen |= {s for (s,) in db.execute("select src from deps where dst = ?", (name,))}
    return seen


def pack_text(db, name, callers):
    names = closure(db, name, callers)
    rows = db.execute("select name, text, tail from items order by ord").fetchall()
    return "".join(t + g for n, t, g in rows if n in names)


def cmd_pack(db, a):
    write_out(pack_text(db, need(db, a.name), a.c))


def cmd_grep(db, a):
    r = re.compile(a.regex)
    for n, t in db.execute("select name, text from items order by ord"):
        if r.search(t):
            print(n)


def cmd_put(db, a):
    text = sys.stdin.buffer.read().decode("utf-8").replace("\r\n", "\n").rstrip("\n") + "\n"
    row = db.execute("select kind, ord, tail from items where name = ?", (a.name,)).fetchone()
    tags = [t for (t,) in db.execute("select tag from tags where name = ?", (a.name,))]
    if row:
        kind, ord_, tail = row
    else:
        if a.after:
            o = db.execute("select ord from items where name = ?", (need(db, a.after),)).fetchone()[0]
            nxt = db.execute("select min(ord) from items where ord > ?", (o,)).fetchone()[0]
            ord_ = (o + nxt) / 2 if nxt is not None else o + STEP
            tags = [t for (t,) in db.execute("select tag from tags where name = ?", (a.after,))]
        else:
            ord_ = (db.execute("select max(ord) from items").fetchone()[0] or 0) + STEP
        head = next((l for l in lines_of(text) if is_start(l)), "")
        kind = classify(head)[1] if head else "doc"
        tail = "\n"
    save(db, a.name, kind, ord_, text, tail, tags, time.time())
    recompute_deps(db)
    db.commit()
    print("%s %s" % ("updated" if row else "added", a.name))


def cmd_rm(db, a):
    need(db, a.name)
    users = [s for (s,) in db.execute("select src from deps where dst = ?", (a.name,))]
    for t in ("items", "tags"):
        db.execute("delete from %s where name = ?" % t, (a.name,))
    db.execute("insert into history values (?, ?, ?, ?)", (a.name, time.time(), "", ""))
    recompute_deps(db)
    db.commit()
    print("removed %s%s" % (a.name, "; still used by: " + " ".join(users) if users else ""))


def cmd_log(db, a):
    for ts, hs, t in db.execute("select ts, hash, text from history where name = ? order by ts", (a.name,)):
        print("%s  %s  %d lines" % (time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts)), hs or "(removed)", t.count("\n")))


def token_counter():
    try:
        sys.path.insert(0, os.path.join(HERE, "..", "tools"))
        import tok
        return tok.count, "tokens"
    except Exception:
        return (lambda s: len(s)), "chars"


def cmd_stats(db, a):
    count, unit = token_counter()
    whole = export_text(db)
    total = count(whole)
    rows = db.execute("select name, kind from items where kind != 'doc' order by ord").fetchall()
    fns = [n for n, k in rows if k == "fn"]
    sizes = sorted((count(pack_text(db, n, False)), n) for n in fns)
    sizes_c = sorted(count(pack_text(db, n, True)) for n in fns)
    med = lambda xs: xs[len(xs) // 2]
    print("items %d (fn %d), whole program %d %s" % (len(rows), len(fns), total, unit))
    print("pack (item + transitive deps): median %d, max %d (%s) %s" % (med(sizes)[0], sizes[-1][0], sizes[-1][1], unit))
    print("pack with callers:             median %d, max %d %s" % (med(sizes_c), sizes_c[-1], unit))
    print("median pack is %.1f%% of the whole program" % (100.0 * med(sizes)[0] / total))


def main(argv=None):
    p = argparse.ArgumentParser(prog="ti", description="Tern items: code stored as items, not files.")
    p.add_argument("--db", default=DEFAULT_DB)
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("import").add_argument("file")
    sp.add_parser("export")
    x = sp.add_parser("ls"); x.add_argument("-k"); x.add_argument("-t")
    sp.add_parser("show").add_argument("names", nargs="+")
    sp.add_parser("deps").add_argument("name")
    sp.add_parser("callers").add_argument("name")
    x = sp.add_parser("pack"); x.add_argument("name"); x.add_argument("-c", action="store_true")
    sp.add_parser("grep").add_argument("regex")
    x = sp.add_parser("put"); x.add_argument("name"); x.add_argument("--after")
    sp.add_parser("rm").add_argument("name")
    sp.add_parser("log").add_argument("name")
    sp.add_parser("stats")
    a = p.parse_args(argv)
    db = open_db(a.db)
    return globals()["cmd_" + a.cmd](db, a) or 0


if __name__ == "__main__":
    sys.exit(main())
