#!/usr/bin/env python3
"""Decide which PDFs need OCR. Read-only on the PDFs; writes reports/ocr_list.csv.

A PDF needs OCR when any of these hold:
  - some pages have no text layer           (reason: no_text)
  - it is a scan (big page images on >=80% of pages), whose text layer, if any,
    is an old low-quality OCR               (reason: scan)
  - its text is garbled (broken font encoding / mostly non-words)  (reason: garbled)
Clean born-digital PDFs keep their existing text (extract with pdftotext later).
--only <path-prefix> checks just those PDFs and keeps the other rows.
"""
import csv, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import merge_rows, only_arg

ROOT = Path(__file__).resolve().parents[2]
ONLY = only_arg()
WORDS = set(w.strip().lower() for w in open("/usr/share/dict/words"))
WORDS |= set("""philhealth circular shall hci hcis pcb konsulta nhip annex yakap covid dengue
ang mga ng sa ay na at ito para kung ano hindi mula kanilang paano tanong sagot miyembro maaari
dapat kaukulang lamang bilang nito ba o din rin pa po kanyang ating iyong namin tungkol layunin
pagbibigay ni si nang may mayroon kanila siya sila kami tayo ko mo niya natin ninyo""".split())


def info(pdf: Path):
    rel = str(pdf.relative_to(ROOT))
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    m = re.search(r"Pages:\s+(\d+)", out)
    pages = int(m.group(1)) if m else 0
    text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True,
                          text=True, errors="ignore").stdout
    per_page = text.split("\f")[:pages]
    empty = sum(len(p.split()) < 20 for p in per_page) + max(0, pages - len(per_page))
    toks = re.findall(r"[A-Za-z]{3,}", text)
    quality = (sum(t.lower() in WORDS or t.lower().rstrip("s") in WORDS for t in toks) / len(toks)) if toks else 0
    junk = len(re.findall(r"[\x00-\x08\x0b\x0e-\x1f]", text)) / max(len(text), 1)
    imgs = subprocess.run(["pdfimages", "-list", str(pdf)], capture_output=True, text=True).stdout.splitlines()[2:]
    scan_pages = set()
    for l in imgs:
        c = l.split()
        try:
            if int(c[3]) >= 1200 and int(c[4]) >= 1500:
                scan_pages.add(int(c[0]))
        except (ValueError, IndexError):
            pass
    is_scan = pages and len(scan_pages) >= 0.8 * pages
    reasons = []
    if empty:
        reasons.append("no_text")
    if is_scan:
        reasons.append("scan")
    if not is_scan and (junk > 0.01 or (len(toks) >= 50 and quality < 0.5)):
        reasons.append("garbled")
    return dict(path=rel, pages=pages, empty_pages=empty, quality=round(quality, 2),
                junk=round(junk, 3), scan=bool(is_scan), needs_ocr=bool(reasons), reason="+".join(reasons))


def main():
    pdfs = sorted(p for p in ROOT.glob("[12][0-9][0-9][0-9]/**/*.pdf")
                  if str(p.relative_to(ROOT)).startswith(ONLY))
    with ThreadPoolExecutor(8) as ex:
        rows = list(ex.map(info, pdfs))
    report = ROOT / "reports" / "ocr_list.csv"
    merged = merge_rows(report, rows, ONLY)
    with open(report, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader(); w.writerows(merged)
    need = [r for r in rows if r["needs_ocr"]]
    print(f"PDFs needing OCR: {len(need)}/{len(rows)}  pages: {sum(r['pages'] for r in need)}"
          f"/{sum(r['pages'] for r in rows)}")
    from collections import Counter
    c = Counter()
    for r in need:
        c[r["reason"]] += r["pages"]
    print(dict(c))


if __name__ == "__main__":
    main()
