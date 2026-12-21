#!/usr/bin/env python3
"""Fetch openings from machine-readable sources in the registry. Stdlib only.

Supports fetch_method: greenhouse | lever | ashby | rss | telegram_web | remotive | remoteok
Sources with fetch_method 'browser' (LinkedIn, most portals) are handled by the job-scout agent in Chrome.

Usage:
  fetch_jobs.py                 -> all active sources with a supported method
  fetch_jobs.py --source 12     -> one source
Prints JSON list of candidate vacancies whose title matches config target roles.
Does NOT write to the DB: job-scout reviews and stores them with db.py add-vacancy.
"""
import html
import json
import os
import re
import sqlite3
import sys
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402
ROOT = paths.CODE_DIR
DB_PATH = paths.DB_PATH
PROFILE = paths.PROFILE
UA = {"User-Agent": "Mozilla/5.0 (personal job-search assistant)"}


def target_roles():
    roles, on = [], False
    for line in open(PROFILE):
        if line.startswith("target_roles:"):
            on = True
            continue
        if on:
            m = re.match(r"\s+-\s+(.+)", line)
            if m:
                roles.append(m.group(1).strip())
            elif line.strip() and not line.startswith(" "):
                break
    return roles


def role_patterns(roles):
    pats = set()
    for r in roles:
        variants = [r]
        if "/" in r:  # "AI / GenAI Delivery Manager" -> "AI Delivery Manager", "GenAI Delivery Manager"
            left, right = [s.strip() for s in r.split("/", 1)]
            tail = right.split()[1:]
            variants = [" ".join([left] + tail), right]
        for part in variants:
            words = [w for w in re.split(r"\W+", part.lower()) if w]
            if words:
                pats.add(r"\b" + r"\W+".join(map(re.escape, words)) + r"\b")
    # common variants
    pats |= {r"\btpm\b", r"\bdelivery\s+lead\b", r"\bprogram\s+lead\b", r"\bproject\s+lead\b",
             # Russian / Armenian equivalents for Telegram channels
             r"менеджер\w*\s+(проект|программ)", r"руководител\w*\s+(проект|программ)", r"проджект", r"\bpm\b",
             r"delivery[\s-]*менеджер", r"деливери", r"նախագծ\w*\s+ղեկավար", r"ծրագր\w*\s+ղեկավար", r"project\s+manager"}
    return [re.compile(p) for p in pats]


def get(url):
    if not paths.is_public_url(url):
        raise ValueError(f"refused non-public URL: {url[:80]}")
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def strip_html(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def from_greenhouse(src):
    data = json.loads(get(f"https://boards-api.greenhouse.io/v1/boards/{src['fetch_key']}/jobs?content=true"))
    for j in data.get("jobs", []):
        yield dict(company=src["name"], title=j["title"], url=j["absolute_url"],
                   location=(j.get("location") or {}).get("name"), published_at=j.get("updated_at"),
                   description=strip_html(html.unescape(j.get("content", ""))))


def from_lever(src):
    for j in json.loads(get(f"https://api.lever.co/v0/postings/{src['fetch_key']}?mode=json")):
        cat = j.get("categories", {})
        yield dict(company=src["name"], title=j["text"], url=j["hostedUrl"], location=cat.get("location"),
                   employment_type=cat.get("commitment"), work_arrangement=(j.get("workplaceType") or None),
                   description=j.get("descriptionPlain", ""))


def from_ashby(src):
    data = json.loads(get(f"https://api.ashbyhq.com/posting-api/job-board/{src['fetch_key']}?includeCompensation=true"))
    for j in data.get("jobs", []):
        yield dict(company=src["name"], title=j["title"], url=j.get("jobUrl"), location=j.get("location"),
                   employment_type=j.get("employmentType"), published_at=j.get("publishedAt"),
                   work_arrangement="remote" if j.get("isRemote") else None,
                   compensation=(j.get("compensation") or {}).get("compensationTierSummary"),
                   description=j.get("descriptionPlain", ""))


def from_rss(src):
    root = ET.fromstring(get(src["fetch_key"] or src["url"]))
    for it in root.iter("item"):
        title = it.findtext("title") or ""
        company = src["name"]
        if ":" in title and src["type"] in ("aggregator", "portal"):
            company, title = [s.strip() for s in title.split(":", 1)]
        yield dict(company=company, title=title, url=it.findtext("link"), published_at=it.findtext("pubDate"),
                   description=strip_html(it.findtext("description")))


def from_remotive(src):
    for j in json.loads(get("https://remotive.com/api/remote-jobs?category=project-management")).get("jobs", []):
        yield dict(company=j["company_name"], title=j["title"], url=j["url"], location=j.get("candidate_required_location"),
                   work_arrangement="remote", employment_type=j.get("job_type"), compensation=j.get("salary") or None,
                   published_at=j.get("publication_date"), description=strip_html(j.get("description")))


def from_remoteok(src):
    for j in json.loads(get("https://remoteok.com/api"))[1:]:
        yield dict(company=j.get("company"), title=j.get("position"), url=j.get("url"), location=j.get("location"),
                   work_arrangement="remote", published_at=j.get("date"), description=strip_html(j.get("description")))


def from_telegram_web(src):
    page = get(f"https://t.me/s/{src['fetch_key']}")
    for m in re.finditer(r'data-post="([^"]+)".*?<div class="tgme_widget_message_text[^>]*>(.*?)</div>', page, re.S):
        text = strip_html(m.group(2))
        first = text.split(". ")[0][:140]
        yield dict(company=src["name"], title=first, url=f"https://t.me/{m.group(1)}", description=text,
                   needs_parsing=True)


HANDLERS = {"greenhouse": from_greenhouse, "lever": from_lever, "ashby": from_ashby, "rss": from_rss,
            "remotive": from_remotive, "remoteok": from_remoteok, "telegram_web": from_telegram_web}


def main():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    sql = "SELECT * FROM sources WHERE active=1 AND fetch_method IN (%s)" % ",".join("?" * len(HANDLERS))
    params = list(HANDLERS)
    if "--source" in sys.argv:
        sql += " AND id=?"
        params.append(sys.argv[sys.argv.index("--source") + 1])
    pats = role_patterns(target_roles())
    results, errors = [], []
    for src in con.execute(sql, params):
        src = dict(src)
        try:
            n = 0
            for job in HANDLERS[src["fetch_method"]](src):
                hay = (job.get("title") or "") + (" " + job["description"][:400] if job.get("needs_parsing") else "")
                if any(p.search(hay.lower()) for p in pats):
                    job.update(source_id=src["id"], source_name=src["name"])
                    if job.get("description"):
                        job["description"] = job["description"][:8000]
                    results.append(job)
                    n += 1
            con.execute("UPDATE sources SET last_checked_at=datetime('now') WHERE id=?", (src["id"],))
        except Exception as e:  # keep going; report per-source failures
            errors.append({"source_id": src["id"], "name": src["name"], "error": str(e)[:200]})
    con.commit()
    print(json.dumps({"candidates": results, "errors": errors}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
