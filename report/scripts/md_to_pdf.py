"""Export an Obsidian report note to PDF with Microsoft Edge (no downloads).

Usage:
    py -3 md_to_pdf.py "<note>.md" [--vault <vault folder>] [--out <file>.pdf]
                       [--css <snippet>.css] [--keep-html]

Converts the Markdown the /report skill writes (headings, paragraphs, lists,
tables, code blocks, quotes, callouts, ![[image.png|600]] embeds and
[[#heading|text]] links) to HTML, adds the vault's report-pdf.css snippet,
and prints it to PDF with Edge in headless mode. The note is only read.
"""

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp"}

BASE_CSS = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
html { font-size: 10.5pt; }
body { font-family: "Segoe UI", Inter, Arial, sans-serif; line-height: 1.45;
       color: #1f1f1f; margin: 0; }
h1 { font-size: 1.9em; margin: 0 0 .4em; }
h2 { font-size: 1.5em; margin: 0 0 .5em; color: #1a5fb4; }
h3 { font-size: 1.15em; margin: 1.1em 0 .35em; color: #1a5fb4; }
p { margin: .35em 0 .6em; }
a { color: #1a73e8; text-decoration: none; }
code { font-family: Consolas, "Cascadia Mono", monospace; font-size: .9em;
       background: #f2f2f2; padding: 0 .2em; border-radius: 3px; }
pre { background: #f4f4f4; border-radius: 6px; padding: .6em .8em;
      margin: .4em 0 .8em; }
pre code { background: none; padding: 0; font-size: .85em; line-height: 1.35; }
img { display: block; margin: .3em 0 .1em; border-radius: 4px; }
table { border-collapse: collapse; width: 100%; margin: .4em 0 .8em;
        font-size: .9em; }
th, td { border: 1px solid #d0d0d0; padding: .25em .45em; text-align: left;
         vertical-align: top; }
th { background: #f0f0f0; }
td:first-child { white-space: nowrap; }
.figure { break-inside: avoid; page-break-inside: avoid; }
h1, h2, h3 { break-after: avoid; page-break-after: avoid; }
h3 + p { break-after: avoid; page-break-after: avoid; }
pre.short { break-inside: avoid !important; page-break-inside: avoid !important; }
blockquote { margin: .4em 0 .8em; padding: .2em .8em; border-left: 3px solid #c0c0c0;
             color: #333; }
ul, ol { margin: .3em 0 .7em; padding-left: 1.4em; }
li { margin: .1em 0; }
em { color: #1d7a3a; }
.callout { border-left: 4px solid #8a8a8a; background: #f5f5f5; border-radius: 4px;
           padding: .45em .8em; margin: .5em 0 .9em; }
.callout-title { font-weight: 600; margin-bottom: .2em; }
.callout-todo { border-left-color: #1a73e8; background: #eef4fe; }
.callout-todo .callout-title { color: #1a5fb4; }
.callout-content > :first-child { margin-top: 0; }
.callout-content > :last-child { margin-bottom: 0; }
"""


def slug(text):
    return "h-" + re.sub(r"[^0-9A-Za-z]+", "-", text).strip("-").lower()


def find_edge():
    for p in EDGE_PATHS:
        if os.path.exists(p):
            return p
    found = shutil.which("msedge")
    if found:
        return found
    sys.exit("Microsoft Edge was not found.")


def index_images(vault):
    images = {}
    for root, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if d not in (".git", ".obsidian", ".trash")]
        for f in files:
            if os.path.splitext(f)[1].lower() in IMAGE_EXT:
                images.setdefault(f.lower(), os.path.join(root, f))
    return images


class Converter:
    def __init__(self, images):
        self.images = images
        self.missing = []

    # ---------- inline ----------
    def inline(self, text):
        codes = []

        def keep_code(m):
            codes.append("<code>" + html.escape(m.group(2), quote=False) + "</code>")
            return "\x00%d\x00" % (len(codes) - 1)

        text = re.sub(r"(`+)(.+?)\1", keep_code, text)
        text = html.escape(text, quote=False)
        text = re.sub(r"!\[\[([^\]|]+)(?:\|(\d+))?\]\]", self._image, text)
        text = re.sub(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]", self._wikilink, text)
        text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
        text = re.sub(r"\*\*(?!\s)(.+?)(?<!\s)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![*\w])\*(?![\s*])(.+?)(?<![\s*])\*(?![*\w])", r"<em>\1</em>", text)
        text = re.sub(r"(?<!\w)_(?![\s_])(.+?)(?<![\s_])_(?!\w)", r"<em>\1</em>", text)
        text = re.sub(r"~~(.+?)~~", r"<del>\1</del>", text)
        return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)

    def _image(self, m):
        name, width = html.unescape(m.group(1)).strip(), m.group(2)
        path = self.images.get(os.path.basename(name).lower())
        if not path:
            self.missing.append(name)
            return '<span class="missing">[missing image: %s]</span>' % html.escape(name)
        style = ' style="width:%spx"' % width if width else ""
        return '<img src="%s"%s alt="">' % (Path(path).as_uri(), style)

    def _wikilink(self, m):
        target, label = html.unescape(m.group(1)), m.group(2)
        shown = label if label else html.escape(target.lstrip("#"))
        if target.startswith("#"):
            return '<a href="#%s">%s</a>' % (slug(target[1:]), shown)
        return shown  # links to other notes do not work in a PDF

    # ---------- blocks ----------
    def blocks(self, lines):
        out, i, n = [], 0, len(lines)
        while i < n:
            line = lines[i]
            stripped = line.strip()
            if not stripped:
                i += 1
                continue
            fence = re.match(r"^(`{3,}|~{3,})", line)
            if fence:
                mark, body = fence.group(1), []
                i += 1
                while i < n and not (lines[i].startswith(mark[0] * len(mark))
                                     and lines[i].strip(mark[0]) == ""):
                    body.append(lines[i])
                    i += 1
                i += 1
                short = ' class="short"' if len(body) <= 40 else ""
                out.append("<pre%s><code>%s</code></pre>"
                           % (short, html.escape("\n".join(body), quote=False)))
                continue
            h = re.match(r"^(#{1,6})\s+(.*)$", line)
            if h:
                level, title = len(h.group(1)), h.group(2).strip()
                out.append('<h%d id="%s">%s</h%d>'
                           % (level, slug(title), self.inline(title), level))
                i += 1
                continue
            if stripped.startswith("|") and i + 1 < n and re.match(
                    r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
                rows = []
                while i < n and lines[i].strip().startswith("|"):
                    rows.append(lines[i])
                    i += 1
                out.append(self.table(rows))
                continue
            if stripped.startswith(">"):
                quoted = []
                while i < n and lines[i].strip().startswith(">"):
                    quoted.append(re.sub(r"^\s*>\s?", "", lines[i]))
                    i += 1
                out.append(self.quote(quoted))
                continue
            if re.match(r"^\s*([-*+]|\d+[.)])\s+", line):
                items = []
                ordered = bool(re.match(r"^\s*\d+[.)]", line))
                while i < n and lines[i].strip():
                    item = re.match(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$", lines[i])
                    if item:
                        items.append(item.group(1))
                    elif items:
                        items[-1] += " " + lines[i].strip()
                    i += 1
                tag = "ol" if ordered else "ul"
                out.append("<%s>%s</%s>" % (tag, "".join(
                    "<li>%s</li>" % self.inline(t) for t in items), tag))
                continue
            if re.match(r"^(-{3,}|\*{3,})\s*$", stripped):
                out.append("<hr>")
                i += 1
                continue
            para = []
            while i < n and lines[i].strip() and not re.match(
                    r"^(#{1,6}\s|`{3,}|~{3,}|>|\s*([-*+]|\d+[.)])\s+|\|)", lines[i]):
                para.append(self.inline(lines[i].strip()))
                i += 1
            if not para:  # a line no rule above took: show it as text
                para.append(self.inline(lines[i].strip()))
                i += 1
            out.append("<p>%s</p>" % "<br>".join(para))
        return "\n".join(self.keep_figures(out))

    @staticmethod
    def keep_figures(parts):
        """Keep a lead-in line, its screenshot and caption on one page."""
        merged = []
        for part in parts:
            is_image = part.startswith("<p><img")
            prev = merged[-1] if merged else ""
            if is_image and prev.startswith("<p>") and "<img" not in prev:
                merged[-1] = '<div class="figure">%s%s</div>' % (prev, part)
            elif is_image:
                merged.append('<div class="figure">%s</div>' % part)
            else:
                merged.append(part)
        return merged

    def table(self, rows):
        def cells(row):
            row = row.strip()
            if row.startswith("|"):
                row = row[1:]
            if row.endswith("|"):
                row = row[:-1]
            return [c.strip() for c in re.split(r"(?<!\\)\|", row)]

        head = "".join("<th>%s</th>" % self.inline(c) for c in cells(rows[0]))
        body = "".join("<tr>%s</tr>" % "".join(
            "<td>%s</td>" % self.inline(c) for c in cells(r)) for r in rows[2:])
        return "<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (head, body)

    def quote(self, lines):
        call = re.match(r"^\[!(\w+)\][+-]?\s*(.*)$", lines[0]) if lines else None
        if not call:
            return "<blockquote>%s</blockquote>" % self.blocks(lines)
        kind, title = call.group(1).lower(), call.group(2).strip()
        title = self.inline(title) if title else kind.capitalize()
        body = self.blocks(lines[1:])
        content = '<div class="callout-content">%s</div>' % body if body else ""
        return ('<div class="callout callout-%s"><div class="callout-title">%s</div>%s</div>'
                % (kind, title, content))


def page_count(pdf):
    data = pdf.read_bytes()
    count = len(re.findall(rb"/Type\s*/Page(?![s\w])", data))
    return count or None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("note")
    ap.add_argument("--vault", help="vault folder (default: the folder with .obsidian)")
    ap.add_argument("--out", help="PDF path (default: next to the note)")
    ap.add_argument("--css", help="extra CSS (default: <vault>/.obsidian/snippets/report-pdf.css)")
    ap.add_argument("--keep-html", action="store_true", help="also save the HTML next to the PDF")
    args = ap.parse_args()

    note = Path(args.note).resolve()
    if not note.is_file():
        sys.exit("Note not found: %s" % note)
    vault = Path(args.vault).resolve() if args.vault else next(
        (p for p in [note.parent, *note.parents] if (p / ".obsidian").is_dir()), note.parent)
    out = Path(args.out).resolve() if args.out else note.with_suffix(".pdf")
    css_path = Path(args.css) if args.css else vault / ".obsidian" / "snippets" / "report-pdf.css"
    extra_css = css_path.read_text(encoding="utf-8") if css_path.is_file() else ""

    text = note.read_text(encoding="utf-8").replace("\r\n", "\n")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)  # drop frontmatter
    conv = Converter(index_images(vault))
    body = conv.blocks(text.split("\n"))
    page = ('<!DOCTYPE html><html><head><meta charset="utf-8"><title>%s</title>'
            "<style>%s\n%s</style></head><body>%s</body></html>"
            % (html.escape(note.stem), BASE_CSS, extra_css, body))

    work = Path(tempfile.mkdtemp(prefix="report-pdf-"))
    try:
        page_file = work / "report.html"
        page_file.write_text(page, encoding="utf-8")
        tmp_pdf = work / "report.pdf"
        cmd = [find_edge(), "--headless=new", "--disable-gpu", "--no-first-run",
               "--user-data-dir=%s" % (work / "profile"), "--no-pdf-header-footer",
               "--generate-pdf-document-outline", "--allow-file-access-from-files",
               "--print-to-pdf=%s" % tmp_pdf, page_file.as_uri()]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=180)
        if not tmp_pdf.is_file() or tmp_pdf.stat().st_size == 0:
            sys.exit("Edge did not write a PDF.")
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(tmp_pdf, out)
        if args.keep_html:
            shutil.copyfile(page_file, out.with_suffix(".html"))
    finally:
        shutil.rmtree(work, ignore_errors=True)

    pages = page_count(out)
    print("PDF: %s" % out)
    print("Pages: %s" % (pages if pages else "unknown"))
    if conv.missing:
        print("Missing images: %s" % ", ".join(sorted(set(conv.missing))))


if __name__ == "__main__":
    main()
