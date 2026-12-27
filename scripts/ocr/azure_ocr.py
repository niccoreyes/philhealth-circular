#!/usr/bin/env python3
"""OCR a few PDFs with Azure Document Intelligence (layout model): no GPU job needed.

Meant for small updates, such as one new circular. For each PDF that has no OCR files yet it writes,
next to the PDF and in the same structure as the .paddleocr files:
  <name>.azureocr.md      text, one section per page (<!-- page N -->), tables as HTML
  <name>.azureocr.json    text blocks with label, position and reading order
  <name>.azureocr-img/    crops of the pictures found on the pages

Every page is sent as a 300-dpi image, so an old text layer in the PDF cannot influence the result.
Readings corrected by hand against the scan are listed in reports/ocr_corrections.csv and applied here.

Usage: python scripts/ocr/azure_ocr.py <path-prefix> [--force]     e.g. 2026/PC2026-0026
Needs: pip install azure-ai-documentintelligence pymupdf, and the environment variables
AZURE_DI_ENDPOINT and AZURE_DI_API_KEY. Azure bills per page.
"""
import csv, html, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import fitz
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential

from common import ocr_file

ROOT = Path(__file__).resolve().parents[2]
MODEL = "prebuilt-layout"
DPI = 300       # image sent to Azure
OUT_DPI = 144   # pixel grid of the saved positions (same as the .paddleocr files)
SCALE = OUT_DPI / DPI
LABELS = {"title": "doc_title", "sectionHeading": "paragraph_title", "pageHeader": "header",
          "pageFooter": "footer", "pageNumber": "number", "footnote": "footnote",
          "formulaBlock": "display_formula"}
NOT_IN_MD = {"number", "aside_text"}  # page numbers and margin stamps: kept in the JSON only


STAMP = re.compile(r".{0,8}(MASTER|COPY|DC:|Date:|\d{1,2}/\d{1,2}/).{0,40}", re.S)  # "MASTER COPY / DC: / Date:" stamp
CORRECTIONS = ROOT / "reports" / "ocr_corrections.csv"  # readings fixed by hand against the scan


def label_of(label, text, box, width):
    """Sideways stamps in the left margin are not part of the running text."""
    x1, y1, x2, y2 = box
    sideways = x2 < 0.12 * width and y2 - y1 > 2 * (x2 - x1)
    stamp = x2 < 0.27 * width and STAMP.fullmatch(text.strip())
    return "aside_text" if label in ("text", "aside_text") and (sideways or stamp) else label


def correct(blocks, rel, page_no):
    """Apply the hand-checked corrections for this page and note them on the block."""
    if not CORRECTIONS.exists():
        return
    for c in csv.DictReader(open(CORRECTIONS, newline="")):
        if (c["path"], c["page"]) != (rel, str(page_no)):
            continue
        hits = [b for b in blocks if c["ocr_text"] in b["block_content"]]
        if sum(b["block_content"].count(c["ocr_text"]) for b in hits) != 1:
            sys.exit(f"correction does not match exactly once: {c}")
        hits[0]["block_content"] = hits[0]["block_content"].replace(c["ocr_text"], c["corrected_text"])
        hits[0].setdefault("corrected", []).append([c["ocr_text"], c["corrected_text"]])


def bbox(regions):
    xs = [v for r in regions for v in r["polygon"][0::2]]
    ys = [v for r in regions for v in r["polygon"][1::2]]
    return [round(v * SCALE) for v in (min(xs), min(ys), max(xs), max(ys))]


def inside(item, spans):
    """Is the item's text (its first span) part of one of these spans?"""
    return any(s["offset"] <= item["spans"][0]["offset"] < s["offset"] + s["length"] for s in spans)


def table_html(table):
    rows = [[] for _ in range(table["rowCount"])]
    for c in sorted(table["cells"], key=lambda c: (c["rowIndex"], c["columnIndex"])):
        tag = "th" if c.get("kind") == "columnHeader" else "td"
        span = "".join(f' {a}="{c[k]}"' for a, k in (("rowspan", "rowSpan"), ("colspan", "columnSpan"))
                       if c.get(k, 1) > 1)
        text = c["content"].replace(":selected:", "☑").replace(":unselected:", "☐")
        rows[c["rowIndex"]].append(f"<{tag}{span}>{html.escape(text, quote=False)}</{tag}>")
    return "<table border=1>" + "".join(f"<tr>{''.join(r)}</tr>" for r in rows) + "</table>"


