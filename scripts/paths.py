"""Single source of truth for where code and private data live.

Code (git-tracked)  : this repository.
Private data (never in git): $ACIP_DATA_DIR (legacy name: $JFA_DATA_DIR)
  default macOS: ~/Library/Application Support/ACIP   Linux: ${XDG_DATA_HOME:-~/.local/share}/acip
  data/      jobs.db, master CV, experience banks, runs/, Gmail token
  output/    tailored CVs, cover letters, reports
  config/    profile.yaml (search + autopilot settings)
  .env       Telegram secrets
  logs/      server logs
Stored document paths are relative to DATA_HOME (e.g. "output/<role>/cv-v1.md").
A hosted version only needs to point ACIP_DATA_DIR (or these constants) at its own storage.
"""
import ipaddress
import os
import socket
import sys
from urllib.parse import urlparse

CODE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _default_data_home():
    if sys.platform == "darwin":
        new = os.path.expanduser("~/Library/Application Support/ACIP")
        legacy = os.path.expanduser("~/Library/Application Support/JobFinderAgent")
        return legacy if os.path.isdir(legacy) and not os.path.isdir(new) else new
    base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return os.path.join(base, "acip")


DATA_HOME = os.path.realpath(os.path.expanduser(
    os.environ.get("ACIP_DATA_DIR") or os.environ.get("JFA_DATA_DIR") or _default_data_home()))
DATA_DIR = os.path.join(DATA_HOME, "data")
OUTPUT_DIR = os.path.join(DATA_HOME, "output")
RUNS_DIR = os.path.join(DATA_DIR, "runs")
LOGS_DIR = os.path.join(DATA_HOME, "logs")
PROFILE = os.path.join(DATA_HOME, "config", "profile.yaml")
ENV_FILE = os.path.join(DATA_HOME, ".env")
DB_PATH = os.environ.get("JOBS_DB", os.path.join(DATA_DIR, "jobs.db"))
DEMO_DB = os.path.join(DATA_DIR, "demo.db")
RUNTIME = "1" in (os.environ.get("ACIP_RUNTIME"), os.environ.get("JFA_RUNTIME"))  # set for autonomous engine runs


def data_path(rel):
    """Resolve a stored relative path (e.g. 'output/x/cv-v1.md') inside DATA_HOME."""
    return os.path.realpath(os.path.join(DATA_HOME, rel))


def inside(path, base):
    """True only if path (after resolving symlinks and '..') is inside base."""
    p, b = os.path.realpath(path), os.path.realpath(base)
    return p == b or p.startswith(b + os.sep)


def require_inside(path, base, what="file"):
    if not inside(path, base):
        raise SystemExit(f"Refused: {what} must be inside {base}")
    return os.path.realpath(path)


def is_public_url(url):
    """Block localhost / private-network targets (protects the dashboard and LAN from fetched URLs)."""
    try:
        u = urlparse(url)
        if u.scheme not in ("http", "https") or not u.hostname:
            return False
        host = u.hostname
        if host in ("localhost",) or host.endswith(".local"):
            return False
        for info in socket.getaddrinfo(host, None):
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return False
        return True
    except Exception:
        return False


def refuse_in_runtime(action):
    if RUNTIME:
        raise SystemExit(f"Refused: '{action}' is not allowed in autonomous runs. Run it yourself in Terminal.")
