# OCR data-quality audit (2026-12-21)

Scope: all 1,347 PDFs / 11,091 pages in this archive, OCR'd with PaddleOCR-VL 1.8.
Re-run the checks with `python3 scripts/ocr/audit_ocr.py` (per-file results: `reports/ocr_audit.csv`).

| Check | Result |
|---|---|
| Completeness | 1,347/1,347 PDFs have Markdown + JSON; 11,091/11,091 pages, numbered in order |
| Accuracy vs clean digital text (286 PDFs) | median 98.6% of original words recovered, mean 95.5%; precision ~100% |
| Scans vs their old text layer (650 PDFs) | real-word share up from 81.5% to 88.8% (median); better in 579, same in 63, lower in 2 (name lists, OCR still reads better) |
| Pages that had no text at all | 141/142 such PDFs now have text |
| Tables | 9,428 tables kept as HTML tables in 833 PDFs |
| Junk characters | none of note (max 0.08%) |
| Page positions | every page has block boxes, labels, reading order and page size in the JSON |

## Second pass (2026-12-21) on the 65 flagged pages
Each page was re-read three ways (A: text inside pictures read; B: same with a stronger
repetition limit; C: whole page read as plain text) and the best version kept per page
(`scripts/ocr/merge_retry.py`; every decision in `reports/ocr_retry_log.json`; pre-merge copies are in the first git commit).

| | Before | After |
|---|---|---|
| Blank pages | 55 | 1 (2012-037 p.21, genuinely almost empty) |
| Pages stuck repeating a phrase | 10 | 0 |
| Words recovered in the 45 affected PDFs | 617,906 | 623,646 |

Pages that changed carry a `"retry"` note in their JSON saying which reading was kept and why.
22 of them were kept as plain text (reading C), so those pages have no table layout.

## Still to know
- 10 born-digital forms and FAQ sheets (e.g. 2021-0007 Annex D claim form, 2024-0002 Annex A diagram)
  match less than 80% of their built-in text: form fields and diagram labels are read as pictures.
  Their built-in PDF text is clean, so use it alongside the OCR for these files
  (list: `reports/ocr_audit.csv`, column `recall` < 0.8).
