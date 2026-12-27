#!/usr/bin/env python3
"""Data-quality check of the OCR files (<name>.paddleocr.md/.json or .azureocr.*) against their PDFs. Read-only.

Per PDF it checks:
  complete      .md and .json exist, page count matches the PDF, pages numbered 1..N
  empty_pages   OCR pages with < 5 words although the PDF page shows content
  loops         runaway repetition (same line/phrase repeated many times on a page)
  junk          share of characters that are control/replacement/odd symbols
  wordq         share of OCR word tokens that are dictionary words (English + common Filipino)
  old_wordq     same score for the PDF's original text layer (if any), for comparison
  recall        for clean born-digital PDFs only: share of the original text's words
                (multiset) that the OCR also produced -> accuracy proxy
  tables        number of table blocks found
Writes reports/ocr_audit.csv. --only <path-prefix> checks just those PDFs and keeps the other rows.
Note: scanned PDFs now carry the OCR text as their text layer (apply_text_layer.py), so old_wordq
compares against that unless the PDFs are checked out from the first commit. reports/ocr_audit.csv
holds the comparison against the text layers as downloaded.
"""
import csv, json, re, subprocess, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from common import merge_rows, ocr_file, only_arg

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "reports"
ONLY = only_arg()
WORDS = set(w.strip().lower() for w in open("/usr/share/dict/words"))
WORDS |= set("""philhealth circular shall hci hcis pcb konsulta nhip annex yakap covid dengue
ang mga ng sa ay na at ito para kung ano hindi mula kanilang paano tanong sagot miyembro maaari
dapat kaukulang lamang bilang nito ba o din rin pa po kanyang ating iyong namin tungkol layunin
pagbibigay ni si nang may mayroon kanila siya sila kami tayo ko mo niya natin ninyo""".split())
TAG = re.compile(r"<[^>]+>")


def toks(t):
    return re.findall(r"[A-Za-z]{3,}", t)


def wordq(t):
    w = toks(t)
    return (sum(x.lower() in WORDS or x.lower().rstrip("s") in WORDS for x in w) / len(w)) if len(w) >= 30 else None


def loop_score(page):
    lines = [l.strip() for l in page.splitlines() if len(l.strip()) > 15]
    c = Counter(lines)
    top_line = max(c.values()) if c else 0
    w = page.split()
    grams = Counter(" ".join(w[i:i + 6]) for i in range(0, max(len(w) - 5, 0)))
    top_gram = max(grams.values()) if grams else 0
    return max(top_line, top_gram)


def audit(row):
    rel = row["path"]
    md, js = ocr_file(ROOT / rel, ".md"), ocr_file(ROOT / rel, ".json")
    r = dict(path=rel, pdf_pages=int(row["pages"]), scan=row["scan"] == "True", orig_reason=row["reason"])
    if not md or not js:
        r.update(complete=False, problem="missing output")
        return r
    text = md.read_text(errors="ignore")
    d = json.loads(js.read_text())
    pages = re.split(r"<!-- page \d+ -->", text)[1:]
    nums = [p["page"] for p in d["pages"]]
    r["ocr_pages"] = len(nums)
    r["complete"] = len(nums) == r["pdf_pages"] and nums == list(range(1, len(nums) + 1)) and len(pages) == len(nums)
    plain = [TAG.sub(" ", p) for p in pages]
    # empty pages: OCR found < 5 words; flag only if layout saw text blocks or original layer had text
    orig = subprocess.run(["pdftotext", "-layout", str(ROOT / rel), "-"], capture_output=True,
                          text=True, errors="ignore").stdout
    orig_pages = orig.split("\f")
    empty = []
    for i, p in enumerate(plain):
        if len(p.split()) < 5:
            blocks = [b for b in d["pages"][i]["result"].get("parsing_res_list", [])
                      if b.get("block_label") in ("text", "paragraph_title", "table", "doc_title")]
            o = len(orig_pages[i].split()) if i < len(orig_pages) else 0
            if blocks or o >= 20:
                empty.append(i + 1)
    r["empty_pages"] = len(empty)
    r["empty_list"] = " ".join(map(str, empty[:20]))
    loops = [loop_score(p) for p in plain]
    r["max_repeat"] = max(loops) if loops else 0
    r["loop_pages"] = sum(1 for x in loops if x >= 15)
    allp = "\n".join(plain)
    r["junk"] = round(len(re.findall(r"[\x00-\x08\x0b\x0e-\x1f\ufffd]", allp)) / max(len(allp), 1), 4)
    r["words"] = len(allp.split())
    q = wordq(allp); r["wordq"] = round(q, 3) if q is not None else ""
    oq = wordq(orig); r["old_wordq"] = round(oq, 3) if oq is not None else ""
    r["tables"] = sum(1 for p in d["pages"] for b in p["result"].get("parsing_res_list", [])
                      if b.get("block_label") == "table")
    # recall vs clean digital text
    if not r["scan"] and not row["reason"] and oq is not None and oq >= 0.85:
        a = Counter(x.lower() for x in toks(orig))
        b = Counter(x.lower() for x in toks(allp))
        common = sum((a & b).values())
        r["recall"] = round(common / max(sum(a.values()), 1), 3)
        r["precision"] = round(common / max(sum(b.values()), 1), 3)
    return r


def main():
    rows = [r for r in csv.DictReader(open(REPORTS / "ocr_list.csv")) if r["path"].startswith(ONLY)]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(audit, rows))
    res = merge_rows(REPORTS / "ocr_audit.csv", res, ONLY)
    keys = ["path", "pdf_pages", "ocr_pages", "complete", "empty_pages", "empty_list", "max_repeat",
            "loop_pages", "junk", "words", "wordq", "old_wordq", "recall", "precision", "tables",
            "scan", "orig_reason", "problem"]
    with open(REPORTS / "ocr_audit.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore", lineterminator="\n")
        w.writeheader(); w.writerows(res)
    print("written", REPORTS / "ocr_audit.csv")


if __name__ == "__main__":
    main()
