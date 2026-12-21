#!/usr/bin/env python3
"""Read-only Gmail fetch for the inbox-monitor agent. Stdlib only, OAuth scope gmail.readonly.

One-time setup:
  1. Google Cloud Console → create project → enable Gmail API
  2. OAuth consent screen (External, add yourself as test user)
  3. Credentials → Create OAuth client ID → Desktop app → download JSON
  4. Save it as data/gmail_credentials.json
  5. python3 scripts/gmail_fetch.py --auth     (opens browser once, stores data/gmail_token.json)

Usage:
  gmail_fetch.py [--days 3] [--all]
Prints JSON list of messages not yet stored in `communications`. --all includes already-stored ones.
"""
import base64
import json
import os
import sqlite3
import sys
import time
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402
ROOT = paths.CODE_DIR
CREDS = os.path.join(paths.DATA_DIR, "gmail_credentials.json")
TOKEN = os.path.join(paths.DATA_DIR, "gmail_token.json")
DB = paths.DB_PATH
SCOPE = "https://www.googleapis.com/auth/gmail.readonly"
API = "https://gmail.googleapis.com/gmail/v1/users/me"
QUERY = ("-category:promotions -category:social -from:noreply@linkedin.com "
         "(application OR interview OR position OR role OR candidacy OR recruiter OR hiring OR offer OR assessment OR \"next steps\")")


def client():
    if not os.path.exists(CREDS):
        sys.exit("Missing data/gmail_credentials.json. See setup steps in this file's header.")
    c = json.load(open(CREDS))
    return c.get("installed") or c.get("web")


def post(url, data):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode(), method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def auth():
    c = client()
    port = 8799
    redirect = f"http://127.0.0.1:{port}"
    code_holder = {}

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            code_holder["code"] = q.get("code", [None])[0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Gmail connected (read-only). You can close this tab.")

        def log_message(self, *a):
            pass

    url = c["auth_uri"] + "?" + urllib.parse.urlencode({
        "client_id": c["client_id"], "redirect_uri": redirect, "response_type": "code",
        "scope": SCOPE, "access_type": "offline", "prompt": "consent"})
    print("Opening browser for Google sign-in (read-only Gmail access)…\n" + url)
    webbrowser.open(url)
    srv = HTTPServer(("127.0.0.1", port), H)
    while "code" not in code_holder:
        srv.handle_request()
    if not code_holder["code"]:
        sys.exit("Authorization was cancelled.")
    tok = post(c["token_uri"], {"code": code_holder["code"], "client_id": c["client_id"],
                                "client_secret": c["client_secret"], "redirect_uri": redirect,
                                "grant_type": "authorization_code"})
    tok["expires_at"] = time.time() + tok.get("expires_in", 3600) - 60
    json.dump(tok, open(TOKEN, "w"))
    os.chmod(TOKEN, 0o600)
    print("Saved token to data/gmail_token.json")


def access_token():
    if not os.path.exists(TOKEN):
        sys.exit("Not connected. Run: python3 scripts/gmail_fetch.py --auth")
    tok = json.load(open(TOKEN))
    if time.time() >= tok.get("expires_at", 0):
        c = client()
        new = post(c["token_uri"], {"refresh_token": tok["refresh_token"], "client_id": c["client_id"],
                                    "client_secret": c["client_secret"], "grant_type": "refresh_token"})
        tok.update(new)
        tok["expires_at"] = time.time() + new.get("expires_in", 3600) - 60
        json.dump(tok, open(TOKEN, "w"))
    return tok["access_token"]


def get(path, token, **params):
    url = f"{API}/{path}" + ("?" + urllib.parse.urlencode(params, doseq=True) if params else "")
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def body_text(payload):
    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return base64.urlsafe_b64decode(payload["body"]["data"] + "==").decode("utf-8", "replace")
    for part in payload.get("parts", []) or []:
        t = body_text(part)
        if t:
            return t
    return ""


def fetch(days, include_seen):
    token = access_token()
    seen = set()
    if not include_seen and os.path.exists(DB):
        con = sqlite3.connect(DB)
        seen = {r[0] for r in con.execute("SELECT external_id FROM communications WHERE external_id IS NOT NULL")}
    res = get("messages", token, q=f"newer_than:{days}d {QUERY}", maxResults=100)
    out = []
    for m in res.get("messages", []):
        if m["id"] in seen:
            continue
        msg = get(f"messages/{m['id']}", token, format="full")
        h = {x["name"].lower(): x["value"] for x in msg["payload"].get("headers", [])}
        out.append({"id": m["id"], "thread_id": msg.get("threadId"), "from": h.get("from"), "to": h.get("to"),
                    "subject": h.get("subject"), "date": h.get("date"), "snippet": msg.get("snippet"),
                    "body": body_text(msg["payload"])[:4000]})
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if "--auth" in sys.argv:
        paths.refuse_in_runtime("gmail_fetch.py --auth")
        auth()
    else:
        d = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 3
        fetch(d, "--all" in sys.argv)
