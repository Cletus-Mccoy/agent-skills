#!/usr/bin/env python3
"""Extract text from a PDF with PyMuPDF.

Requires: pip install pymupdf pymupdf4llm
PyMuPDF is AGPL-3.0; see the repo NOTICE. This script calls the installed
package and does not embed any of its source.
"""
import argparse
import json
import sys
from pathlib import Path

try:
    import pymupdf
except ImportError:
    sys.stderr.write("pymupdf is required: pip install pymupdf pymupdf4llm\n")
    raise SystemExit(2)


def parse_pages(spec):
    """'0-4' -> range(0, 5); '0,2,7' -> [0, 2, 7]. Zero-based, as pymupdf indexes."""
    if not spec:
        return None
    pages = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, _, end = part.partition("-")
            pages.extend(range(int(start), int(end) + 1))
        else:
            pages.append(int(part))
    return pages


def select(doc, pages):
    if pages is None:
        return list(doc)
    return [doc[i] for i in pages if 0 <= i < len(doc)]


def to_markdown(doc, pages):
    try:
        import pymupdf4llm
    except ImportError:
        sys.stderr.write("pymupdf4llm is required for --markdown: pip install pymupdf4llm\n")
        raise SystemExit(2)
    idx = None if pages is None else pages
    return pymupdf4llm.to_markdown(doc, pages=idx)


def find_tables(doc, pages):
    """PyMuPDF has no table model; detect ruled-cell structures per page."""
    found = []
    for pno, page in enumerate(select(doc, pages), start=0 if pages is None else 0):
        try:
            tabs = page.find_tables()
        except Exception:
            continue
        for tno, table in enumerate(tabs.tables):
            found.append({"page": pno, "index": tno, "rows": table.extract()})
    return found


def extract_images(doc, pages, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for pno, page in enumerate(select(doc, pages)):
        for xref in page.get_images(full=True):
            try:
                pix = pymupdf.Pixmap(doc, xref[0])
            except Exception:
                continue
            if pix.n - pix.alpha > 3:
                pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
            name = out / f"p{pno}_img{xref[0]}.png"
            pix.save(name)
            written.append(str(name))
    return written


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", help="input PDF")
    ap.add_argument("--markdown", action="store_true", help="Markdown output")
    ap.add_argument("--tables", action="store_true", help="dump detected tables as JSON")
    ap.add_argument("--images", metavar="OUT_DIR", help="write embedded images here")
    ap.add_argument("--metadata", action="store_true", help="print document metadata as JSON")
    ap.add_argument("--pages", help="zero-based pages, e.g. 0-4 or 0,2,7")
    args = ap.parse_args()

    src = Path(args.pdf)
    if not src.is_file():
        sys.stderr.write(f"no such file: {src}\n")
        return 1

    pages = parse_pages(args.pages)
    with pymupdf.open(src) as doc:
        if args.metadata:
            meta = doc.metadata or {}
            meta["pages"] = doc.page_count
            meta["source"] = str(src)
            print(json.dumps(meta, indent=2))
            return 0

        if args.tables:
            print(json.dumps(find_tables(doc, pages), indent=2))
            return 0

        if args.images:
            written = extract_images(doc, pages, args.images)
            print(f"{len(written)} image(s) written to {args.images}")
            return 0

        if args.markdown:
            sys.stdout.write(to_markdown(doc, pages))
            return 0

        for page in select(doc, pages):
            sys.stdout.write(page.get_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
