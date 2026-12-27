# PhilHealth circulars archive

Every circular published at <https://www.philhealth.gov.ph/circulars/> (2000–2026), with its
annexes and "Tamang Sagot" FAQ sheets, saved as PDF together with good-quality machine-readable text.

- 832 circulars, 1,350 PDFs, 11,133 pages (last checked against the website: 2026-12-27)
- Every PDF has a Markdown text version and a JSON file with the position of each text block
- 6 links on PhilHealth's site were broken (HTTP 404) at download time; they are listed with `"status": "missing (404)"`

The PDFs are public documents from PhilHealth. This repository only organises them and adds text.

## Logical architecture

```text
PhilHealth website (circulars/ archives + PDF links)
        |
        |  1. Harvest
        v
scripts/download/scrape_circulars.py
        |
        |  downloads + metadata
        v
<year>/PC<year>-<number>/  (metadata.json, main PDF, annex/, tamang_sagot/)
index.json / index.csv
        |
        |  2. Decide what needs OCR
        v
scripts/ocr/count_ocr_pages.py -> reports/ocr_report.csv
scripts/ocr/build_ocr_list.py  -> reports/ocr_list.csv
        |
        |  3. OCR compute
        v
scripts/ocr/launch_ocr.py -> Kaggle GPU job (scripts/ocr/ocr_kernel.py)
        |                    PaddleOCR-VL 1.8 + vLLM
        |  live log             |
        v                       v
scripts/ocr/collect_ocr.py       *.paddleocr.md
                                 *.paddleocr.json
                                 *.paddleocr-img/
        |
        |  4. Clean up + audit
        v
scripts/ocr/merge_retry.py -> reports/ocr_retry_log.json
scripts/ocr/audit_ocr.py   -> reports/ocr_audit.csv, reports/ocr_quality.md
        |
        |  5. Write the text back into the PDFs
        v
scripts/ocr/apply_text_layer.py -> reports/text_layer_decisions.csv
        |
        v
Searchable PDFs + all OCR files + a reproducible record of every decision
```

The archive has four layers:

| Layer | What lives there | Purpose |
|---|---|---|
| Source | `https://www.philhealth.gov.ph/circulars/` | The public record being archived |
| Archive | `<year>/PC<year>-<number>/`, `metadata.json`, `index.json`/`index.csv` | One folder per circular, keeping the PDF, its annexes, FAQ sheets and provenance together |
| Text/OCR | `*.paddleocr.md`, `*.paddleocr.json`, `*.paddleocr-img/` | Machine-readable text, block positions and image crops, stored next to the PDF they came from |
| Processing + audit | `scripts/`, `reports/` | Reproducible harvesting/OCR commands and a per-file/per-page trail of what was done and why |

## How the archive was harvested

`scripts/download/scrape_circulars.py` walks the public listing and downloads every PDF it links
to:

1. It starts at the circulars index, finds each year's archive page (`YYYY/archives.php`) and
   parses the circular entries in `div.lselect2 li`.
