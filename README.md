# PDF to Markdown Converter

Batch converter for digital PDFs to clean Markdown, optimized for downstream LLM processing.  
Uses [pymupdf4llm](https://pypi.org/project/pymupdf4llm/) — no API calls, no OCR, runs entirely offline.

## Features

- **Batch processing** — converts all PDFs in a folder with a single command
- **Table extraction** — preserves table structure as Markdown tables
- **Scan detection** — automatically skips scanned/image-only PDFs with a warning
- **Progress tracking** — real-time progress bar with per-file status and timing
- **Smart skipping** — already-processed files are skipped unless `--overwrite` is set
- **Single-file mode** — process one specific file with `--file`

## Installation

```bash
pip install pymupdf4llm
```

Requires Python 3.10+.

## Usage

Interactive mode (prompts for input path):
```bash
python3 pdf2md.py
```

Process all PDFs in a folder:
```bash
python3 pdf2md.py --input /path/to/folder
```

Process a single file:
```bash
python3 pdf2md.py --input /path/to/document.pdf
```

Custom output directory:
```bash
python3 pdf2md.py --input /path/to/folder --output /path/to/output
```

Overwrite existing output:
```bash
python3 pdf2md.py --input /path/to/folder --overwrite
```

## Output

- **Folder mode** — creates an `outputs/` folder inside the input directory
- **Single file mode** — saves `filename_output.md` next to the original PDF

## Example output

```
═════════════════════════════════════════════════════════════════
  PDF → Markdown (pymupdf4llm, no API)
═════════════════════════════════════════════════════════════════
  Input:          /documents/legal
  Output:         /documents/legal/outputs
  Total PDFs:     12
  Already done:   0
  To process:     12
═════════════════════════════════════════════════════════════════

  ✅ [1/12] contract_2024.pdf
       3 pages → 4821 chars in 0.2s
  ✅ [2/12] invoice_march.pdf
       1 pages → 1205 chars in 0.1s
  ⚠️  [3/12] signed_scan.pdf
       Skipped — looks like a scanned image, no extractable text found

═════════════════════════════════════════════════════════════════
  TOTAL: ✅ 10  ⏭  1  ❌ 1  |  Time: 0m 3s
═════════════════════════════════════════════════════════════════
```

## Tech stack

- Python 3.10+
- [pymupdf4llm](https://pypi.org/project/pymupdf4llm/) — LLM-optimized text extraction from PDF
- [PyMuPDF](https://pymupdf.readthedocs.io/) — underlying PDF engine