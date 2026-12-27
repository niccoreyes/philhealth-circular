"""Shared by the OCR scripts: where a PDF's OCR files are, and updating a report for some PDFs only."""
import csv, sys
from pathlib import Path

ENGINES = (".paddleocr", ".azureocr")  # suffixes of the OCR files, in order of preference


def ocr_file(pdf: Path, ext: str):
    """<name>.pdf -> its OCR file with this ending (".md" or ".json"), or None if it has none."""
    for engine in ENGINES:
        f = pdf.with_name(pdf.stem + engine + ext)
        if f.exists():
            return f
    return None


def merge_rows(report: Path, new: list, only: str, dicts=True):
    """With --only: the existing report with just the matching PDFs' rows replaced (or added at the end),
    all other rows untouched and in place. Without it: the new rows. Rows are dicts, or lists with the path first."""
    if not only or not report.exists():
        return new
    with open(report, newline="") as f:
        old = list(csv.DictReader(f)) if dicts else list(csv.reader(f))[1:]
    key = "path" if dicts else 0
    at = next((i for i, r in enumerate(old) if r[key].startswith(only)), len(old))
    other = [r for r in old if not r[key].startswith(only)]
    return other[:at] + new + other[at:]


def only_arg():
    """The --only <path-prefix> option ("" = all PDFs). A malformed one stops the script rather than meaning "all"."""
    if any(a.startswith("--only") and a != "--only" for a in sys.argv):
        sys.exit("write it as two arguments: --only <path-prefix>")
    return sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else ""