2. Each entry's PDF links are split into the main circular, annexes and "Tamang Sagot" FAQ sheets.
   The circular number printed on the website is kept in `metadata.json`'s `number` field, while
   the folder/file ID is normalised to PhilHealth's current style, `PC<year>-<number>` (see
   [Names](#names)).
3. Files are downloaded with retries into the matching year folder. Repeated runs skip files that
   already exist, so the scraper can be re-run safely; `--years` limits it to selected years.
4. Every circular gets its own `metadata.json` with title, publication date, publisher, source page,
   original document URL, local paths and download status. The same records are aggregated into
   `index.json` and `index.csv`. Broken links remain in the catalogue with
   `"status": "missing (404)"`.
5. If OCR files already exist next to a PDF, the catalogue's `ocr_markdown`/`ocr_json` fields point
   to them; otherwise only the PDF paths are recorded.

## How the PDFs were reprocessed as OCR

Many older circulars are scans with no text, a poor old text layer, or broken text. The pipeline
keeps born-digital PDFs alone and creates a consistent text record for the rest:

1. **Measure.** `count_ocr_pages.py` runs Poppler's `pdfinfo` and `pdftotext -layout` on every PDF
   and counts pages with fewer than 20 words (`reports/ocr_report.csv`).
2. **Select.** `build_ocr_list.py` flags a PDF for OCR when it has empty pages (`no_text`), is a
   scan (at least 80% of pages are large images; `scan`), or has garbled text/encoding
   (`garbled`). Clean digital PDFs stay on their existing text. The list is
   `reports/ocr_list.csv`.
3. **OCR on GPU.** `launch_ocr.py` sends the PDFs still missing a `.paddleocr.md` to a Kaggle
   notebook (`ocr_kernel.py`, PaddleOCR-VL 1.8 with a vLLM server). Large PDFs are split into
   16-page chunks; two GPUs run OCR workers with resumable chunks, claims and retries. Finished
   results are streamed through the job log and saved locally by `collect_ocr.py`, while picture
   crops come from the final Kaggle package. Each PDF becomes `<name>.paddleocr.md`,
   `<name>.paddleocr.json` (page size, text blocks, labels, bounding boxes and layout scores) and
   `<name>.paddleocr-img/` (crops referenced from the Markdown).
   **Small updates** (a new circular) skip the GPU job: `azure_ocr.py` reads the pages with Azure
   Document Intelligence and writes `<name>.azureocr.md`, `.json` and `-img/` with the same structure.
   PC2026-0026 was the first one read this way. Readings corrected by hand against the scan are listed
   in `reports/ocr_corrections.csv`.
4. **Retry bad pages.** Pages flagged as empty or stuck in repetition were re-read three ways
   (variants A/B/C in `ocr_kernel.py`). `merge_retry.py` keeps the best reading per page: a
   reading that is blank or loops is rejected; a clean PDF text layer is used as a reference when
   available; otherwise readable OCR text with the most dictionary words wins. Every choice is
   recorded in `reports/ocr_retry_log.json` and as a `retry` note in the page's JSON.
5. **Audit.** `audit_ocr.py` checks completeness, page numbering, empty pages, runaway repetition,
   junk characters, word quality, table blocks and word recall against clean digital text. The
   results are in `reports/ocr_audit.csv` and summarised in [reports/ocr_quality.md](reports/ocr_quality.md).
6. **Write the text layer into the PDFs.** `apply_text_layer.py` compares each page's existing
   text with the OCR text. It keeps digital pages and good old layers, replaces a poor old layer
   when the OCR reads better, and adds OCR text to pages that had none. The text is written
   invisibly at the position of each OCR block (`block_bbox` scaled to the displayed PDF page),
   with rotation handled for rotated pages. Each changed page is rendered before and after to
   check the visible page is unchanged, then read back to check the text extracts cleanly. Every
   page decision and reason is in `reports/text_layer_decisions.csv`.

The text layer is positioned per OCR block, not per word: search, select-and-copy and machine
reading work, while a PDF viewer's selection highlight follows each wrapped line/block rather than
individual printed glyphs. The original downloads remain available in the first commits of git
(`git show b105ca1:<path>`).

## Repository hygiene

`.gitignore` excludes local-machine/tool data that should not be published: `.commandcode/`,
`.claude/`, logs (`*.log`), Python caches, OS/editor files, and credentials (`.env`, `.kaggle/`,
`kaggle.json`, `access_token`). The scripts read the Kaggle username from the local Kaggle login
rather than committing it. Check `git status --ignored` before publishing; the archive itself only
contains public PhilHealth PDFs and the derived OCR/report files.

## Layout

```
<year>/PC<year>-<number>/            e.g. 2014/PC2014-0033/
  metadata.json                     title, date, publisher, source URLs, file paths
  PC2014-0033.pdf                   the circular itself
  PC2014-0033.paddleocr.md          its text, one section per page (<!-- page N -->)
  PC2014-0033.paddleocr.json        text blocks with positions, labels and reading order
  PC2014-0033.paddleocr-img/        crops of pictures, signatures and charts found on the pages
  annex/<name>.pdf  (+ the same .paddleocr.* files)
  tamang_sagot/<name>.pdf  (+ the same .paddleocr.* files)
index.json, index.csv               catalogue of all circulars (one entry per circular)
reports/                            data-quality reports and page lists
scripts/                            the tools that built this archive
```

Every file produced by OCR carries `.paddleocr` in its name, so it is easy to find or exclude:
`**/*.paddleocr.md` for text, `**/*.paddleocr.json` for positions. Circulars added since 2026-12-27
carry `.azureocr` instead; `**/*ocr.md` and `**/*ocr.json` find both, and `ocr_markdown`/`ocr_json` in
the catalogue always point to the right file.

## Names

Every circular is named the way PhilHealth names its recent ones, `PC<year>-<number>` with a
four-digit number (e.g. `PC2014-0033`, `PC2026-0025`), for every year since 2000; two 2011 circulars
carry a letter (`PC2011-0011-A`, `-B`). The document itself may print the number differently
(e.g. "No. 33, s. 2014"); that form is kept in `number` in `metadata.json`, and the file's original
web address in `main.url`. Annexes and FAQ sheets keep PhilHealth's file names. Earlier folder and file
names are listed in `reports/renamed_paths.csv`.

## Text files

The OCR engine is PaddleOCR-VL 1.8 (layout analysis plus a vision-language reader); for `.azureocr` files
it is Azure Document Intelligence (`prebuilt-layout`), which has no `layout_det_res`. It reads tables
as HTML tables inside the Markdown.

`<name>.paddleocr.json` holds `{"pages": [{"page_index", "result": {...}}]}`. Each `result` has:

| Field | Meaning |
|---|---|
| `width`, `height` | size in pixels of the page image that was read |
| `parsing_res_list` | text blocks: `block_label` (text, title, table, …), `block_content`, `block_bbox` [x1, y1, x2, y2], `block_order` |
| `layout_det_res` | the raw layout boxes with scores |
| `corrected` | only on blocks corrected by hand: the original and the corrected reading |
| `retry` | only on pages that were read a second time; says which reading was kept and why |

To place a block on the PDF page, multiply its box by `page_width_in_points / width` (and the same
for height). Positions are per block (paragraph, table cell group, heading), not per word.

## Text inside the PDFs

The PDFs themselves are searchable: their invisible text layer was updated from the OCR, page by page,
and the pages look exactly as before.

| Page type | Pages | What was done |
|---|---|---|
| Scan with an older text layer | 5,092 | old layer replaced by the OCR text (reads better) |
| Scan with an older text layer | 785 | kept: the old layer found as many real words |
| Page with no text at all | 2,075 | OCR text added |
| Page with real digital text | 3,168 | left alone |
| Other | 13 | left alone (no words found, or the text could not be written cleanly) |

Every decision, with its reason, is in `reports/text_layer_decisions.csv`. The added text sits at the
position of each OCR block, so search, select-and-copy and text extraction work; it is not aligned word
by word. The versions as downloaded from PhilHealth are in the first commits of this repository
(`git show b105ca1:<path>`). The change is made by `scripts/ocr/apply_text_layer.py`.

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
| `scripts/ocr/azure_ocr.py` | OCR a few new PDFs without a GPU job, e.g. `azure_ocr.py 2026/PC2026-0026` |
| `scripts/ocr/launch_ocr.py` | upload the PDFs still missing OCR to a Kaggle GPU notebook and start it |
| `scripts/ocr/ocr_kernel.py` | the notebook that runs the OCR |
| `scripts/ocr/collect_ocr.py` | save results locally while the notebook is still running |
| `scripts/ocr/merge_retry.py` | merge a second reading of selected pages, keeping the better version |
| `scripts/ocr/audit_ocr.py` | re-check completeness and quality (`reports/ocr_audit.csv`) |
| `scripts/ocr/apply_text_layer.py` | write the OCR text into the PDFs where it is better (`reports/text_layer_decisions.csv`) |

To add new circulars: run the download script, then `azure_ocr.py <path>`, then `count_ocr_pages.py`,
`build_ocr_list.py`, `audit_ocr.py` and `apply_text_layer.py`, each with `--only <path>` so the rest of the
archive is left alone, and the download script again to put the text files in the catalogue.

Requirements: Python 3.10+, `requests`, `beautifulsoup4`, `pymupdf`; for OCR runs, the `kaggle`
package and your own Kaggle login, or `azure-ai-documentintelligence` and your own Azure key (`kernel-metadata.json` uses a `KAGGLE_USERNAME` placeholder that
`launch_ocr.py` fills in).
