"""ti: Tern items. A project is one SQLite database; files and folders are only views.

The database is the project (what git used to call the repository). Every source file is
stored in it: Tern and Python files are split into items (one top-level definition each,
with its leading comments), other files are one item each. Contents are content-addressed
and compressed. Version control lives in the same database: commits are snapshots of
items. Git only carries the database and a few published files (README, license, this
tool) between machines.

  python ti.py [--db PATH] COMMAND ...        (default db: $TERN_DB, else tern.db here or above)

  reading   files [GLOB]          paths with sizes
            ls [GLOB] [-k KIND] [-t TAG]
            show REF...           item text (REF = name, path:name, or a path for the whole file)
            deps REF / callers REF
            pack REF [-c]         REF plus everything it depends on, -c adds its callers
            grep REGEX [GLOB] [--all]
  writing   put REF [--after REF] new text of one item from stdin (new item: REF = path:name)
            write PATH            whole file from stdin (split into items again)
            rm REF / mv PATH NEWPATH
  versions  commit -m MSG / status / log [-n N] / diff [FROM] [TO] [--glob GLOB] / checkout ID
  views     export -o DIR [GLOB...] / export PATH (to stdout)
            publish DIR           write the published files (meta 'publish': {"path or dir/": "target"}) into DIR
            meta KEY [VALUE]      read or set a project setting
  setup     import-git [--rev REV] [--history] [--exclude GLOB]...
            stats
"""
import argparse, difflib, fnmatch, hashlib, json, os, re, sqlite3, subprocess, sys, time, zlib

SCHEMA = """
create table if not exists blobs(hash text primary key, z blob);
create table if not exists items(id integer primary key, path text, name text, kind text, ord real,
  hash text, tail text, unique(path, name));
create table if not exists tags(id integer, tag text);
create table if not exists deps(src integer, dst integer);
create table if not exists commits(id integer primary key, parent integer, ts real, author text, msg text);
create table if not exists snap(cid integer, path text, name text, kind text, ord real, hash text, tail text);
create table if not exists meta(k text primary key, v text);
create index if not exists i_path on items(path);
create index if not exists d_src on deps(src);
create index if not exists d_dst on deps(dst);
create index if not exists t_id on tags(id);
create index if not exists s_cid on snap(cid);
"""
STEP = 1024.0
SPLIT = (".tn", ".py")
WHOLE = "*"  # name of the single item of a file that is not split

