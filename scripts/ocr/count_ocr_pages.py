#!/usr/bin/env python3
"""Count pages that have no usable text layer (i.e. need OCR). Read-only.

For every PDF under the year folders, uses poppler's pdftotext per page.
A page with fewer than MIN_WORDS words is counted as needing OCR.
Writes reports/ocr_report.csv (one row per PDF) and prints totals.
--only <path-prefix> checks just those PDFs and keeps the other rows.
"""
import csv, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import merge_rows, only_arg

ROOT = Path(__file__).resolve().parents[2]
MIN_WORDS = 20
ONLY = only_arg()


def check(pdf: Path):
    try:
        info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, timeout=60).stdout
        pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
        text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True,
                              text=True, errors="ignore", timeout=300).stdout
        per_page = text.split("\f")[:pages]
        empty = sum(len(p.split()) < MIN_WORDS for p in per_page) + max(0, pages - len(per_page))
        return str(pdf.relative_to(ROOT)), pages, empty, ""
    except Exception as e:
        return str(pdf.relative_to(ROOT)), 0, 0, f"error: {e}"


def main():
    pdfs = sorted(p for p in ROOT.glob("[12][0-9][0-9][0-9]/**/*.pdf")
                  if str(p.relative_to(ROOT)).startswith(ONLY))
    with ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(check, pdfs))
    report = ROOT / "reports" / "ocr_report.csv"
    merged = merge_rows(report, rows, ONLY, dicts=False)
    with open(report, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["path", "pages", "pages_needing_ocr", "note"])
        w.writerows(merged)
    total = sum(r[1] for r in rows)
    need = sum(r[2] for r in rows)
    full = sum(1 for r in rows if r[1] and r[2] == r[1])
    print(f"PDFs: {len(rows)}  pages: {total}  pages needing OCR: {need} "
          f"({need / max(total, 1):.0%})  fully scanned PDFs: {full}  errors: "
          f"{sum(1 for r in rows if r[3])}")
    by_year = {}
    for p, pg, e, _ in rows:
        y = p.split("/")[0]
        a = by_year.setdefault(y, [0, 0])
        a[0] += pg; a[1] += e
    for y in sorted(by_year):
        print(f"  {y}: {by_year[y][1]}/{by_year[y][0]} pages need OCR")


if __name__ == "__main__":
    sys.exit(main())
