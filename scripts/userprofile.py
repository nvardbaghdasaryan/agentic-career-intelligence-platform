"""Who the platform works for: name, timezone and home country, read from config/profile.yaml.

profile.yaml (user block):
  user:
    name: Alex
    timezone: Europe/Lisbon      # IANA name; used for schedules and reports
    home_country: Portugal       # location tier 3 = roles in this country (remote/hybrid)
    home_city: Lisbon

Stdlib only: a tiny reader for this flat block, no YAML dependency.
"""
import datetime as _dt
import os
import re

import paths

DEFAULTS = {"name": "", "timezone": "", "home_country": "", "home_city": ""}


def _system_tz():
    tz = os.environ.get("TZ", "")
    if tz and "/" in tz:
        return tz.lstrip(":")
    try:  # /etc/localtime -> .../zoneinfo/Region/City (macOS and Linux)
        link = os.path.realpath("/etc/localtime")
        if "zoneinfo/" in link:
            return link.split("zoneinfo/", 1)[1]
    except OSError:
        pass
    return "UTC"


def load(profile_path=None):
    cfg = dict(DEFAULTS)
    try:
        with open(profile_path or paths.PROFILE, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        text = ""
    m = re.search(r"^user:\n((?:[ \t]+.*\n?)*)", text, re.M)
    if m:
        for k in DEFAULTS:
            v = re.search(rf"^\s+{k}:\s*([^#\n]*)", m.group(1), re.M)
            if v:
                cfg[k] = v.group(1).strip().strip("\"'")
    if not cfg["timezone"]:  # older profiles kept the timezone under reports:
        v = re.search(r"^\s+timezone:\s*([\w/+-]+)", text, re.M)
        cfg["timezone"] = v.group(1) if v else _system_tz()
    if not cfg["home_country"]:  # older profiles: home_base: City, Country
        v = re.search(r"^home_base:\s*([^#\n]+)", text, re.M)
        if v:
            parts = [p.strip() for p in v.group(1).split(",")]
            cfg["home_country"] = parts[-1]
            cfg["home_city"] = cfg["home_city"] or (parts[0] if len(parts) > 1 else "")
    cfg["home_label"] = cfg["home_country"] or "Home country"
    return cfg


def now(cfg=None):
    tz = (cfg or load())["timezone"]
    try:
        from zoneinfo import ZoneInfo
        return _dt.datetime.now(ZoneInfo(tz))
    except Exception:
        return _dt.datetime.now().astimezone()
