#!/usr/bin/env python3
"""Convert a CV / cover-letter markdown file into a clean, formatted Word .docx. No installs needed.

Engine, first available: macOS `textutil` (richest styling) -> `pandoc` -> built-in writer (stdlib, any OS).

Usage:
  md_to_docx.py <file.md> [<file.md> ...]     -> writes <file>.docx next to each
  md_to_docx.py --fix-all                      -> re-exports every output/*/(cv|cover-letter)-v*.md whose .docx shows raw markdown
"""
import glob
import html
import os
import re
import subprocess
import sys
import tempfile
import shutil
import zipfile
from xml.sax.saxutils import escape as _x

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402
ROOT = paths.CODE_DIR


def inline(s):
    s = html.escape(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<i>\1</i>", s)
    return s


def to_html(md):
    out, in_list, table = [], False, []

    def flush():
        if table:
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table if not re.fullmatch(r"\|?[\s:|-]+\|?", r.strip())]
            if rows:
                out.append('<table border="1" cellpadding="4" style="border-collapse:collapse">' + "".join(
                    "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table>")
            table.clear()

    for line in md.splitlines():
        t = line.rstrip()
        if t.lstrip().startswith("|"):
            table.append(t)
            continue
        flush()
        if t.startswith(("- ", "* ")):
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{inline(t[2:])}</li>")
            continue
        if in_list:
            out.append("</ul>")
            in_list = False
        if not t.strip() or t.strip() in ("---", "***"):
            continue
        m = re.match(r"^(#{1,3})\s+(.*)", t)
        if m:
            size = {1: "20pt", 2: "12pt", 3: "11pt"}[len(m.group(1))]
            color = "#782F40" if len(m.group(1)) < 3 else "#302321"
            upper = "text-transform:uppercase;letter-spacing:1px;" if len(m.group(1)) == 2 else ""
            out.append(f'<p style="font-size:{size};font-weight:bold;color:{color};{upper}margin:10pt 0 3pt">{inline(m.group(2))}</p>')
        else:
            out.append(f"<p>{inline(t)}</p>")
    flush()
    if in_list:
        out.append("</ul>")
    return ('<html><head><meta charset="utf-8"></head><body style="font-family:Calibri,Helvetica,Arial;'
            'font-size:10.5pt;color:#302321">' + "".join(out) + "</body></html>")


def _runs(text, size=21, bold=False, color="302321"):
    """Markdown inline (**bold**, *italic*) -> WordprocessingML runs (rPr in schema order: b, i, color, sz)."""
    out = []
    for part in re.split(r"(\*\*.+?\*\*|(?<!\*)\*(?!\s).+?(?<!\s)\*(?!\*))", text):
        if not part:
            continue
        b, i = bold, False
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            part, b = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, i = part[1:-1], True
        rpr = f'{"<w:b/>" if b else ""}{"<w:i/>" if i else ""}<w:color w:val="{color}"/><w:sz w:val="{size}"/>'
        out.append(f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{_x(part)}</w:t></w:r>')
    return "".join(out)


def _para(text, size=21, bold=False, color="302321", before=0, after=60, bullet=False):
    ppr = f'<w:spacing w:before="{before}" w:after="{after}"/>'
    if bullet:
        ppr += '<w:ind w:left="360" w:hanging="220"/>'
        text = "\u2022  " + text
    return f"<w:p><w:pPr>{ppr}</w:pPr>{_runs(text, size, bold, color)}</w:p>"


def builtin_docx(md, docx):
    """Minimal, valid .docx from markdown using only the standard library."""
    body = []
    for line in md.splitlines():
        t = line.rstrip()
        if not t.strip() or t.strip() in ("---", "***") or re.fullmatch(r"\|?[\s:|-]+\|?", t.strip()):
            continue
        m = re.match(r"^(#{1,3})\s+(.*)", t)
        if m:
            lvl = len(m.group(1))
            body.append(_para(m.group(2), size={1: 40, 2: 24, 3: 22}[lvl], bold=True,
                              color="782F40" if lvl < 3 else "302321", before=200 if lvl > 1 else 0))
        elif t.startswith(("- ", "* ")):
            body.append(_para(t[2:], bullet=True))
        elif t.lstrip().startswith("|"):
            body.append(_para("  |  ".join(c.strip() for c in t.strip().strip("|").split("|"))))
        else:
            body.append(_para(t))
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
           + "".join(body) + '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
           '<w:pgMar w:top="1000" w:right="1000" w:bottom="1000" w:left="1000"/></w:sectPr></w:body></w:document>')
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" '
                   'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr("word/document.xml", doc)


def convert(md_path):
    md_path = paths.require_inside(md_path, paths.OUTPUT_DIR, "markdown file")
    if not md_path.endswith(".md"):
        raise SystemExit("Refused: only .md files")
    docx = re.sub(r"\.md$", ".docx", md_path)
    md = open(md_path, encoding="utf-8").read()
    engine = os.environ.get("ACIP_DOCX_ENGINE") or ("textutil" if shutil.which("textutil") else "pandoc" if shutil.which("pandoc") else "builtin")
    if engine == "builtin":
        builtin_docx(md, docx)
        return docx
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(to_html(md))
        tmp = f.name
    try:
        cmd = (["textutil", "-convert", "docx", "-format", "html", "-inputencoding", "UTF-8", "-output", docx, tmp]
               if engine == "textutil" else ["pandoc", "-f", "html", "-t", "docx", "-o", docx, tmp])
        subprocess.run(cmd, check=True, capture_output=True)
    finally:
        os.unlink(tmp)
    return docx


def docx_text(docx):
    """Plain text of a .docx (stdlib: reads word/document.xml), or None if unreadable."""
    try:
        with zipfile.ZipFile(docx) as z:
            xml = z.read("word/document.xml").decode("utf-8", "replace")
    except Exception:
        return None
    xml = re.sub(r"</w:p>", "\n", xml)
    return html.unescape(re.sub(r"<[^>]+>", "", xml))


def has_raw_markdown(docx):
    txt = docx_text(docx)
    if txt is None:
        return True
    return bool(re.search(r"^\s*#{1,3} |\*\*", txt, re.M))


def main():
    if "--fix-all" in sys.argv:
        files = sorted(glob.glob(os.path.join(paths.OUTPUT_DIR, "*", "cv-v*.md")) + glob.glob(os.path.join(paths.OUTPUT_DIR, "*", "cover-letter-v*.md")))
        fixed = [convert(p) for p in files if not os.path.exists(p[:-3] + ".docx") or has_raw_markdown(p[:-3] + ".docx")]
        print(f"re-exported {len(fixed)} of {len(files)}")
        for f in fixed:
            print(" ", os.path.relpath(f, ROOT))
        return
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for p in sys.argv[1:]:
        print(convert(p))


if __name__ == "__main__":
    main()
