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
| Blank pages | 55 | 1 (PC2012-0037 p.21, genuinely almost empty) |
| Pages stuck repeating a phrase | 10 | 0 |
| Words recovered in the 45 affected PDFs | 617,906 | 623,646 |

Pages that changed carry a `"retry"` note in their JSON saying which reading was kept and why.
22 of them were kept as plain text (reading C), so those pages have no table layout.

## Still to know
- 10 born-digital forms and FAQ sheets (e.g. PC2021-0007 Annex D claim form, PC2024-0002 Annex A diagram)
  match less than 80% of their built-in text: form fields and diagram labels are read as pictures.
  Their built-in PDF text is clean, so use it alongside the OCR for these files
  (list: `reports/ocr_audit.csv`, column `recall` < 0.8).

## Text layer written into the PDFs (2026-12-21)
The OCR text was written into the PDFs as their invisible text layer, page by page, only where it is better
(`scripts/ocr/apply_text_layer.py`, every decision in `reports/text_layer_decisions.csv`):

| | Pages | Real-word share (median) | Words |
|---|---|---|---|
| Scans, old layer replaced | 5,070 | 82.7% → 87.2% | 1,048,825 → 1,146,287 |
| Pages with no text, OCR added | 2,075 (127 PDFs) | – → readable | 0 → 460,611 |
| Scans, old layer kept (it found as many real words) | 777 | 81.9% (OCR 83.5%) | unchanged |
| Digital pages, left alone | 3,156 | | unchanged |

761 PDFs changed. Each changed page was rendered before and after and looks the same, and its text was
read back from the saved file. 5 pages were left as they were because the text could not be written
cleanly (PC2015-0016 p.11, PC2015-0028 p.43, PC2016-0033 p.32, PC2020-0018 Annex G2 p.1, PC2020-0022 Annex G p.2).
On PC2015-0008 p.6 one PDF viewer used to draw a thin underline that came from the old hidden text, not
from the scan; it is gone now.

The numbers above compare against the text layers as downloaded. Re-running `audit_ocr.py` now compares
the OCR with itself on these pages.

## Update 2026-12-27: PC2026-0026 (3 PDFs, 42 pages)
Read with Azure Document Intelligence (`scripts/ocr/azure_ocr.py`); the figures above do not include it.

| Check | Result |
|---|---|
| Completeness | 42/42 pages, none empty, no repetition |
| English FAQ sheet vs its built-in text | 99.6% of words recovered |
| Circular (scan) vs its old text layer | real-word share 89.1% -> 89.6%; 22 pages replaced, 8 kept |
| Tables | 37 kept as HTML tables |

On several annex pages the "MASTER COPY" stamp covers the start of table rows. 24 readings, 16 of them ICD-10 or
procedure codes, were corrected against the scan (`reports/ocr_corrections.csv`).