def page_blocks(res, width):
    """Azure's result for one page -> blocks in reading order."""
    tables = res.get("tables") or []
    figures = [f for f in res.get("figures") or [] if f.get("boundingRegions")]
    table_spans = [s for t in tables for s in t["spans"]]
    found = [(t["spans"][0]["offset"], "table", table_html(t), bbox(t["boundingRegions"])) for t in tables]
    for f in figures:
        at = f["spans"][0]["offset"] if f.get("spans") else len(res["content"])
        found.append((at - 0.5, "image", "", bbox(f["boundingRegions"])))
    for p in res.get("paragraphs") or []:
        if inside(p, table_spans):
            continue
        box = bbox(p["boundingRegions"])
        text = p["content"].replace(":selected:", "☑").replace(":unselected:", "☐")
        label = label_of(LABELS.get(p.get("role"), "text"), text, box, width)
        found.append((p["spans"][0]["offset"], label, text, box))
    blocks, order = [], 0
    for i, (_, label, text, box) in enumerate(sorted(found, key=lambda b: b[0])):
        if label not in NOT_IN_MD:
            order += 1
        blocks.append({"block_label": label, "block_content": text, "block_bbox": box, "block_id": i,
                       "block_order": None if label in NOT_IN_MD else order})
    return blocks


def markdown(blocks, page_no, img_dir, width):
    out = []
    for b in blocks:
        label, text = b["block_label"], b["block_content"]
        if label in NOT_IN_MD:
            continue
        if label == "image":
            x1, y1, x2, y2 = b["block_bbox"]
            out.append(f'<div style="text-align: center;"><img src="{img_dir}/{crop_name(page_no, b)}" '
                       f'alt="Image" width="{round(100 * (x2 - x1) / width)}%" /></div>')
        elif label == "doc_title":
            out.append("# " + text.replace("\n", " "))
        elif label == "paragraph_title":
            out.append("## " + text.replace("\n", " "))
        else:
            out.append(text)
    return "\n\n".join(out)


def crop_name(page_no, block):
    return f"p{page_no}_img_in_image_box_{'_'.join(map(str, block['block_bbox']))}.jpg"


def ocr_page(client, png):
    return client.begin_analyze_document(MODEL, png, content_type="image/png").result().as_dict()


def ocr_pdf(client, pdf: Path):
    doc = fitz.open(pdf)
    pngs = [p.get_pixmap(dpi=DPI, colorspace=fitz.csGRAY).tobytes("png") for p in doc]
    with ThreadPoolExecutor(4) as ex:
        results = list(ex.map(lambda b: ocr_page(client, b), pngs))
    img_dir = pdf.with_name(pdf.stem + ".azureocr-img")
    pages, md = [], []
    for n, (page, res) in enumerate(zip(doc, results), 1):
        size = res["pages"][0]
        width, height = round(size["width"] * SCALE), round(size["height"] * SCALE)
        blocks = page_blocks(res, width)
        correct(blocks, str(pdf.relative_to(ROOT)), n)
        for b in blocks:
            if b["block_label"] == "image":
                img_dir.mkdir(exist_ok=True)
                clip = fitz.Rect(b["block_bbox"]) * (72 / OUT_DPI)
                page.get_pixmap(dpi=OUT_DPI, clip=clip).save(img_dir / crop_name(n, b), jpg_quality=90)
        words = [w["confidence"] for w in size.get("words") or []]
        pages.append({"page": n, "result": {
            "page_index": n - 1, "page_count": len(doc), "width": width, "height": height,
            "mean_word_confidence": round(sum(words) / len(words), 4) if words else None,
            "parsing_res_list": blocks}})
        md.append(f"<!-- page {n} -->\n{markdown(blocks, n, img_dir.name, width)}\n")
    pdf.with_name(pdf.stem + ".azureocr.json").write_text(json.dumps({
        "source": str(pdf.relative_to(ROOT)),
        "engine": f"Azure Document Intelligence {MODEL} ({results[0].get('apiVersion', '')})",
        "coords": "pixels of the page image; scale by PDF page size / (width,height)",
        "pages": pages}, ensure_ascii=False))
    pdf.with_name(pdf.stem + ".azureocr.md").write_text("\n".join(md))
    print(f"{pdf.relative_to(ROOT)}: {len(doc)} pages", flush=True)


def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    if len(args) != 1:
        sys.exit(__doc__)
    pdfs = [p for p in sorted(ROOT.glob("[12][0-9][0-9][0-9]/**/*.pdf"))
            if str(p.relative_to(ROOT)).startswith(args[0])
            and ("--force" in sys.argv or not ocr_file(p, ".md"))]
    if not pdfs:
        sys.exit("nothing to do: no PDFs without OCR files under that path")
    client = DocumentIntelligenceClient(os.environ["AZURE_DI_ENDPOINT"],
                                        AzureKeyCredential(os.environ["AZURE_DI_API_KEY"]))
    for pdf in pdfs:
        ocr_pdf(client, pdf)


if __name__ == "__main__":
    main()
