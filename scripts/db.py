#!/usr/bin/env python3
"""Single entry point to the job-search database. Stdlib only.

Usage:
  db.py init
  db.py query "SELECT ..."            -> JSON rows
  db.py exec  "UPDATE ..." [json-params] -> {"changes": n, "last_id": id}
  db.py add-vacancy   < vacancy.json   -> upsert with dedupe, returns id
  db.py add-source    < source.json
  db.py add-task  <agent|together> <kind> "<title>" [--vacancy N] [--priority 1-3] [--detail "..."]
  db.py event <agent> <type> "<message>" [--vacancy N]
  db.py status <vacancy_id> <status>
  db.py next-actions                   -> queued dashboard actions
  db.py finish-action <id> <done|failed> "<result>"
  db.py stats                          -> KPI JSON
  db.py filter-unseen < candidates.json  -> only never-seen listings
  db.py mark-seen <outcome> < listing.json
  db.py mark-notified <vacancy_id>     -> {"notified": true only the first time}
  db.py run-start [kind] / run-finish <id> '<json counts>'
  db.py migrate
"""
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402
ROOT = paths.CODE_DIR
DB_PATH = paths.DB_PATH
SCHEMA = os.path.join(ROOT, "scripts", "schema.sql")


_MIGRATED = False


def migrate(con):
    """Idempotent upgrades for autopilot: stages, notifications, listing memory, run history."""
    cols = lambda t: [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
    if "stage" not in cols("evaluations"):
        con.execute("ALTER TABLE evaluations ADD COLUMN stage TEXT NOT NULL DEFAULT 'initial'")
    if "delta_reason" not in cols("evaluations"):
        con.execute("ALTER TABLE evaluations ADD COLUMN delta_reason TEXT")
    if "notified_at" not in cols("vacancies"):
        con.execute("ALTER TABLE vacancies ADD COLUMN notified_at TEXT")
    if "apply_url" not in cols("applications"):
        con.execute("ALTER TABLE applications ADD COLUMN apply_url TEXT")
    con.executescript("""
      CREATE TABLE IF NOT EXISTS seen_listings (
        key TEXT PRIMARY KEY, url TEXT, company TEXT, title TEXT,
        first_seen TEXT NOT NULL DEFAULT (datetime('now')), last_seen TEXT NOT NULL DEFAULT (datetime('now')),
        outcome TEXT, vacancy_id INTEGER);
      CREATE INDEX IF NOT EXISTS idx_seen_url ON seen_listings(url);
      CREATE TABLE IF NOT EXISTS scheduler_slots (
        slot_key TEXT PRIMARY KEY, scheduled_for TEXT NOT NULL, claimed_at TEXT NOT NULL DEFAULT (datetime('now')),
        status TEXT NOT NULL, run_id INTEGER);
      CREATE TABLE IF NOT EXISTS locks (
        name TEXT PRIMARY KEY, holder TEXT, acquired_at TEXT, heartbeat TEXT);
      CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY, vacancy_id INTEGER NOT NULL, kind TEXT NOT NULL, payload TEXT,
        status TEXT NOT NULL DEFAULT 'pending', attempts INTEGER NOT NULL DEFAULT 0, telegram_message_id TEXT,
        created_at TEXT NOT NULL DEFAULT (datetime('now')), sent_at TEXT, error TEXT, UNIQUE(vacancy_id, kind));
      CREATE TABLE IF NOT EXISTS runs (
        id INTEGER PRIMARY KEY, kind TEXT NOT NULL, started TEXT NOT NULL DEFAULT (datetime('now')), finished TEXT,
        found INTEGER DEFAULT 0, new INTEGER DEFAULT 0, tailored INTEGER DEFAULT 0, notified INTEGER DEFAULT 0,
        closed INTEGER DEFAULT 0, error TEXT, summary TEXT);
    """)
    # after CREATE TABLE IF NOT EXISTS runs, so fresh databases get the columns too
    for c, ddl in (("status", "TEXT NOT NULL DEFAULT 'running'"), ("slot_key", "TEXT"), ("attempt", "INTEGER NOT NULL DEFAULT 1")):
        if c not in cols("runs"):
            con.execute(f"ALTER TABLE runs ADD COLUMN {c} {ddl}")
    con.execute("UPDATE runs SET status='done' WHERE finished IS NOT NULL AND status='running' AND error IS NULL")


_BLOCKED_SQL = re.compile(r"\b(ATTACH|DETACH|VACUUM|load_extension|writable_schema|readfile|writefile)\b", re.I)


def _authorizer(action, *args):
    # 24/25 = SQLITE_ATTACH/SQLITE_DETACH: never let SQL open or create other database files
    return sqlite3.SQLITE_DENY if action in (24, 25) else sqlite3.SQLITE_OK


def check_sql(sql):
    if _BLOCKED_SQL.search(sql):
        raise SystemExit("Refused: ATTACH/DETACH/VACUUM/extension SQL is not allowed")
    return sql


def connect():
    global _MIGRATED
    con = sqlite3.connect(DB_PATH)
    con.set_authorizer(_authorizer)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    if not _MIGRATED and os.path.exists(DB_PATH):
        try:
            migrate(con)
            con.commit()
            _MIGRATED = True
        except sqlite3.OperationalError:
            pass  # schema not created yet (before init)
    return con


def listing_key(company, title, location):
    return "|".join([norm(company), norm(title), norm(location)])


def remember(con, key, url, company, title, outcome, vid=None):
    con.execute("""INSERT INTO seen_listings(key,url,company,title,outcome,vacancy_id) VALUES (?,?,?,?,?,?)
                   ON CONFLICT(key) DO UPDATE SET last_seen=datetime('now'),
                   outcome=COALESCE(excluded.outcome, outcome), vacancy_id=COALESCE(excluded.vacancy_id, vacancy_id)""",
                (key, url, company, title, outcome, vid))


def rows(cur):
    return [dict(r) for r in cur.fetchall()]


def out(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2, default=str))


