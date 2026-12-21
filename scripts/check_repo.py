#!/usr/bin/env python3
"""Secret + personal-data gate for the git repo. Stdlib only.

  python3 scripts/check_repo.py              # scan files staged or tracked by git (default)
  python3 scripts/check_repo.py --all        # scan every file in the repo folder (pre-git / pre-publish)
  python3 scripts/check_repo.py --history    # scan the full git history (run before making the repo public)

Blocks: API tokens and keys, private keys, e-mail addresses, phone numbers, and any word listed
in your private PII list ($ACIP_DATA_DIR/config/pii-words.txt: one word per line, e.g. your name,
employers, city). That list lives outside the repo, so it is never committed itself.
Exit code 1 if anything is found. The pre-commit hook (scripts/hooks/pre-commit) runs this.
"""
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402

ROOT = paths.CODE_DIR
PII_FILE = os.path.join(paths.DATA_HOME, "config", "pii-words.txt")

PATTERNS = {
    "telegram bot token": r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b",
    "anthropic key": r"sk-ant-[A-Za-z0-9_-]{20,}",
    "openai-style key": r"\bsk-[A-Za-z0-9]{32,}",
    "github token": r"\bgh[pousr]_[A-Za-z0-9]{30,}",
    "aws access key": r"\bAKIA[0-9A-Z]{16}\b",
    "google api key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "google oauth secret": r"GOCSPX-[A-Za-z0-9_-]{20,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "e-mail address": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "phone number": r"(?<![\w.:/-])\+\d{1,3}[ -]?\(?\d{2,3}\)?[ -]?\d{2,4}[ -]?\d{2,4}(?:[ -]?\d{2,4})?\b",
    "home path": r"/Users/(?!<|\$|you\b|name\b)[a-z][\w.-]+/",
}
ALLOWED_EMAILS = re.compile(r"(@(example\.(com|org)|[\w.-]+\.example|users\.noreply\.github\.com|anthropic\.com|acip\.local)"
                            r"|^no-?reply@[\w.-]+)$", re.I)
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules", "runtime"}
SKIP_FILES = {"check_repo.py"}  # this file holds the patterns themselves
SKIP_EXT = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".docx", ".db", ".woff", ".woff2"}


def pii_words():
    try:
        with open(PII_FILE, encoding="utf-8") as f:
            return [w.strip() for w in f if w.strip() and not w.startswith("#")]
    except OSError:
        return []


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True).stdout


def candidate_files(mode):
    if mode == "all" or not os.path.isdir(os.path.join(ROOT, ".git")):
        out = []
        for d, dirs, files in os.walk(ROOT):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not os.path.islink(os.path.join(d, x))]
            for f in files:
                p = os.path.join(d, f)
                if not os.path.islink(p):
                    out.append(os.path.relpath(p, ROOT))
        return out
    staged = git("diff", "--cached", "--name-only", "--diff-filter=ACMR").split()
    tracked = git("ls-files").split()
    return sorted(set(staged) | set(tracked))


def is_ignored(rel):
    return os.path.isdir(os.path.join(ROOT, ".git")) and bool(git("check-ignore", rel).strip())


def scan_text(text, where, words, hits):
    for line_no, line in enumerate(text.splitlines(), 1):
        for name, rx in PATTERNS.items():
            for m in re.finditer(rx, line):
                if name == "e-mail address" and ALLOWED_EMAILS.search(m.group(0)):
                    continue
                hits.append((where, line_no, name, m.group(0)))
        low = line.lower()
        for w in words:
            if re.search(r"(?<![a-z])" + re.escape(w.lower()) + r"(?![a-z])", low):
                hits.append((where, line_no, "personal word", w))


def mask(s):
    return s if len(s) <= 6 else s[:3] + "…" + s[-2:]


def main():
    mode = "history" if "--history" in sys.argv else "all" if "--all" in sys.argv else "tracked"
    words = pii_words()
    hits = []
    if mode == "history":
        log = git("log", "-p", "--all", "--no-color", "--format=commit %H")
        scan_text(log, "git history", words, hits)
    else:
        for rel in candidate_files(mode):
            if (os.path.basename(rel) in SKIP_FILES or os.path.splitext(rel)[1].lower() in SKIP_EXT
                    or (mode == "all" and is_ignored(rel))):
                continue
            p = os.path.join(ROOT, rel)
            if not os.path.isfile(p):
                continue
            try:
                with open(p, encoding="utf-8") as f:
                    scan_text(f.read(), rel, words, hits)
            except (UnicodeDecodeError, OSError):
                continue
    if not words:
        print(f"note: no personal-word list at {PII_FILE} (add your name, employers, city: one per line)")
    if hits:
        print(f"BLOCKED: {len(hits)} finding(s). Values are masked.")
        for where, ln, name, val in hits[:200]:
            print(f"  {where}:{ln}  {name}: {mask(val)}")
        sys.exit(1)
    print(f"OK: no secrets or personal data found ({mode}).")


if __name__ == "__main__":
    main()
