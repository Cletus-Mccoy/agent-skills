#!/usr/bin/env python3
"""Extract Markdown from a PDF with marker-pdf.

Requires: pip install marker-pdf (~5GB with PyTorch and models).
marker-pdf is Apache-2.0; see the repo NOTICE. This script calls the installed
package and does not embed any of its source.

--check works without marker installed: it reports what is missing so the caller
can decide before committing ~5GB of disk.
"""
import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path

MIN_FREE_GB = 6


def marker_installed():
    return importlib.util.find_spec("marker") is not None or importlib.util.find_spec("marker_extractors") is not None


def check():
    installed = marker_installed()
    free = shutil.disk_usage(".").free
    free_gb = free / (1024 ** 3)
    report = {
        "marker_installed": installed,
        "free_gb": round(free_gb, 1),
        "min_free_gb": MIN_FREE_GB,
        "enough_space": free_gb >= MIN_FREE_GB,
    }
    print(json.dumps(report, indent=2))
    if not installed:
        print("marker-pdf is not installed: pip install marker-pdf", file=sys.stderr)
    elif free_gb < MIN_FREE_GB:
        print(f"only {free_gb:.1f}GB free; marker-pdf needs ~{MIN_FREE_GB}GB", file=sys.stderr)
    return 0 if installed and free_gb >= MIN_FREE_GB else 1


def convert(src, output_dir, json_out, use_llm):
    try:
        from marker.converters.pdf import PdfConverter
        from marker.models import create_model_dict
        from marker.output import text_from_rendered
    except ImportError:
        sys.stderr.write("marker-pdf is required: pip install marker-pdf\n")
        raise SystemExit(2)

    models = create_model_dict()
    converter = PdfConverter(
        artifact_dict=models,
        config={"use_llm": bool(use_llm)},
    )
    rendered = converter(str(src))
    text, _, images = text_from_rendered(rendered)

    if output_dir:
        out = Path(output_dir)
        out.mkdir(parents=True, exist_ok=True)
        for name, blob in (images or {}).items():
            (out / name).write_bytes(blob)

    if json_out:
        meta = rendered.metadata if hasattr(rendered, "metadata") else {}
        print(json.dumps({"markdown": text, "metadata": meta}, indent=2))
    else:
        sys.stdout.write(text)
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", nargs="?", help="input PDF")
    ap.add_argument("--check", action="store_true", help="report install and disk space, then exit")
    ap.add_argument("--json", action="store_true", help="JSON output with metadata")
    ap.add_argument("--output_dir", metavar="DIR", help="write extracted images here")
    ap.add_argument("--use_llm", action="store_true", help="LLM-boosted accuracy")
    args = ap.parse_args()

    if args.check:
        return check()

    if not args.pdf:
        ap.error("a PDF is required unless --check is given")

    src = Path(args.pdf)
    if not src.is_file():
        sys.stderr.write(f"no such file: {src}\n")
        return 1

    return convert(src, args.output_dir, args.json, args.use_llm)


if __name__ == "__main__":
    raise SystemExit(main())