def init():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with connect() as con, open(SCHEMA) as f:
        con.executescript(f.read())
    out({"ok": True, "db": DB_PATH})


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def log_event(con, agent, etype, message, vacancy_id=None):
    con.execute("INSERT INTO events(agent,type,message,vacancy_id) VALUES (?,?,?,?)",
                (agent, etype, message, vacancy_id))


VAC_FIELDS = ["company", "title", "url", "source_id", "source_name", "published_at", "location",
              "work_arrangement", "location_priority", "employment_type", "compensation",
              "sponsorship_relocation", "description"]


def add_vacancy(data):
    key = listing_key(data.get("company"), data.get("title"), data.get("location"))
    with connect() as con:
        existing = con.execute("SELECT id FROM vacancies WHERE dedupe_key=? OR (url IS NOT NULL AND url=?)",
                               (key, data.get("url"))).fetchone()
        if existing:
            out({"id": existing["id"], "duplicate": True})
            return
        cols = [c for c in VAC_FIELDS if c in data]
        con.execute(f"INSERT INTO vacancies({','.join(cols)},dedupe_key) VALUES ({','.join('?' * len(cols))},?)",
                    [data[c] for c in cols] + [key])
        vid = con.execute("SELECT last_insert_rowid()").fetchone()[0]
        if data.get("source_id"):
            con.execute("UPDATE sources SET jobs_found = jobs_found + 1 WHERE id=?", (data["source_id"],))
        log_event(con, "job-scout", "discovered", f"{data['title']} at {data['company']}", vid)
        remember(con, key, data.get("url"), data.get("company"), data.get("title"), "added", vid)
        out({"id": vid, "duplicate": False})


SRC_FIELDS = ["name", "type", "url", "fetch_method", "fetch_key", "region_focus", "reliability",
              "relevance", "active", "notes"]


def add_source(data):
    cols = [c for c in SRC_FIELDS if c in data]
    updates = ",".join(f"{c}=excluded.{c}" for c in cols if c != "url")
    with connect() as con:
        con.execute(f"INSERT INTO sources({','.join(cols)}) VALUES ({','.join('?' * len(cols))}) "
                    f"ON CONFLICT(url) DO UPDATE SET {updates}", [data[c] for c in cols])
        sid = con.execute("SELECT id FROM sources WHERE url=?", (data["url"],)).fetchone()[0]
        out({"id": sid})


def flag(args, name, default=None):
    if name in args:
        i = args.index(name)
        val = args[i + 1]
        del args[i:i + 2]
        return val
    return default


