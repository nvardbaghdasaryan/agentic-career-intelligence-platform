#!/usr/bin/env python3
"""Is a job listing still open? Stdlib only.

Usage:
  check_open.py <url> [--published YYYY-MM-DD]          -> {"url", "open": true|false|null, "reason"}
  check_open.py --batch < candidates.json               -> same list with "open"/"open_reason" added

Rules
- Greenhouse / Lever / Ashby / RSS / Remotive / RemoteOK candidates come from a live feed: present = open.
- Telegram posts (t.me): open if published within scout.max_age_days (default 21), unknown date = open.
- Other URLs: fetch the page; 404/410 or "no longer accepting / position filled / expired" text = closed.
- Network errors or pages that block scripts = null (unknown): keep the listing, flag it, never drop it silently.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402
ROOT = paths.CODE_DIR
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) personal-job-search-assistant"}
FEED_HOSTS = ("greenhouse.io", "lever.co", "ashbyhq.com", "remotive.com", "remoteok.com", "weworkremotely.com",
              "jobicy.com", "himalayas.app")
CLOSED_PATTERNS = re.compile(
    r"no longer (accepting|available|open)|position (has been )?(filled|closed)|job (has )?expired|"
    r"this (job|position|posting) (is )?(closed|no longer)|applications? (are )?closed|vacancy (is )?closed|"
    r"page (you were looking for|not found)|job not found",
    re.I)


def max_age_days():
    try:
        m = re.search(r"max_age_days:\s*(\d+)", open(paths.PROFILE).read())
        return int(m.group(1)) if m else 21
    except OSError:
        return 21


def parse_date(s):
    if not s:
        return None
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S.%f%z", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d",
                "%a, %d %b %Y %H:%M:%S %z", "%a, %d %b %Y %H:%M:%S %Z"):
        try:
            d = datetime.strptime(s.replace("Z", "+0000") if "T" in s else s, fmt)
            return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def check(url, published=None, from_feed=False):
    if not url:
        return None, "no URL"
    if not paths.is_public_url(url):
        return None, "refused: non-public URL"
    host = re.sub(r"^https?://", "", url).split("/")[0].lower()
    pub = parse_date(published)
    if pub and pub < datetime.now(timezone.utc) - timedelta(days=max_age_days()):
        return False, f"older than {max_age_days()} days"
    if "t.me" in host:
        return True, "Telegram post within age limit" if pub else "Telegram post, date unknown"
    if from_feed and any(h in host for h in FEED_HOSTS):
        return True, "present in live feed"
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=20) as r:
            final = r.geturl()
            text = r.read(400_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in (404, 410):
            return False, f"HTTP {e.code}"
        return None, f"HTTP {e.code} (unknown)"
    except Exception as e:  # timeouts, TLS, blocked
        return None, f"unreachable: {str(e)[:60]}"
    visible = re.sub(r"<script.*?</script>|<style.*?</style>", " ", text, flags=re.S | re.I)
    visible = re.sub(r"<[^>]+>", " ", visible)
    m = CLOSED_PATTERNS.search(visible)
    if m:
        return False, f'page says "{m.group(0)}"'
    if re.search(r"(error=true|/jobs/?$|/careers/?$)", final) and final.rstrip("/") != url.rstrip("/"):
        return False, "redirected to the jobs index (posting removed)"
    return True, "page loads, no closed notice"


def main():
    if "--batch" in sys.argv:
        data = json.load(sys.stdin)
        cands = data.get("candidates", data) if isinstance(data, dict) else data
        for c in cands:
            ok, why = check(c.get("url"), c.get("published_at"), from_feed=bool(c.get("source_id")) and not c.get("needs_parsing"))
            c["open"], c["open_reason"] = ok, why
        print(json.dumps({"candidates": cands,
                          "closed": sum(1 for c in cands if c["open"] is False),
                          "unknown": sum(1 for c in cands if c["open"] is None)}, ensure_ascii=False, indent=2))
        return
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pub = sys.argv[sys.argv.index("--published") + 1] if "--published" in sys.argv else None
    ok, why = check(sys.argv[1], pub)
    print(json.dumps({"url": sys.argv[1], "open": ok, "reason": why}))


if __name__ == "__main__":
    main()
