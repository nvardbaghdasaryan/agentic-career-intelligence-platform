#!/usr/bin/env python3
"""ACIP first-run setup. Stdlib only, macOS + Linux. Safe to re-run: never overwrites your data.

Interactive:      python3 scripts/setup.py
Non-interactive:  python3 scripts/setup.py --yes --name Alex --timezone Europe/Lisbon \
                    --home-country Portugal --home-city Lisbon --roles "Program Manager,Project Manager" \
                    --cv ~/cv.md [--no-service] [--no-venv]

Creates (in $ACIP_DATA_DIR, private, mode 700/600):
  config/profile.yaml       from config/profile.example.yaml + your answers
  data/jobs.db              empty database (schema + migrations)
  data/master_cv.md         your CV (raw); run /onboard in Claude Code to convert it into evidence format
  data/experience_bank.md   empty bank for experience not on your CV
  data/evidence/            optional detailed evidence banks (*.md)
  output/ logs/ .env        tailored documents, logs, secrets (Telegram)
"""
import argparse
import os
import re
import shutil
import sqlite3
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paths  # noqa: E402
import userprofile  # noqa: E402

CODE = paths.CODE_DIR
OK, WARN = ("\033[32m✓\033[0m", "\033[33m!\033[0m") if sys.stdout.isatty() else ("✓", "!")


def ask(prompt, default="", yes=False):
    if yes:
        return default
    v = input(f"{prompt}{f' [{default}]' if default else ''}: ").strip()
    return v or default


def private_dir(p):
    os.makedirs(p, exist_ok=True)
    os.chmod(p, 0o700)


def write_private(p, text):
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(p, 0o600)


def build_profile(name, tz, country, city, roles):
    text = open(os.path.join(CODE, "config", "profile.example.yaml"), encoding="utf-8").read()
    user = (f"user:\n  name: {name}\n  timezone: {tz}\n  home_country: {country}\n  home_city: {city}\n")
    text = re.sub(r"^user:\n(?:[ \t]+.*\n?)*", user, text, count=1, flags=re.M)
    if roles:
        block = "target_roles:\n" + "".join(f"  - {r.strip()}\n" for r in roles if r.strip())
        text = re.sub(r"^target_roles:\n(?:[ \t]+-.*\n?)*", block, text, count=1, flags=re.M)
    text = re.sub(r"^# Copy to .*\n", "# Your private profile. Agents read it on every run. Edit freely.\n", text, count=1, flags=re.M)
    return text


def init_db():
    con = sqlite3.connect(paths.DB_PATH)
    con.executescript(open(os.path.join(CODE, "scripts", "schema.sql"), encoding="utf-8").read())
    import db as jobsdb
    jobsdb.DB_PATH = paths.DB_PATH
    jobsdb.migrate(con)
    con.commit()
    con.close()
    os.chmod(paths.DB_PATH, 0o600)


