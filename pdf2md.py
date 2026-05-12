#!/usr/bin/env python3
"""
batch_pdf_to_md_pymupdf.py — batch PDF → Markdown conversion via pymupdf4llm

No API, no OCR, no tokens. Extracts native text from digital PDFs.
Tables, structure, formatting — all via pymupdf4llm.

DEPENDENCIES:
    pip install pymupdf4llm

USAGE:
    python3 batch_pdf_to_md_pymupdf.py
    python3 batch_pdf_to_md_pymupdf.py --file "document.pdf"
    python3 batch_pdf_to_md_pymupdf.py --input /path/to/pdfs --output /path/to/output
"""

import sys
import time
import argparse
import traceback
from pathlib import Path

# --- PATHS ---

DEFAULT_INPUT  = Path(input("Enter directory with files to process: "))
DEFAULT_OUTPUT = None

# --- PYMUPDF4LLM SETTINGS ---
PYMUPDF_CONFIG = {
    "use_ocr":  False,   # no OCR — extract native text only
    "header":   False,   # strip headers
    "footer":   False,   # strip footers
}

# --- HELPER FUNCTIONS ---

def print_progress(current: int, total: int, filename: str, status: str):
    """Print a progress bar line."""
    bar_width = 30
    filled = int(bar_width * current / total) if total > 0 else 0
    bar = "█" * filled + "░" * (bar_width - filled)
    pct = int(100 * current / total) if total > 0 else 0
    print(f"\r[{bar}] {pct:3d}% [{current}/{total}] {status}: "
          f"{filename[:45]:<45}", end="", flush=True)


def convert_pdf(pdf_path: Path, out_path: Path) -> dict:
    """
    Convert a single PDF to MD via pymupdf4llm.
    Returns a dict: status, chars, pages, elapsed, error
    """
    import pymupdf4llm
    import pymupdf

    result = {
        "status":  "ok",
        "chars":   0,
        "pages":   0,
        "elapsed": 0.0,
        "error":   None,
    }

    t0 = time.time()

    try:
        doc = pymupdf.open(str(pdf_path))
        result["pages"] = len(doc)
        doc.close()

        md = pymupdf4llm.to_markdown(
            str(pdf_path),
            **PYMUPDF_CONFIG,
        )

        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")

        result["chars"]   = len(md)
        result["elapsed"] = time.time() - t0

    except Exception as e:
        result["status"]  = "error"
        result["error"]   = str(e)
        result["elapsed"] = time.time() - t0

    return result


def format_size(chars: int) -> str:
    if chars >= 100_000:
        return f"{chars/1000:.0f}k chars"
    return f"{chars} chars"


# --- MAIN ---

def main():
    parser = argparse.ArgumentParser(
        description="Batch PDF → MD via pymupdf4llm (no API)"
    )
    parser.add_argument(
        "--input", "-i", type=Path, default=DEFAULT_INPUT,
        help=f"Input folder with PDFs (default: {DEFAULT_INPUT})"
    )
    parser.add_argument(
        "--output", "-o", type=Path, default=DEFAULT_OUTPUT,
        help=f"Output folder for MD files (default: {DEFAULT_OUTPUT})"
    )
    parser.add_argument(
        "--file", "-f", type=str, default=None,
        help="Process a single file (filename without path)"
    )
    parser.add_argument(
        "--overwrite", action="store_true",
        help="Overwrite already processed files (default: skip)"
    )
    args = parser.parse_args()

    try:
        import pymupdf4llm
    except ImportError:
        print("ERROR: pymupdf4llm not installed. Run: pip install pymupdf4llm")
        sys.exit(1)

    input_dir  = args.input
    output_dir = args.output if args.output else input_dir / "outputs"

    if not input_dir.exists():
        print(f"ERROR: Input folder not found: {input_dir}")
        sys.exit(1)

    if args.file:
        single = input_dir / args.file
        if not single.exists():
            print(f"ERROR: File not found: {single}")
            sys.exit(1)
        pdfs = [single]
    else:
        pdfs = sorted(f for f in input_dir.iterdir()
                       if f.suffix.lower() == ".pdf")

    if not pdfs:
        print(f"No PDF files found in: {input_dir}")
        sys.exit(0)

    output_dir.mkdir(parents=True, exist_ok=True)

    already_done = sum(1 for p in pdfs
                       if (output_dir / f"{p.stem}.md").exists())
    to_process = len(pdfs) - already_done if not args.overwrite \
                 else len(pdfs)

    print("═" * 65)
    print("  PDF → Markdown (pymupdf4llm, no API)")
    print("═" * 65)
    print(f"  Input folder:   {input_dir}")
    print(f"  Output folder:  {output_dir}")
    print(f"  Total PDFs:     {len(pdfs)}")
    print(f"  Already done:   {already_done}")
    print(f"  To process:     {to_process}")
    print(f"  Overwrite:      {'yes' if args.overwrite else 'no'}")
    print("═" * 65)
    print()

    ok = fail = skip = 0
    start_total = time.time()
    errors = []

    for i, pdf_path in enumerate(pdfs, 1):
        out_path = output_dir / f"{pdf_path.stem}.md"

        if out_path.exists() and not args.overwrite:
            print_progress(i, len(pdfs), pdf_path.name, "⏭  Skip")
            skip += 1
            continue

        print_progress(i, len(pdfs), pdf_path.name, "▶  Processing")
        result = convert_pdf(pdf_path, out_path)

        if result["status"] == "ok":
            ok += 1
            elapsed = result["elapsed"]
            info = (f"{result['pages']} pages → "
                    f"{format_size(result['chars'])} in {elapsed:.1f}s")
            print(f"\r  ✅ [{i}/{len(pdfs)}] {pdf_path.name}")
            print(f"       {info}")
        else:
            fail += 1
            errors.append((pdf_path.name, result["error"]))
            print(f"\r  ❌ [{i}/{len(pdfs)}] {pdf_path.name}")
            print(f"       Error: {result['error']}")
            err_path = output_dir / f"{pdf_path.stem}.ERROR.txt"
            err_path.write_text(
                f"File: {pdf_path}\nError: {result['error']}\n",
                encoding="utf-8"
            )

    elapsed_total = time.time() - start_total
    m = int(elapsed_total // 60)
    s = int(elapsed_total % 60)

    print()
    print("═" * 65)
    print(f"  TOTAL: ✅ {ok}  ⏭  {skip}  ❌ {fail}  |  Time: {m}m {s}s")

    md_files = list(output_dir.glob("*.md"))
    if md_files:
        total_bytes = sum(f.stat().st_size for f in md_files)
        print(f"  Files in output: {len(md_files)}  "
              f"({total_bytes/1024:.0f} KB)")

    if errors:
        print()
        print("  Errors:")
        for fname, err in errors:
            print(f"    ✗ {fname}: {err}")

    print(f"  Results: {output_dir}")
    print("═" * 65)


if __name__ == "__main__":
    main()