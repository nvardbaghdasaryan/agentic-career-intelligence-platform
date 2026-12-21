#!/usr/bin/env python3
"""Telegram alerts. Stdlib only.

Setup (once):
  1. In Telegram, message @BotFather → /newbot → copy the token
  2. Add to .env:   TELEGRAM_BOT_TOKEN=123:abc
  3. Send any message to your new bot, then run:  python3 scripts/notify.py --setup
     (finds your chat id and writes TELEGRAM_CHAT_ID to .env)

Usage:  notify.py "message text"      (Markdown-free plain text, max ~4000 chars)
        notify.py --job <vacancy_id> [--preview] [--force]   new-match alert, sent once per job
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402
ROOT = paths.CODE_DIR
ENV = paths.ENV_FILE


def load_env():
    env = {}
    if os.path.exists(ENV):
        for line in open(ENV):
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.strip().split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def redact(text, token=None):
    import re as _re
    text = _re.sub(r"bot\d{6,}:[A-Za-z0-9_-]{20,}", "bot<redacted>", str(text))
    return text.replace(token, "<redacted>") if token else text


def call(token, method, **params):
    url = f"https://api.telegram.org/bot{token}/{method}"
    req = urllib.request.Request(url, data=urllib.parse.urlencode(params).encode())
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Telegram error HTTP {e.code} on {method}") from None
    except Exception as e:
        raise SystemExit(redact(f"Telegram call failed on {method}: {e}", token)) from None


def set_token():
    import re
    import subprocess
    tok = ""
    import shutil
    clip_cmd = next((c for c in (["pbpaste"], ["wl-paste", "-n"], ["xclip", "-o", "-selection", "clipboard"],
                                 ["xsel", "-b", "-o"]) if shutil.which(c[0])), None)
    try:  # read straight from the clipboard (macOS / Wayland / X11), so no pasting is needed
        if not clip_cmd:
            raise OSError("no clipboard tool")
        clip = subprocess.run(clip_cmd, capture_output=True, text=True, timeout=5).stdout
        m = re.search(r"\d{6,}:[A-Za-z0-9_-]{30,}", clip)
        if m:
            tok = m.group(0)
            print("Token found in your clipboard.")
    except Exception:
        pass
    if not tok:
        tok = input("No token in clipboard. Paste it here, then press Enter: ").strip().strip("'\"`")
        print("\033[1A\033[2K" + "Token received.")  # erase the pasted token from the screen
    if tok.lower().startswith("bot") and ":" in tok:
        tok = tok[3:]
    if ":" not in tok or " " in tok:
        sys.exit("That doesn't look like a bot token (expected 123456789:AA...). Nothing saved.")
    try:
        me = call(tok, "getMe")
    except urllib.error.HTTPError as e:
        sys.exit(f"Telegram rejected this token (HTTP {e.code}). Nothing saved.\n"
                 f"Copy it again from @BotFather (/mybots → your bot → API Token) and paste the whole thing, "
                 f"{len(tok)} characters received; a valid token is usually 45–46.")
    lines = open(ENV).read().splitlines() if os.path.exists(ENV) else []
    lines = [l for l in lines if not l.startswith("TELEGRAM_BOT_TOKEN=")] + [f"TELEGRAM_BOT_TOKEN={tok}"]
    with open(ENV, "w") as f:
        f.write("\n".join(lines) + "\n")
    os.chmod(ENV, 0o600)
    print(f"Saved. Bot connected: @{me['result']['username']}. Now send it any message in Telegram, then run: python3 scripts/notify.py --setup")


DASHBOARD = "http://localhost:8765"


def job_message(vid):
    """Build the new-match alert for one vacancy. Returns (text, already_notified)."""
    import sqlite3
    con = sqlite3.connect(paths.DB_PATH)
    con.row_factory = sqlite3.Row
    v = con.execute("SELECT * FROM vacancies WHERE id=?", (vid,)).fetchone()
    if not v:
        sys.exit(f"No vacancy {vid}")
    ev = lambda stage: con.execute("SELECT * FROM evaluations WHERE vacancy_id=? AND COALESCE(stage,'initial')=? "
                                   "ORDER BY id DESC LIMIT 1", (vid, stage)).fetchone()
    first = con.execute("SELECT * FROM evaluations WHERE vacancy_id=? AND COALESCE(stage,'initial')='initial' ORDER BY id LIMIT 1", (vid,)).fetchone()
    tail = ev("tailored")
    def reasons(e):
        try:
            return json.loads(e["top_reasons"] or "[]")
        except (TypeError, ValueError):
            return []
    lines = [f"🆕 {v['title']} · {v['company']}",
             f"📍 {v['location'] or 'Location not stated'}{' · ' + v['work_arrangement'] if v['work_arrangement'] and v['work_arrangement'] != 'unknown' else ''} · found {str(v['discovered_at'])[:16]}"]
    if first:
        score = f"Fit {first['fit_score']}"
        if tail:
            score += f" → {tail['fit_score']} tailored"
            if tail["delta_reason"]:
                score += f" ({tail['delta_reason'][:90]})"
        lines.append(score)
        r = reasons(tail or first)
        if r:
            lines.append(f"Why: {r[0][:160]}")
        e = tail or first
        if e["eligibility"] and e["eligibility"] != "eligible":
            lines.append(f"⚠️ Check: {(e['eligibility_notes'] or e['eligibility'])[:160]}")
    if v["url"]:
        lines.append(f"Job: {v['url']}")
    lines.append(f"Dashboard: {DASHBOARD}/#job/{vid}")
    return "\n".join(lines), v["notified_at"] is not None


def _already_sent(vid):
    import sqlite3
    c = sqlite3.connect(paths.DB_PATH, timeout=30)
    r = c.execute("SELECT status FROM notifications WHERE vacancy_id=? AND kind='new_match'", (vid,)).fetchone()
    return bool(r and r[0] == "sent")


def main():
    # Outbox check first: a job already alerted is skipped without touching credentials or the network.
    if "--job" in sys.argv and "--force" not in sys.argv and "--preview" not in sys.argv:
        if _already_sent(int(sys.argv[sys.argv.index("--job") + 1])):
            print(json.dumps({"ok": True, "skipped": "already notified"}))
            return
    if "--set-token" in sys.argv:
        paths.refuse_in_runtime("notify.py --set-token")
        return set_token()
    env = load_env()
    token = env.get("TELEGRAM_BOT_TOKEN")
    if not token:
        sys.exit("TELEGRAM_BOT_TOKEN missing in .env (see setup in scripts/notify.py)")
    if "--setup" in sys.argv:
        paths.refuse_in_runtime("notify.py --setup")
        ups = call(token, "getUpdates").get("result", [])
        chats = [u["message"]["chat"]["id"] for u in ups if "message" in u]
        if not chats:
            sys.exit("No messages found. Send any message to your bot first, then retry.")
        with open(ENV, "a") as f:
            f.write(f"\nTELEGRAM_CHAT_ID={chats[-1]}\n")
        call(token, "sendMessage", chat_id=chats[-1], text="✅ ACIP alerts connected.")
        print("Chat id saved to .env")
        return
    chat = env.get("TELEGRAM_CHAT_ID")
    if "--job" in sys.argv:
        vid = int(sys.argv[sys.argv.index("--job") + 1])
        text, done = job_message(vid)
        if "--preview" in sys.argv:
            print(text)
            return
        import sqlite3
        c = sqlite3.connect(paths.DB_PATH, timeout=30)
        # Outbox: one row per (job, kind). Claim it atomically; only a 'pending' row may be sent.
        c.execute("BEGIN IMMEDIATE")
        c.execute("INSERT OR IGNORE INTO notifications(vacancy_id, kind, payload) VALUES (?, 'new_match', ?)", (vid, text))
        row = c.execute("SELECT id, status FROM notifications WHERE vacancy_id=? AND kind='new_match'", (vid,)).fetchone()
        if (row[1] == "sent" or done) and "--force" not in sys.argv:
            if row[1] != "sent":
                c.execute("UPDATE notifications SET status='sent', error='already notified before outbox' WHERE id=?", (row[0],))
            c.commit()
            print(json.dumps({"ok": True, "skipped": "already notified"}))
            return
        c.execute("UPDATE notifications SET attempts=attempts+1, status='sending' WHERE id=?", (row[0],))
        c.commit()
        if not chat:
            c.execute("UPDATE notifications SET status='pending', error='chat id missing' WHERE id=?", (row[0],)); c.commit()
            sys.exit("TELEGRAM_CHAT_ID missing. Run: python3 scripts/notify.py --setup")
        try:
            r = call(token, "sendMessage", chat_id=chat, text=text[:4000], disable_web_page_preview="true")
        except SystemExit as e:
            c.execute("UPDATE notifications SET status='pending', error=? WHERE id=?", (str(e)[:200], row[0])); c.commit()
            raise
        if r.get("ok"):
            c.execute("UPDATE notifications SET status='sent', sent_at=datetime('now'), telegram_message_id=?, error=NULL WHERE id=?",
                      (str(r.get("result", {}).get("message_id")), row[0]))
            c.execute("UPDATE vacancies SET notified_at=datetime('now') WHERE id=?", (vid,))
            c.execute("INSERT INTO events(agent,type,message,vacancy_id) VALUES ('tracking-reporting','notified','Telegram new-match alert sent',?)", (vid,))
        else:
            c.execute("UPDATE notifications SET status='pending', error='telegram refused' WHERE id=?", (row[0],))
        c.commit()
        print(json.dumps({"ok": r.get("ok")}))
        return
    if not chat:
        sys.exit("TELEGRAM_CHAT_ID missing. Run: python3 scripts/notify.py --setup")
    text = " ".join(a for a in sys.argv[1:] if not a.startswith("--"))
    if not text:
        sys.exit("Usage: notify.py \"message\"")
    r = call(token, "sendMessage", chat_id=chat, text=text[:4000], disable_web_page_preview="true")
    print(json.dumps({"ok": r.get("ok")}))


if __name__ == "__main__":
    main()