def main():
    ap = argparse.ArgumentParser(description="ACIP first-run setup")
    ap.add_argument("--yes", action="store_true", help="non-interactive: accept defaults / given flags")
    ap.add_argument("--name"); ap.add_argument("--timezone"); ap.add_argument("--home-country"); ap.add_argument("--home-city")
    ap.add_argument("--roles", help="comma-separated target roles")
    ap.add_argument("--cv", help="path to your CV as .md or .txt")
    ap.add_argument("--no-service", action="store_true"); ap.add_argument("--no-venv", action="store_true")
    a = ap.parse_args()
    paths.refuse_in_runtime("setup.py")

    print("\n  ACIP · Agentic Career Intelligence Platform: setup\n")
    print(f"  Private data folder: {paths.DATA_HOME}\n")
    for d in (paths.DATA_HOME, paths.DATA_DIR, paths.RUNS_DIR, os.path.join(paths.DATA_DIR, "evidence"),
              paths.OUTPUT_DIR, paths.LOGS_DIR, os.path.dirname(paths.PROFILE)):
        private_dir(d)

    # 1. Profile
    if os.path.exists(paths.PROFILE):
        print(f"  {OK} profile exists, kept: {paths.PROFILE}")
    else:
        sys_tz = userprofile._system_tz()
        name = a.name or ask("Your first name (dashboard greeting)", "", a.yes)
        tz = a.timezone or ask("Your timezone (IANA, e.g. Europe/Berlin)", sys_tz, a.yes)
        country = a.home_country or ask("Home country (location tier 3)", "", a.yes)
        city = a.home_city or ask("Home city", "", a.yes)
        roles = (a.roles or ask("Target roles, comma-separated", "", a.yes)).split(",") if (a.roles or not a.yes) else []
        write_private(paths.PROFILE, build_profile(name, tz, country, city, [r for r in roles if r.strip()]))
        print(f"  {OK} profile written: {paths.PROFILE}")

    # 2. Database
    if os.path.exists(paths.DB_PATH):
        print(f"  {OK} database exists, kept")
    else:
        init_db()
        print(f"  {OK} database created")

    # 3. CV + experience bank
    cv_dst = os.path.join(paths.DATA_DIR, "master_cv.md")
    if os.path.exists(cv_dst):
        print(f"  {OK} master CV exists, kept")
    else:
        src = a.cv or ask("Path to your CV as .md or .txt (Enter to skip, fill later)", "", a.yes)
        tmpl = open(os.path.join(CODE, "templates", "master_cv.template.md"), encoding="utf-8").read()
        if src and os.path.isfile(os.path.expanduser(src)):
            raw = open(os.path.expanduser(src), encoding="utf-8", errors="replace").read()
            write_private(cv_dst, tmpl + "\n\n## Raw CV (to convert)\n\n" + raw)
            print(f"  {OK} CV imported. Next: open Claude Code here and run /onboard to convert it")
        else:
            write_private(cv_dst, tmpl)
            print(f"  {WARN} CV template created: fill {cv_dst} or paste your CV under '## Raw CV (to convert)'")
    bank = os.path.join(paths.DATA_DIR, "experience_bank.md")
    if not os.path.exists(bank):
        shutil.copy(os.path.join(CODE, "templates", "experience_bank.template.md"), bank)
        os.chmod(bank, 0o600)
        print(f"  {OK} experience bank created")

    # 4. Secrets file + PII list (both private)
    if not os.path.exists(paths.ENV_FILE):
        write_private(paths.ENV_FILE, open(os.path.join(CODE, ".env.example"), encoding="utf-8").read())
        print(f"  {OK} .env created (Telegram optional: python3 scripts/notify.py --set-token)")
    pii = os.path.join(paths.DATA_HOME, "config", "pii-words.txt")
    if not os.path.exists(pii):
        write_private(pii, "# Words that must never be committed to git (your name, employers, city). One per line.\n")

    # 5. Local symlinks so Claude Code agents see data/, output/, config/profile.yaml, .env inside the repo
    for rel, target in (("data", paths.DATA_DIR), ("output", paths.OUTPUT_DIR), (".env", paths.ENV_FILE),
                        (os.path.join("config", "profile.yaml"), paths.PROFILE)):
        link = os.path.join(CODE, rel)
        if os.path.islink(link) or os.path.exists(link):
            continue
        os.symlink(target, link)
    print(f"  {OK} repo links: data/ output/ config/profile.yaml .env -> private folder")

    # 6. Virtual environment (stdlib only, isolates the interpreter the service uses)
    venv = os.path.join(CODE, ".venv")
    if not a.no_venv and not os.path.exists(venv):
        subprocess.run([sys.executable, "-m", "venv", venv], check=True)
        print(f"  {OK} virtual environment: .venv")

    # 7. Git safety hook
    if os.path.isdir(os.path.join(CODE, ".git")):
        subprocess.run(["git", "-C", CODE, "config", "core.hooksPath", "scripts/hooks"], check=False)
        print(f"  {OK} git pre-commit secret/PII check enabled")

    # 8. Background service
    if not a.no_service and (a.yes or ask("Install the background service (dashboard + scheduler)? y/n", "y") == "y"):
        subprocess.run([os.path.join(CODE, "scripts", "service.sh"), "install"], check=False)

    claude = shutil.which("claude") or os.environ.get("CLAUDE_BIN")
    print("\n  Next steps")
    print("  1. Open the dashboard: http://localhost:8765  (or: python3 dashboard/server.py)")
    print("  2. In this folder, start Claude Code (`claude`) and run /onboard, then /sources and /scout")
    if not claude:
        print(f"  {WARN} Claude Code CLI not found. Install it (https://claude.com/claude-code) or set CLAUDE_BIN.")
    print()


if __name__ == "__main__":
    main()