R_FN = re.compile(r"^(?:memo\s+)?([A-Za-z_]\w*)\s*\(.*\)\s*=(?![=])")
R_DEF = re.compile(r"^(?:async\s+)?(def|class)\s+([A-Za-z_]\w*)")
R_VAR = re.compile(r"^([A-Za-z_]\w*)\s*(?::[^=]*)?=(?![=])")
R_CONT = re.compile(r"^(else|elif|except|finally)\b")
R_SECTION = re.compile(r"^#\s*-{4,}\s*(.+?)\s*$")
R_STR = re.compile(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\'|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'')
R_ID = re.compile(r"[A-Za-z_]\w*")


# ---------------------------------------------------------------- store

def find_db():
    if os.environ.get("TERN_DB"):
        return os.environ["TERN_DB"]
    d = os.getcwd()
    while True:
        p = os.path.join(d, "tern.db")
        if os.path.exists(p):
            return p
        up = os.path.dirname(d)
        if up == d:
            return os.path.join(os.getcwd(), "tern.db")
        d = up


def open_db(path):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db


def put_blob(db, data):
    h = hashlib.sha256(data).hexdigest()[:32]
    db.execute("insert or ignore into blobs values (?, ?)", (h, zlib.compress(data, 9)))
    return h


_cache = {}


def blob(db, h):
    if h not in _cache:
        r = db.execute("select z from blobs where hash = ?", (h,)).fetchone()
        _cache[h] = zlib.decompress(r[0]) if r else b""
    return _cache[h]


def meta(db, k, default=None):
    r = db.execute("select v from meta where k = ?", (k,)).fetchone()
    return r[0] if r else default


def set_meta(db, k, v):
    db.execute("insert or replace into meta values (?, ?)", (k, v))


def out(b):
    sys.stdout.buffer.write(b if isinstance(b, bytes) else b.encode("utf-8"))


def in_glob(p, g):
    return fnmatch.fnmatch(p, g) or p.startswith(g.rstrip("/") + "/")


# ---------------------------------------------------------------- splitting

def lines_of(s):
    parts = s.split("\n")
    r = [p + "\n" for p in parts[:-1]]
    if parts[-1]:
        r.append(parts[-1])
    return r


def scan(lines):
    """For each line: is it at top level (no open bracket or triple-quoted string before it)?"""
    depth, tq, res = 0, None, []
    for l in lines:
        res.append(depth == 0 and tq is None)
        i, n = 0, len(l)
        while i < n:
            if tq:
                j = l.find(tq, i)
                if j < 0:
                    break
                tq, i = None, j + 3
                continue
            c = l[i]
            if c == "#":
                break
            if l.startswith('"""', i) or l.startswith("'''", i):
                tq, i = l[i:i + 3], i + 3
                continue
            if c in "\"'":
                i += 1
                while i < n and l[i] != c and l[i] != "\n":
                    i += 2 if l[i] == "\\" else 1
                i += 1
                continue
            if c in "([{":
                depth += 1
            elif c in ")]}":
                depth = max(0, depth - 1)
            i += 1
    return res


def is_start(l, top):
    return top and bool(l.strip()) and not l[0].isspace() and l[0] not in "#)]}" and not R_CONT.match(l)


def classify(line):
    m = R_DEF.match(line)
    if m:
        return m.group(2), m.group(1) if m.group(1) == "class" else "fn"
    m = R_FN.match(line)
    if m:
        return m.group(1), "fn"
    m = R_VAR.match(line)
    if m:
        return m.group(1), "var"
    return None, "stmt"


def split_tail(chunk):
    k = len(chunk)
    while k > 0 and not chunk[k - 1].strip():
        k -= 1
    if k == 0:
        return "".join(chunk), ""
    return "".join(chunk[:k]), "".join(chunk[k:])


def split_text(src):
    """[(name, kind, text, tail, tags)] whose text+tail concatenate back to src exactly."""
    ls = lines_of(src)
    tops = scan(ls)
    starts, prev_dec = [], False
    for i, l in enumerate(ls):
        if is_start(l, tops[i]):
            if not prev_dec:
                starts.append(i)
            prev_dec = l.startswith("@")
    cuts = []
    for s in starts:
        j = s
        while j > 0 and ls[j - 1].startswith("#") and tops[j - 1]:
            j -= 1
        cuts.append(j)
    if not cuts or cuts[0] != 0:
        cuts.insert(0, 0)
    cuts.append(len(ls))
    items, section, n_stmt, seen = [], None, 0, {}
    for a, b in zip(cuts, cuts[1:]):
        chunk = ls[a:b]
        for l in chunk:
            m = R_SECTION.match(l)
            if m:
                section = m.group(1)
        head = next((l for k, l in enumerate(chunk) if is_start(l, tops[a + k]) and not l.startswith("@")), None)
        if head is None:
            name, kind = "_header" if a == 0 else "_doc", "doc"
        else:
            name, kind = classify(head)
            if name is None:
                n_stmt += 1
                name = "_stmt%d" % n_stmt
        seen[name] = seen.get(name, 0) + 1
        if seen[name] > 1:
            name = "%s#%d" % (name, seen[name])
        text, tail = split_tail(chunk)
        items.append((name, kind, text, tail, [section] if section else []))
    return items


def file_items(path, data):
    """Items of one file; falls back to one whole-file item unless the split round-trips."""
    if path.endswith(SPLIT):
        try:
            src = data.decode("utf-8")
            its = split_text(src)
            if "".join(t + g for _, _, t, g, _ in its) == src and len(its) > 1:
                return [(n, k, t.encode("utf-8"), g, tg) for n, k, t, g, tg in its]
        except UnicodeDecodeError:
            pass
    return [(WHOLE, "file", data, "", [])]


# ---------------------------------------------------------------- items

def insert_file(db, path, data, ord0=0.0):
    for k, (n, kind, text, tail, tags) in enumerate(file_items(path, data)):
        cur = db.execute("insert into items(path, name, kind, ord, hash, tail) values (?, ?, ?, ?, ?, ?)",
                         (path, n, kind, ord0 + (k + 1) * STEP, put_blob(db, text), tail))
        for t in tags:
            db.execute("insert into tags values (?, ?)", (cur.lastrowid, t))


def delete_ids(db, ids):
    for i in ids:
        for q in ("delete from items where id = ?", "delete from tags where id = ?",
                  "delete from deps where src = ?", "delete from deps where dst = ?"):
            db.execute(q, (i,))


def file_bytes(db, path):
    rows = db.execute("select hash, tail from items where path = ? order by ord", (path,)).fetchall()
    return b"".join(blob(db, h) + t.encode("utf-8") for h, t in rows)


def paths(db, globs=None):
    ps = [p for (p,) in db.execute("select distinct path from items order by path")]
    if globs:
        ps = [p for p in ps if any(in_glob(p, g) for g in globs)]
    return ps


def resolve(db, ref):
    """Item ids for a reference: path:name, a path (all its items), or a name unique in the project."""
    if ":" in ref:
        p, n = ref.rsplit(":", 1)
        r = db.execute("select id from items where path = ? and name = ?", (p, n)).fetchone()
        if r:
            return [r[0]]
    ids = [i for (i,) in db.execute("select id from items where path = ? order by ord", (ref,))]
    if ids:
        return ids
    rows = db.execute("select id, path from items where name = ?", (ref,)).fetchall()
    if len(rows) == 1:
        return [rows[0][0]]
    if rows:
        sys.exit("ti: %r is in several files: %s" % (ref, " ".join("%s:%s" % (p, ref) for _, p in rows)))
    sys.exit("ti: no item %r" % ref)


def ref_of(db, i):
    p, n = db.execute("select path, name from items where id = ?", (i,)).fetchone()
    return p if n == WHOLE else "%s:%s" % (p, n)


def idents(text):
    code = "\n".join(l.split("#", 1)[0] for l in R_STR.sub('""', text).split("\n"))
    return set(R_ID.findall(code))


def recompute_deps(db, path):
    rows = db.execute("select id, name, hash from items where path = ?", (path,)).fetchall()
    for i, _, _ in rows:
        db.execute("delete from deps where src = ?", (i,))
    if not path.endswith(SPLIT):
        return
    by = {}
    for i, n, _ in rows:
        by.setdefault(n.split("#", 1)[0], []).append(i)
    for i, n, h in rows:
        for w in idents(blob(db, h).decode("utf-8", "replace")):
            for d in by.get(w, []):
                if d != i:
                    db.execute("insert into deps values (?, ?)", (i, d))


# ---------------------------------------------------------------- reading commands

def cmd_files(db, a):
    for p in paths(db, a.glob and [a.glob]):
        n, = db.execute("select count(*) from items where path = ?", (p,)).fetchone()
        print("%9d  %3d  %s" % (len(file_bytes(db, p)), n, p))


def cmd_ls(db, a):
    q = ("select i.id, i.path, i.kind, group_concat(t.tag) from items i left join tags t on t.id = i.id"
         " group by i.id order by i.path, i.ord")
    for i, p, k, tg in db.execute(q).fetchall():
        if a.glob and not in_glob(p, a.glob) or a.k and k != a.k or a.t and a.t not in (tg or "").split(","):
            continue
        print("%-5s %-48s %s" % (k, ref_of(db, i), tg or ""))


def item_text(db, i):
    h, = db.execute("select hash from items where id = ?", (i,)).fetchone()
    return blob(db, h)


def cmd_show(db, a):
    groups = [(r, resolve(db, r)) for r in a.refs]
    whole = len(groups) == 1 and ":" not in a.refs[0] and \
        db.execute("select 1 from items where path = ?", (a.refs[0],)).fetchone()
    if whole:
        out(file_bytes(db, a.refs[0]))
        return
    ids = [i for _, g in groups for i in g]
    for i in ids:
        if len(ids) > 1:
            out("### %s\n" % ref_of(db, i))
        out(item_text(db, i))


def one(db, ref):
    ids = resolve(db, ref)
    if len(ids) != 1:
        sys.exit("ti: %r is a whole file of %d items; name one item" % (ref, len(ids)))
    return ids[0]


def cmd_deps(db, a):
    for (d,) in db.execute("select dst from deps where src = ?", (one(db, a.ref),)).fetchall():
        print(ref_of(db, d))


def cmd_callers(db, a):
    for (s,) in db.execute("select src from deps where dst = ?", (one(db, a.ref),)).fetchall():
        print(ref_of(db, s))


def closure(db, i, callers):
    seen, todo = {i}, [i]
    while todo:
        for (d,) in db.execute("select dst from deps where src = ?", (todo.pop(),)).fetchall():
            if d not in seen:
                seen.add(d)
                todo.append(d)
    if callers:
        seen |= {s for (s,) in db.execute("select src from deps where dst = ?", (i,))}
    return seen


def pack_bytes(db, i, callers):
    ids = list(closure(db, i, callers))
    rows = db.execute("select hash, tail from items where id in (%s) order by path, ord" % ",".join("?" * len(ids)),
                      ids).fetchall()
    return b"".join(blob(db, h) + t.encode("utf-8") for h, t in rows)


def cmd_pack(db, a):
    out(pack_bytes(db, one(db, a.ref), a.c))


def cmd_grep(db, a):
    r = re.compile(a.regex)
    for i, p, h in db.execute("select id, path, hash from items order by path, ord").fetchall():
        if a.glob and not in_glob(p, a.glob):
            continue
        b = blob(db, h)
        if len(b) > 1 << 20 and not a.all:
            continue
        for k, l in enumerate(b.decode("utf-8", "replace").split("\n")):
            if r.search(l):
                print("%s:%d: %s" % (ref_of(db, i), k + 1, l[:200]))


# ---------------------------------------------------------------- writing commands

def read_stdin():
    return sys.stdin.buffer.read().replace(b"\r\n", b"\n")


def cmd_put(db, a):
    data = read_stdin()
    if ":" in a.ref and not db.execute("select 1 from items where path = ? and name = ?",
                                       tuple(a.ref.rsplit(":", 1))).fetchone():
        path, name = a.ref.rsplit(":", 1)
        if a.after:
            o, = db.execute("select ord from items where id = ?", (one(db, a.after),)).fetchone()
            nxt, = db.execute("select min(ord) from items where path = ? and ord > ?", (path, o)).fetchone()
            ord_ = (o + nxt) / 2 if nxt is not None else o + STEP
        else:
            m, = db.execute("select max(ord) from items where path = ?", (path,)).fetchone()
            ord_ = (m or 0) + STEP
        text = data.rstrip(b"\n") + b"\n"
        head_ = next((l for l in lines_of(text.decode("utf-8")) if is_start(l, True) and not l.startswith("@")), "")
        kind = classify(head_)[1] if head_ else "doc"
        db.execute("insert into items(path, name, kind, ord, hash, tail) values (?, ?, ?, ?, ?, ?)",
                   (path, name, kind, ord_, put_blob(db, text), "\n"))
        msg = "added"
    else:
        i = one(db, a.ref)
        path, kind = db.execute("select path, kind from items where id = ?", (i,)).fetchone()
        text = data if kind == "file" else data.rstrip(b"\n") + b"\n"
        db.execute("update items set hash = ? where id = ?", (put_blob(db, text), i))
        msg = "updated"
    recompute_deps(db, path)
    db.commit()
    print(msg, a.ref)


def cmd_write(db, a):
    data = read_stdin()
    old = [i for (i,) in db.execute("select id from items where path = ?", (a.path,))]
    delete_ids(db, old)
    insert_file(db, a.path, data)
    recompute_deps(db, a.path)
    db.commit()
    n, = db.execute("select count(*) from items where path = ?", (a.path,)).fetchone()
    print("%s %s (%d items)" % ("replaced" if old else "created", a.path, n))


def cmd_rm(db, a):
    ids = resolve(db, a.ref)
    users = {ref_of(db, s) for i in ids for (s,) in db.execute("select src from deps where dst = ?", (i,)).fetchall()
             if s not in ids}
    ps = {db.execute("select path from items where id = ?", (i,)).fetchone()[0] for i in ids}
    delete_ids(db, ids)
    for p in ps:
        recompute_deps(db, p)
    db.commit()
    print("removed %s (%d items)%s" % (a.ref, len(ids), "; still used by: " + " ".join(sorted(users)) if users else ""))


def cmd_mv(db, a):
    if db.execute("select 1 from items where path = ?", (a.new,)).fetchone():
        sys.exit("ti: %s exists" % a.new)
    n = db.execute("update items set path = ? where path = ?", (a.new, a.path)).rowcount
    db.commit()
    print("moved %s -> %s (%d items)" % (a.path, a.new, n))


# ---------------------------------------------------------------- versions

def head(db):
    return int(meta(db, "head", "0"))


def snapshot(db, cid):
    return {(p, n): (k, o, h, t) for p, n, k, o, h, t in
            db.execute("select path, name, kind, ord, hash, tail from snap where cid = ?", (cid,))}


def working(db):
    return {(p, n): (k, o, h, t) for p, n, k, o, h, t in
            db.execute("select path, name, kind, ord, hash, tail from items")}


def changes(old, new):
    r = []
    for k in sorted(set(old) | set(new)):
        if k not in old:
            r.append(("A", k))
        elif k not in new:
            r.append(("D", k))
        elif old[k][1:] != new[k][1:]:
            r.append(("M", k))
    return r


def do_commit(db, msg, ts=None, author=None):
    ch = changes(snapshot(db, head(db)), working(db))
    if not ch:
        return None, ch
    cur = db.execute("insert into commits(parent, ts, author, msg) values (?, ?, ?, ?)",
                     (head(db), ts or time.time(), author or os.environ.get("TERN_AUTHOR", "agent"), msg))
    cid = cur.lastrowid
    db.execute("insert into snap select ?, path, name, kind, ord, hash, tail from items", (cid,))
    set_meta(db, "head", str(cid))
    return cid, ch


def kref(k):
    return k[0] if k[1] == WHOLE else "%s:%s" % k


def cmd_commit(db, a):
    cid, ch = do_commit(db, a.m)
    db.commit()
    print("nothing to commit" if cid is None else "commit %d: %d changes" % (cid, len(ch)))


def cmd_status(db, a):
    ch = changes(snapshot(db, head(db)), working(db))
    print("head %d, %d changes" % (head(db), len(ch)))
    for c, k in ch:
        print(c, kref(k))


def cmd_log(db, a):
    rows = db.execute("select id, parent, ts, author, msg from commits order by id desc limit ?", (a.n,)).fetchall()
    for cid, par, ts, au, msg in rows:
        n = len(changes(snapshot(db, par), snapshot(db, cid)))
        print("%d  %s  %s  (%d changes)  %s" % (cid, time.strftime("%Y-%m-%d %H:%M", time.localtime(ts)), au, n,
                                               msg.strip().split("\n")[0]))


def cmd_diff(db, a):
    old = snapshot(db, int(a.frm) if a.frm else head(db))
    new = snapshot(db, int(a.to)) if a.to else working(db)
    for c, k in changes(old, new):
        if a.glob and not in_glob(k[0], a.glob):
            continue
        x = blob(db, old[k][2]).decode("utf-8", "replace") if k in old else ""
        y = blob(db, new[k][2]).decode("utf-8", "replace") if k in new else ""
        out("".join(difflib.unified_diff(x.splitlines(True), y.splitlines(True), kref(k), kref(k))))
        if c != "M" or old[k][2] == new[k][2]:
            print("%s %s" % ({"A": "added", "D": "removed", "M": "moved or respaced"}[c], kref(k)))


def cmd_checkout(db, a):
    if changes(snapshot(db, head(db)), working(db)) and not a.f:
        sys.exit("ti: uncommitted changes (commit, or checkout -f to drop them)")
    cid = int(a.id)
    if not db.execute("select 1 from commits where id = ?", (cid,)).fetchone():
        sys.exit("ti: no commit %d" % cid)
    for t in ("items", "tags", "deps"):
        db.execute("delete from " + t)
    db.execute("insert into items(path, name, kind, ord, hash, tail) "
               "select path, name, kind, ord, hash, tail from snap where cid = ?", (cid,))
    for p in paths(db):
        recompute_deps(db, p)
    set_meta(db, "head", str(cid))
    db.commit()
    print("checked out commit %d" % cid)


# ---------------------------------------------------------------- views

def write_file(root, p, data):
    f = os.path.join(root, *p.split("/"))
    if os.path.exists(f):
        with open(f, "rb") as fh:
            if fh.read() == data:
                return False
    os.makedirs(os.path.dirname(f) or ".", exist_ok=True)
    with open(f, "wb") as fh:
        fh.write(data)
    return True


def cmd_export(db, a):
    if not a.o:
        if len(a.globs) != 1 or a.globs[0] not in paths(db):
            sys.exit("ti: export PATH writes one file to stdout; use -o DIR for more")
        out(file_bytes(db, a.globs[0]))
        return
    ps = paths(db, a.globs or None)
    n = sum(write_file(a.o, p, file_bytes(db, p)) for p in ps)
    print("%d files in %s (%d written)" % (len(ps), a.o, n))


def cmd_meta(db, a):
    if a.value is None:
        print(meta(db, a.key, ""))
        return
    set_meta(db, a.key, a.value)
    db.commit()


def cmd_publish(db, a):
    pub = json.loads(meta(db, "publish", "{}"))
    for src, dst in sorted(pub.items()):
        for p in paths(db, [src]):
            rel = dst + p[len(src):] if src.endswith("/") else dst
            write_file(a.dir, rel, file_bytes(db, p))
            print("%s -> %s" % (p, rel))


# ---------------------------------------------------------------- setup

def git(*args, data=None):
    return subprocess.run(["git"] + list(args), input=data, capture_output=True, check=True).stdout


def git_tree(rev, excludes, cache):
    files = {}
    for ent in git("ls-tree", "-r", "-z", rev).split(b"\0"):
        if not ent:
            continue
        info, p = ent.split(b"\t", 1)
        p = p.decode("utf-8")
        mode, typ, h = info.decode().split()
        if typ == "blob" and not any(in_glob(p, e) for e in excludes):
            files[p] = h
    need = [h for h in set(files.values()) if h not in cache]
    if need:
        raw = git("cat-file", "--batch", data=("\n".join(need) + "\n").encode())
        i = 0
        while i < len(raw):
            nl = raw.index(b"\n", i)
            h, _, size = raw[i:nl].decode().split()
            cache[h] = raw[nl + 1:nl + 1 + int(size)]
            i = nl + 2 + int(size)
    return {p: cache[h] for p, h in files.items()}


def cmd_import_git(db, a):
    if db.execute("select 1 from commits").fetchone():
        sys.exit("ti: this database already has history")
    revs = git("rev-list", "--reverse", a.rev).decode().split() if a.history else [git("rev-parse", a.rev).decode().strip()]
    cache, tree = {}, {}
    for r in revs:
        tree = git_tree(r, a.exclude, cache)
        for t in ("items", "tags", "deps"):
            db.execute("delete from " + t)
        for p in sorted(tree):
            insert_file(db, p, tree[p])
        ts, au, msg = git("log", "-1", "--format=%at%x00%an%x00%B", r).decode("utf-8").split("\0", 2)
        cid, _ = do_commit(db, msg.strip() + "\n\n(git %s)" % r[:7], float(ts), au)
        print("commit %s <- git %s %s" % (cid, r[:7], msg.strip().split("\n")[0][:60]))
    for p in paths(db):
        recompute_deps(db, p)
    db.commit()
    bad = [p for p in tree if file_bytes(db, p) != tree[p]]
    n, = db.execute("select count(*) from items").fetchone()
    print("%d files, %d items; round trip: %s" % (len(tree), n, "all identical" if not bad else "DIFFERS " + " ".join(bad)))
    return 1 if bad else 0


def cmd_stats(db, a):
    n_items, = db.execute("select count(*) from items").fetchone()
    n_split, = db.execute("select count(*) from items where kind != 'file'").fetchone()
    n_blobs, zsize = db.execute("select count(*), sum(length(z)) from blobs").fetchone()
    n_c, = db.execute("select count(*) from commits").fetchone()
    ps = paths(db)
    raw = sum(len(file_bytes(db, p)) for p in ps)
    print("files %d, items %d (%d from split files), commits %d" % (len(ps), n_items, n_split, n_c))
    print("content %.1f MB, stored %.1f MB in %d blobs (all versions)" % (raw / 1e6, (zsize or 0) / 1e6, n_blobs))
    print("database file %.1f MB" % (os.path.getsize(a.db) / 1e6))


def main(argv=None):
    p = argparse.ArgumentParser(prog="ti", description="Tern items: a project is one database.")
    p.add_argument("--db", default=None)
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("files").add_argument("glob", nargs="?")
    x = sp.add_parser("ls"); x.add_argument("glob", nargs="?"); x.add_argument("-k"); x.add_argument("-t")
    sp.add_parser("show").add_argument("refs", nargs="+")
    sp.add_parser("deps").add_argument("ref")
    sp.add_parser("callers").add_argument("ref")
    x = sp.add_parser("pack"); x.add_argument("ref"); x.add_argument("-c", action="store_true")
    x = sp.add_parser("grep"); x.add_argument("regex"); x.add_argument("glob", nargs="?")
    x.add_argument("--all", action="store_true")
    x = sp.add_parser("put"); x.add_argument("ref"); x.add_argument("--after")
    sp.add_parser("write").add_argument("path")
    sp.add_parser("rm").add_argument("ref")
    x = sp.add_parser("mv"); x.add_argument("path"); x.add_argument("new")
    sp.add_parser("commit").add_argument("-m", required=True)
    sp.add_parser("status")
    sp.add_parser("log").add_argument("-n", type=int, default=20)
    x = sp.add_parser("diff"); x.add_argument("frm", nargs="?"); x.add_argument("to", nargs="?"); x.add_argument("--glob")
    x = sp.add_parser("checkout"); x.add_argument("id"); x.add_argument("-f", action="store_true")
    x = sp.add_parser("export"); x.add_argument("-o"); x.add_argument("globs", nargs="*")
    sp.add_parser("publish").add_argument("dir")
    x = sp.add_parser("meta"); x.add_argument("key"); x.add_argument("value", nargs="?")
    x = sp.add_parser("import-git"); x.add_argument("--rev", default="HEAD")
    x.add_argument("--history", action="store_true"); x.add_argument("--exclude", action="append", default=[])
    sp.add_parser("stats")
    a = p.parse_args(argv)
    a.db = a.db or find_db()
    if a.cmd != "import-git" and not os.path.exists(a.db):
        sys.exit("ti: no database at %s (set TERN_DB or use --db)" % a.db)
    db = open_db(a.db)
    return globals()["cmd_" + a.cmd.replace("-", "_")](db, a) or 0


if __name__ == "__main__":
    sys.exit(main())