def main(argv):
    if not argv:
        print(__doc__)
        return
    cmd, args = argv[0], argv[1:]
    if cmd == "init":
        init()
    elif cmd == "query":
        with connect() as con:
            out(rows(con.execute(check_sql(args[0]), json.loads(args[1]) if len(args) > 1 else [])))
    elif cmd == "exec":
        with connect() as con:
            cur = con.execute(check_sql(args[0]), json.loads(args[1]) if len(args) > 1 else [])
            out({"changes": cur.rowcount, "last_id": cur.lastrowid})
    elif cmd == "add-vacancy":
        add_vacancy(json.load(sys.stdin))
    elif cmd == "add-source":
        add_source(json.load(sys.stdin))
    elif cmd == "add-task":
        vac = flag(args, "--vacancy")
        prio = int(flag(args, "--priority", 2))
        detail = flag(args, "--detail")
        pile, kind, title = args[0], args[1], args[2]
        with connect() as con:
            cur = con.execute("INSERT INTO tasks(pile,kind,title,detail,vacancy_id,priority) VALUES (?,?,?,?,?,?)",
                              (pile, kind, title, detail, vac, prio))
            out({"id": cur.lastrowid})
    elif cmd == "event":
        vac = flag(args, "--vacancy")
        with connect() as con:
            log_event(con, args[0], args[1], args[2], vac)
        out({"ok": True})
    elif cmd == "status":
        with connect() as con:
            con.execute("UPDATE vacancies SET status=?, updated_at=datetime('now') WHERE id=?", (args[1], args[0]))
            log_event(con, "orchestrator", "status", f"Status -> {args[1]}", args[0])
        out({"ok": True})
    elif cmd == "next-actions":
        with connect() as con:
            out(rows(con.execute("SELECT * FROM actions WHERE status='queued' ORDER BY id")))
    elif cmd == "finish-action":
        with connect() as con:
            con.execute("UPDATE actions SET status=?, result=?, finished_at=datetime('now') WHERE id=?",
                        (args[1], args[2] if len(args) > 2 else None, args[0]))
        out({"ok": True})
    elif cmd == "filter-unseen":
        # stdin: {"candidates":[...]} or [...]  ->  only listings never seen before (by URL or company|title|location)
        data = json.load(sys.stdin)
        cands = data.get("candidates", data) if isinstance(data, dict) else data
        keep = []
        with connect() as con:
            for c in cands:
                k = listing_key(c.get("company"), c.get("title"), c.get("location"))
                hit = con.execute("SELECT 1 FROM seen_listings WHERE key=? OR (url IS NOT NULL AND url=?) "
                                  "UNION SELECT 1 FROM vacancies WHERE dedupe_key=? OR (url IS NOT NULL AND url=?)",
                                  (k, c.get("url"), k, c.get("url"))).fetchone()
                if not hit:
                    keep.append(c)
        out({"total": len(cands), "unseen": len(keep), "candidates": keep})
    elif cmd == "mark-seen":
        # mark-seen <outcome> < listing.json   (outcome: dropped | closed | duplicate | added)
        c = json.load(sys.stdin)
        with connect() as con:
            remember(con, listing_key(c.get("company"), c.get("title"), c.get("location")), c.get("url"),
                     c.get("company"), c.get("title"), args[0], c.get("vacancy_id"))
        out({"ok": True})
    elif cmd == "mark-notified":
        with connect() as con:
            cur = con.execute("UPDATE vacancies SET notified_at=datetime('now') WHERE id=? AND notified_at IS NULL", (args[0],))
        out({"notified": bool(cur.rowcount)})
    elif cmd == "run-start":
        with connect() as con:
            cur = con.execute("INSERT INTO runs(kind) VALUES (?)", (args[0] if args else "autopilot",))
        out({"run_id": cur.lastrowid})
    elif cmd == "run-finish":
        # run-finish <id> '{"found":42,"new":3,"tailored":2,"notified":2,"closed":1,"summary":"...","error":null}'
        d = json.loads(args[1]) if len(args) > 1 else {}
        with connect() as con:
            con.execute("""UPDATE runs SET finished=datetime('now'), found=?, new=?, tailored=?, notified=?, closed=?,
                           error=?, summary=?, status=? WHERE id=?""",
                        (d.get("found", 0), d.get("new", 0), d.get("tailored", 0), d.get("notified", 0),
                         d.get("closed", 0), d.get("error"), d.get("summary"), "failed" if d.get("fatal") else "done", args[0]))
        out({"ok": True})
    elif cmd == "migrate":
        with connect() as con:
            migrate(con)
        out({"ok": True})
    elif cmd == "stats":
        with connect() as con:
            q = lambda s: con.execute(s).fetchone()[0]
            applied = q("SELECT COUNT(*) FROM applications WHERE applied_at IS NOT NULL")
            responded = q("SELECT COUNT(DISTINCT vacancy_id) FROM communications WHERE direction='inbound' "
                          "AND classification IN ('interview_invite','rejection','info_request','offer','assessment')")
            out({
                "vacancies": q("SELECT COUNT(*) FROM vacancies"),
                "new_7d": q("SELECT COUNT(*) FROM vacancies WHERE discovered_at >= datetime('now','-7 days')"),
                "to_review": q("SELECT COUNT(*) FROM v_pipeline WHERE status='evaluated' AND user_decision='pending'"),
                "applied": applied,
                "interviews": q("SELECT COUNT(DISTINCT vacancy_id) FROM interviews"),
                "offers": q("SELECT COUNT(*) FROM vacancies WHERE status='offer'"),
                "response_rate": round(100 * responded / applied, 1) if applied else 0,
                "together_open": q("SELECT COUNT(*) FROM tasks WHERE pile='together' AND status='open'"),
                "agent_open": q("SELECT COUNT(*) FROM tasks WHERE pile='agent' AND status IN ('open','in_progress')"),
            })
    else:
        sys.exit(f"Unknown command: {cmd}\n{__doc__}")


if __name__ == "__main__":
    main(sys.argv[1:])
