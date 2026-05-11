# miscellaneous

## NUS Korean Tour Guide

Bilingual (English / Korean) walking-tour script for a ~2 hour Kent Ridge
campus tour, written for guides hosting Korean visitors.

- Source: [`nus-korean-tour-guide.md`](nus-korean-tour-guide.md)
- Printable PDF: [`nus-korean-tour-guide.pdf`](nus-korean-tour-guide.pdf)

### Rebuilding the PDF

The PDF is produced from the Markdown source with a small helper script that
renders Markdown → HTML and then uses headless Chrome to print to PDF. Korean
characters require the *Noto Sans CJK KR* font (or any other font that covers
Hangul) to be installed on the system.

```bash
pip install markdown
python3 build_pdf.py
```

The script writes `nus-korean-tour-guide.html` (intermediate) and
`nus-korean-tour-guide.pdf` next to the Markdown source.
