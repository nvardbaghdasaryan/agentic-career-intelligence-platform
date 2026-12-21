#!/usr/bin/env python3
"""Validate a tailored application package before it is marked complete.

Usage:  validate_docs.py <role-folder-under-output>     e.g. output/acme-tpm   or   acme-tpm
Prints JSON {"ok": bool, "cv": "...", "problems": [...]} and exits 0 if ok, 1 if not.

Checks (latest version N):
- cv-vN.md exists, >= 1,500 chars, has a name heading and Experience + Skills/Education sections
- cover-letter-vN.md exists, 120–450 words
- cv-vN.docx and cover-letter-vN.docx exist, are real Word files, and show no raw markdown (#, **)
- change-matrix.md exists and is non-empty
- critical-tests.md exists with all four tests and a fit score line
"""
import json
import os
import re
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402


def docx_text(p):
    """Plain text of a .docx via the stdlib reader in md_to_docx (works on macOS and Linux)."""
    from md_to_docx import docx_text as _dt
    return _dt(p) if zipfile.is_zipfile(p) else None


def latest(folder, prefix):
    vs = [int(m.group(1)) for f in os.listdir(folder) for m in [re.fullmatch(prefix + r"-v(\d+)\.md", f)] if m]
    return max(vs) if vs else None


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    arg = sys.argv[1]
    folder = paths.data_path(arg if arg.startswith("output/") else os.path.join("output", arg))
    folder = paths.require_inside(folder, paths.OUTPUT_DIR, "role folder")
    problems = []
    if not os.path.isdir(folder):
        print(json.dumps({"ok": False, "problems": ["role folder not found"]}))
        sys.exit(1)
    n = latest(folder, "cv")
    if not n:
        problems.append("no cv-vN.md")
    else:
        cv = open(os.path.join(folder, f"cv-v{n}.md"), encoding="utf-8").read()
        if len(cv) < 1500:
            problems.append(f"cv-v{n}.md too short ({len(cv)} chars)")
        if not re.search(r"^#\s+\S", cv, re.M):
            problems.append("CV has no name heading")
        if not re.search(r"^##\s+.*experience", cv, re.M | re.I):
            problems.append("CV has no Experience section")
        if not re.search(r"^##\s+.*(skills|education)", cv, re.M | re.I):
            problems.append("CV has no Skills/Education section")
        for kind in ("cv", "cover-letter"):
            d = os.path.join(folder, f"{kind}-v{n}.docx")
            t = docx_text(d) if os.path.exists(d) else None
            if t is None:
                problems.append(f"{kind}-v{n}.docx missing or not a Word file")
            elif re.search(r"^\s*#{1,3} |\*\*", t, re.M):
                problems.append(f"{kind}-v{n}.docx shows raw markdown")
        cl = os.path.join(folder, f"cover-letter-v{n}.md")
        if not os.path.exists(cl):
            problems.append(f"cover-letter-v{n}.md missing")
        else:
            words = len(re.findall(r"\b\w+\b", open(cl, encoding="utf-8").read()))
            if not 120 <= words <= 450:
                problems.append(f"cover letter length {words} words (expected 120–450)")
    pick = lambda base: next((os.path.join(folder, f) for f in (f"{base}-v{n}.md", f"{base}.md") if n and os.path.exists(os.path.join(folder, f))), os.path.join(folder, f"{base}.md"))
    cm = pick("change-matrix")
    if not os.path.exists(cm) or os.path.getsize(cm) < 200:
        problems.append("change-matrix.md missing or empty")
    ct = pick("critical-tests")
    if not os.path.exists(ct):
        problems.append("critical-tests.md missing")
    else:
        t = open(ct, encoding="utf-8").read()
        for name in ("Rejection", "Weakness", "STAR", "Gap-to-Evidence"):
            if not re.search(name, t, re.I):
                problems.append(f"critical-tests.md lacks the {name} test")
        if not re.search(r"Fit score:\s*\d+", t):
            problems.append("critical-tests.md lacks the fit score line")
    out = {"ok": not problems, "cv": f"cv-v{n}.md" if n else None, "problems": problems}
    print(json.dumps(out))
    sys.exit(0 if out["ok"] else 1)


if __name__ == "__main__":
    main()
