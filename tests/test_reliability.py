#!/usr/bin/env python3
"""Reliability tests for the scheduler, locks, recovery, outbox and document validation.

Runs entirely on a temporary copy of the data folder: never touches real data, never starts the
Claude engine (AUTO_RUN=0) and never sends Telegram messages (notifications are stubbed).
Usage: .venv/bin/python tests/test_reliability.py
"""
import datetime as dt
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading

CODE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(CODE, "scripts"))
import paths as _paths  # noqa: E402
REAL = _paths.DATA_HOME
del sys.modules["paths"]  # re-imported below with ACIP_DATA_DIR pointing at the temp copy
TMP = tempfile.mkdtemp(prefix="acip-test-")
for sub in ("data", "config", "output", "logs"):
    os.makedirs(os.path.join(TMP, sub), exist_ok=True)
REAL_DB = os.path.join(REAL, "data", "jobs.db")
if os.path.exists(REAL_DB) and not os.environ.get("ACIP_TEST_FRESH"):  # copy of your data (read-only use)
    sqlite3.connect(REAL_DB).backup(sqlite3.connect(os.path.join(TMP, "data", "jobs.db")))
    shutil.copy(os.path.join(REAL, "config", "profile.yaml"), os.path.join(TMP, "config", "profile.yaml"))
else:  # fresh install / CI: empty schema + example profile
    con0 = sqlite3.connect(os.path.join(TMP, "data", "jobs.db"))
    con0.executescript(open(os.path.join(CODE, "scripts", "schema.sql")).read())
    con0.close()
    shutil.copy(os.path.join(CODE, "config", "profile.example.yaml"), os.path.join(TMP, "config", "profile.yaml"))
os.environ.update(ACIP_DATA_DIR=TMP, JFA_DATA_DIR=TMP, AUTO_RUN="0")
sys.argv = ["server.py"]
sys.path.insert(0, os.path.join(CODE, "dashboard"))
import server  # noqa: E402
import db as jobsdb  # noqa: E402
jobsdb.DB_PATH = server.DB_PATH
with server.db() as _c:
    jobsdb.migrate(_c)
assert server.paths.DATA_HOME == os.path.realpath(TMP), "tests must never use real data"

sent = []
_ORIG_POPEN = subprocess.Popen
server.subprocess.Popen = lambda *a, **k: sent.append(a[0]) or None  # stub: no Telegram, no engine
results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))


def db():
    c = sqlite3.connect(server.DB_PATH)
    c.row_factory = sqlite3.Row
    return c


tz = server._local_now().tzinfo
c = db()
c.execute("DELETE FROM scheduler_slots"); c.execute("DELETE FROM locks")
c.execute("UPDATE actions SET status='done' WHERE status IN ('queued','running')")
c.execute("UPDATE runs SET status='done'"); c.commit()

# 1. Duplicate scheduler triggers (two threads, same moment) -> exactly one slot claim and one queued run
now = dt.datetime.now(tz).replace(hour=18, minute=2, second=0, microsecond=0)
c.execute("UPDATE runs SET started='2000-01-01 00:00:00'"); c.commit()
ths = [threading.Thread(target=server.scheduler_tick, args=(now,)) for _ in range(4)]
[t.start() for t in ths]; [t.join() for t in ths]
claimed = c.execute("SELECT COUNT(*) FROM scheduler_slots WHERE slot_key LIKE '%18:00' AND status='claimed'").fetchone()[0]
queued = c.execute("SELECT COUNT(*) FROM actions WHERE type='autopilot' AND status='queued'").fetchone()[0]
check("duplicate triggers -> one claim, one queued run", claimed == 1 and queued == 1, f"claimed={claimed} queued={queued}")

# 2. Overlap: a second request while one is queued is refused
check("overlap refused", server.queue_autopilot("manual Run now") is False)

# 3. Lock + interrupted run -> marked interrupted, one retry queued (attempt 2)
rid = server.begin_autopilot_run()
lock = c.execute("SELECT holder FROM locks WHERE name='autopilot'").fetchone()
check("execution lock taken with run row", rid and lock, f"run_id={rid}")
check("second lock attempt refused while heartbeat fresh", server.begin_autopilot_run() is None)
c.execute("UPDATE actions SET status='failed' WHERE type='autopilot' AND status='queued'"); c.commit()
server.finish_autopilot_run(rid, error="exit 1")
st = c.execute("SELECT status FROM runs WHERE id=?", (rid,)).fetchone()[0]
retry = c.execute("SELECT payload FROM actions WHERE type='autopilot' AND status='queued' ORDER BY id DESC").fetchone()
att = json.loads(retry[0])["attempt"] if retry else None
check("interrupted run -> status interrupted + 1 retry (attempt 2)", st == "interrupted" and att == 2, f"status={st} attempt={att}")

