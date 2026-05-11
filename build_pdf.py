#!/usr/bin/env python3
"""Build a PDF version of the NUS Korean tour guide from the markdown source.

Uses the Python `markdown` library to render the source to HTML, wraps it in a
print-friendly stylesheet (with proper CJK / Korean font support), and finally
asks headless Chrome to print the page to PDF.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import markdown


ROOT = Path(__file__).resolve().parent
SRC_MD = ROOT / "nus-korean-tour-guide.md"
OUT_HTML = ROOT / "nus-korean-tour-guide.html"
OUT_PDF = ROOT / "nus-korean-tour-guide.pdf"


CSS = """
@page {
    size: A4;
    margin: 18mm 16mm 20mm 16mm;
}

html, body {
    font-family: "Noto Sans CJK KR", "Noto Sans KR", "Noto Sans",
                 "Helvetica Neue", Arial, sans-serif;
    font-size: 10.5pt;
    line-height: 1.55;
    color: #1a1a1a;
    background: #ffffff;
}

body {
    max-width: 100%;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
}

h1, h2, h3, h4 {
    color: #002664;
    font-weight: 700;
    line-height: 1.25;
    page-break-after: avoid;
    break-after: avoid-page;
}

h1 {
    font-size: 22pt;
    border-bottom: 3px solid #ef7c00;
    padding-bottom: 4pt;
    margin-top: 0;
}

h1 + h1 {
    border-bottom: none;
    margin-top: -4pt;
    color: #ef7c00;
    font-size: 18pt;
}

h2 {
    font-size: 15pt;
    margin-top: 18pt;
    border-bottom: 1px solid #d0d7e2;
    padding-bottom: 3pt;
}

h3 { font-size: 12.5pt; margin-top: 12pt; }
h4 { font-size: 11pt; margin-top: 10pt; }

p { margin: 0 0 8pt 0; }

strong { color: #002664; }

hr {
    border: none;
    border-top: 1px dashed #b6bfcc;
    margin: 16pt 0;
}

blockquote {
    margin: 6pt 0 10pt 0;
    padding: 6pt 12pt;
    border-left: 4px solid #ef7c00;
    background: #fff6ec;
    color: #2b2b2b;
    page-break-inside: avoid;
    break-inside: avoid;
}

blockquote p { margin: 0 0 4pt 0; }
blockquote p:last-child { margin-bottom: 0; }

ul, ol { margin: 4pt 0 8pt 18pt; padding: 0; }
li { margin: 0 0 3pt 0; }

table {
    width: 100%;
    border-collapse: collapse;
    margin: 6pt 0 12pt 0;
    font-size: 9.5pt;
    page-break-inside: avoid;
    break-inside: avoid;
}

th, td {
    border: 1px solid #cdd4df;
    padding: 4pt 6pt;
    vertical-align: top;
    text-align: left;
}

th {
    background: #eef2f8;
    color: #002664;
    font-weight: 700;
}

tr:nth-child(even) td { background: #fafbfd; }

code {
    font-family: "DejaVu Sans Mono", Menlo, Consolas, monospace;
    background: #f1f3f7;
    padding: 1pt 3pt;
    border-radius: 3px;
    font-size: 0.92em;
}

a { color: #1c5fb0; text-decoration: none; }

.cover {
    text-align: center;
    padding: 40pt 0 18pt 0;
    border-bottom: 2px solid #002664;
    margin-bottom: 18pt;
}
.cover .subtitle {
    color: #555;
    font-size: 11pt;
    margin-top: 4pt;
}

/* Avoid orphaned headings */
h2, h3 { page-break-inside: avoid; break-inside: avoid; }
"""


def md_to_html(md_text: str) -> str:
    return markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists", "toc"],
        output_format="html5",
    )


def wrap_html(body_html: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>NUS Campus Tour Guide for Korean Tourists / NUS 캠퍼스 투어 가이드</title>
<style>{CSS}</style>
</head>
<body>
{body_html}
</body>
</html>
"""


def find_chrome() -> str:
    for name in ("google-chrome", "chrome", "chromium", "chromium-browser"):
        path = shutil.which(name)
        if path:
            return path
    raise RuntimeError("No Chrome/Chromium binary found on PATH.")


def html_to_pdf(html_path: Path, pdf_path: Path) -> None:
    """Print the given HTML page to PDF via headless Chrome.

    Some environments wrap the Chrome launcher with flags such as
    ``--remote-debugging-port=...`` that keep the browser alive after the
    print job completes. To stay robust we wait for the PDF file to appear,
    then terminate the Chrome process if it is still running.
    """
    import os
    import signal
    import time

    chrome = find_chrome()
    if pdf_path.exists():
        pdf_path.unlink()

    cmd = [
        chrome,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--hide-scrollbars",
        "--no-pdf-header-footer",
        "--virtual-time-budget=10000",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )

    deadline = time.time() + 60
    last_size = -1
    stable_since: float | None = None
    while time.time() < deadline:
        if proc.poll() is not None:
            break
        if pdf_path.exists():
            size = pdf_path.stat().st_size
            if size > 0 and size == last_size:
                if stable_since is None:
                    stable_since = time.time()
                elif time.time() - stable_since >= 2:
                    break
            else:
                stable_since = None
                last_size = size
        time.sleep(0.5)

    if proc.poll() is None:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        raise RuntimeError("Chrome failed to produce a non-empty PDF.")


def main() -> int:
    if not SRC_MD.exists():
        raise SystemExit(f"Source markdown not found: {SRC_MD}")

    md_text = SRC_MD.read_text(encoding="utf-8")
    body_html = md_to_html(md_text)
    OUT_HTML.write_text(wrap_html(body_html), encoding="utf-8")
    html_to_pdf(OUT_HTML, OUT_PDF)

    size_kb = OUT_PDF.stat().st_size / 1024
    print(f"Wrote {OUT_PDF} ({size_kb:.1f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
