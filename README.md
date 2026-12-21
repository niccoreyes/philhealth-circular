# PhilHealth circulars archive

Every circular published at <https://www.philhealth.gov.ph/circulars/> (2000–2026), with its
annexes and "Tamang Sagot" FAQ sheets, saved as PDF together with good-quality machine-readable text.

- 831 circulars, 1,347 PDFs, 11,091 pages
- Every PDF has a Markdown text version and a JSON file with the position of each text block
- 6 links on PhilHealth's site were broken (HTTP 404) at download time; they are listed with `"status": "missing (404)"`

The PDFs are public documents from PhilHealth. This repository only organises them and adds text.

## Layout

```
<year>/<circular-id>/
  metadata.json                     title, date, publisher, source URLs, file paths
  main.pdf                          the circular itself
  main.paddleocr.md                 its text, one section per page (<!-- page N -->)
  main.paddleocr.json               text blocks with positions, labels and reading order
  main.paddleocr-img/               crops of pictures, signatures and charts found on the pages
  annex/<name>.pdf  (+ the same .paddleocr.* files)
  tamang_sagot/<name>.pdf  (+ the same .paddleocr.* files)
index.json, index.csv               catalogue of all circulars (one entry per circular)
reports/                            data-quality reports and page lists
scripts/                            the tools that built this archive
```

Every file produced by OCR carries `.paddleocr` in its name, so it is easy to find or exclude:
`**/*.paddleocr.md` for text, `**/*.paddleocr.json` for positions.

## Text files

The OCR engine is PaddleOCR-VL 1.8 (layout analysis plus a vision-language reader). It reads tables
as HTML tables inside the Markdown.

`<name>.paddleocr.json` holds `{"pages": [{"page_index", "result": {...}}]}`. Each `result` has:

| Field | Meaning |
|---|---|
| `width`, `height` | size in pixels of the page image that was read |
| `parsing_res_list` | text blocks: `block_label` (text, title, table, …), `block_content`, `block_bbox` [x1, y1, x2, y2], `block_order` |
| `layout_det_res` | the raw layout boxes with scores |
| `retry` | only on pages that were read a second time; says which reading was kept and why |

To place a block on the PDF page, multiply its box by `page_width_in_points / width` (and the same
for height). Positions are per block (paragraph, table cell group, heading), not per word.

## Quality

See [reports/ocr_quality.md](reports/ocr_quality.md). In short: against PDFs that already had clean
built-in text, the OCR recovers a median 98.6% of the words; on scanned pages it reads clearly better
than the old text layer. A few born-digital forms and diagrams read less well than their built-in
text; they are listed there.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/download/scrape_circulars.py` | download all circulars and write `metadata.json`, `index.json`, `index.csv` |
| `scripts/ocr/count_ocr_pages.py`, `build_ocr_list.py` | count pages and list PDFs to OCR (`reports/ocr_report.csv`, `reports/ocr_list.csv`) |
| `scripts/ocr/launch_ocr.py` | upload the PDFs still missing OCR to a Kaggle GPU notebook and start it |
| `scripts/ocr/ocr_kernel.py` | the notebook that runs the OCR |
| `scripts/ocr/collect_ocr.py` | save results locally while the notebook is still running |
| `scripts/ocr/merge_retry.py` | merge a second reading of selected pages, keeping the better version |
| `scripts/ocr/audit_ocr.py` | re-check completeness and quality (`reports/ocr_audit.csv`) |

Requirements: Python 3.10+, `requests`, `beautifulsoup4`, `pymupdf`; for OCR runs, the `kaggle`
package and your own Kaggle login (`kernel-metadata.json` uses a `KAGGLE_USERNAME` placeholder that
`launch_ocr.py` fills in).