# 4. Second failure -> no further retry, failure notice instead
rid2 = server.begin_autopilot_run()
c.execute("UPDATE actions SET status='failed' WHERE type='autopilot' AND status='queued'"); c.commit()
server.finish_autopilot_run(rid2, error="exit 1")
more = c.execute("SELECT COUNT(*) FROM actions WHERE type='autopilot' AND status='queued'").fetchone()[0]
check("after 2 failures -> no retry, notice sent", more == 0 and any("notify.py" in " ".join(map(str, a)) for a in sent),
      f"queued={more} notices={len(sent)}")

# 5. Startup recovery: a run left 'running' by a crash is interrupted and retried once
c.execute("INSERT INTO runs(kind,status,attempt) VALUES ('autopilot','running',1)"); c.commit()
server.recover_on_startup()
rec = c.execute("SELECT status FROM runs ORDER BY id DESC LIMIT 1").fetchone()[0]
check("startup recovery marks crashed run interrupted", rec == "interrupted", rec)
c.execute("UPDATE actions SET status='failed' WHERE type='autopilot' AND status='queued'"); c.commit()

# 6. Missed slots after sleep: wake at 21:30 with 09:00 and 18:00 unclaimed -> one catch-up (18:00), 09:00 skipped
c.execute("DELETE FROM scheduler_slots"); c.commit()
wake = dt.datetime.now(tz).replace(hour=21, minute=30, second=0, microsecond=0)
server.scheduler_tick(wake)
rows = {r[0][-5:]: r[1] for r in c.execute("SELECT slot_key, status FROM scheduler_slots WHERE slot_key LIKE ?", (wake.strftime("%Y-%m-%d") + "%",))}
pay = c.execute("SELECT payload FROM actions WHERE type='autopilot' AND status='queued' ORDER BY id DESC").fetchone()
check("missed slots -> one catch-up, older skipped", rows.get("18:00") == "claimed" and rows.get("09:00") == "skipped"
      and pay and "catch-up" in json.loads(pay[0])["reason"], f"{rows}")

server.subprocess.Popen = _ORIG_POPEN  # restore for the script-level tests below

# 7. Notification outbox: a job already alerted is never re-sent (no network call happens for 'sent')
row = c.execute("SELECT id FROM vacancies ORDER BY id LIMIT 1").fetchone()
if not row:  # fresh database: add one test vacancy
    c.execute("INSERT INTO vacancies(company,title) VALUES ('Test Co','Test Role')"); c.commit()
    row = c.execute("SELECT id FROM vacancies ORDER BY id LIMIT 1").fetchone()
vid = row[0]
c.execute("INSERT OR REPLACE INTO notifications(vacancy_id,kind,status) VALUES (?, 'new_match', 'sent')", (vid,)); c.commit()
out = subprocess.run([sys.executable, os.path.join(CODE, "scripts", "notify.py"), "--job", str(vid)],
                     env=dict(os.environ, ACIP_DATA_DIR=TMP, JFA_DATA_DIR=TMP), capture_output=True, text=True)
check("outbox prevents duplicate alert", "already notified" in out.stdout, out.stdout.strip()[:80])

# 8. Incomplete documents fail validation
role = os.path.join(TMP, "output", "test-role")
os.makedirs(role)
open(os.path.join(role, "cv-v1.md"), "w").write("# Name\n\nshort")
v = subprocess.run([sys.executable, os.path.join(CODE, "scripts", "validate_docs.py"), "test-role"],
                   env=dict(os.environ, ACIP_DATA_DIR=TMP, JFA_DATA_DIR=TMP), capture_output=True, text=True)
check("incomplete documents fail validation", v.returncode == 1 and "too short" in v.stdout, v.stdout.strip()[:120])

shutil.rmtree(TMP)
w = max(len(r[0]) for r in results)
for name, ok, detail in results:
    print(f"{'PASS' if ok else 'FAIL'}  {name.ljust(w)}  {detail}")
print(f"\n{sum(r[1] for r in results)}/{len(results)} passed")
sys.exit(0 if all(r[1] for r in results) else 1)
