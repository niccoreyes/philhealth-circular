"""Write the OCR text into the PDFs themselves as an invisible, searchable text layer.

For each page of each PDF the script compares the text already in the PDF with the OCR text
(<name>.paddleocr.json or .azureocr.json) and decides:

  digital page (the PDF has real, visible text)        -> left alone
  page with no text at all                              -> OCR text added
  scanned page with an older OCR text layer             -> old layer swapped for the OCR text,
                                                           only when the OCR text reads at least as
                                                           well and finds at least 90% as many real words
  anything else                                         -> left alone

The added text is invisible (like any OCR layer): the page looks exactly the same. It is placed
block by block at the positions in the JSON, so search, copy and text extraction work; positions are
per block, not per word. Each changed page is rendered before and after and must look identical,
and its extracted text must read at least as well as before; otherwise the page is left as it was.

Usage: python scripts/ocr/apply_text_layer.py [--dry-run] [--only <path-prefix>] [--workers N]
Writes every page decision to reports/text_layer_decisions.csv (--only keeps the other PDFs' rows). The PDFs are changed in place:
use git to see or undo the changes.
"""
import csv, json, math, os, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import fitz

from common import merge_rows, ocr_file, only_arg

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "reports"
DRY = "--dry-run" in sys.argv
ONLY = only_arg()
WORKERS = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 8

FILIPINO = "philhealth circular shall hci konsulta nhip annex ang mga ng sa ay na at ito para kung ano hindi"
try:
    WORDS = {w.strip().lower() for w in open("/usr/share/dict/words")} | set(FILIPINO.split())
except OSError:
    sys.exit("needs a word list at /usr/share/dict/words")
TAG = re.compile(r"<[^>]+>")
SKIP_LABELS = {"image", "header_image", "footer_image", "seal", "chart"}
FONT = None


def quality(text):
    """(share of real words, number of words) over words of 3+ letters."""
    w = re.findall(r"[A-Za-z]{3,}", text)
    if not w:
        return 0.0, 0
    good = sum(x.lower() in WORDS or x.lower().rstrip("s") in WORDS for x in w)
    return good / len(w), len(w)


def block_lines(block):
    """Plain-text lines of one OCR block (tables: one line per row, cells separated by ' | ')."""
    c = block.get("block_content") or ""
    if block["block_label"] in SKIP_LABELS and not TAG.sub("", c).strip():
        return []
    if "<tr" in c:
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", c, flags=re.S)
        lines = [" | ".join(TAG.sub("", cell).strip() for cell in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, flags=re.S)) for r in rows]
    else:
        lines = TAG.sub(" ", c).split("\n")
    return [re.sub(r"\s+", " ", l).strip() for l in lines if l.strip()]


def wrap(lines, width, fs):
    out = []
    for line in lines:
        cur = ""
        for word in line.split(" "):
            t = f"{cur} {word}" if cur else word
            if cur and FONT.text_length(t, fs) > width:
                out.append(cur)
                cur = word
            else:
                cur = t
        out.append(cur)
    return out


def layout(lines, rect):
    """Fit the lines into rect: returns (fontsize, wrapped lines)."""
    w, h = rect.width, rect.height
    total = sum(FONT.text_length(l, 1) for l in lines) or 1
    n = max(len(lines), math.ceil(math.sqrt(total * h / w)))
    fs = h / n / 1.15
    for _ in range(40):
        out = wrap(lines, w, fs)
        if len(out) * fs * 1.15 <= h + 0.01 and all(FONT.text_length(l, fs) <= w + 0.5 for l in out):
            return fs, out
        fs *= 0.92
    return fs, out


def add_layer(page, res):
    """Write the OCR blocks of one page as invisible text. Returns the text written."""
    vis = page.rect  # page as displayed (rotation applied), same as the image the OCR saw
    sx, sy = vis.width / res["width"], vis.height / res["height"]
    placed, written = [], []
    for b in res["parsing_res_list"]:
        lines = block_lines(b)
        if not lines:
            continue
        x1, y1, x2, y2 = b["block_bbox"]
        r = fitz.Rect(x1 * sx, y1 * sy, x2 * sx, y2 * sy) & vis
        if r.is_empty or r.width < 2 or r.height < 2:
            continue
        fs, out = layout(lines, r)
        for i, line in enumerate(out):
            placed.append((fitz.Point(r.x0, r.y0 + fs * (1.15 * i + 1)), line, fs))
        written.extend(lines)
    if not placed:
        return ""
    if not page.is_wrapped:
        page.wrap_contents()  # isolate the page's own drawing state (e.g. an unclosed scale) from the new text
    rot = page.rotation
    if rot == 0:
        tw = fitz.TextWriter(page.rect)
        for pt, line, fs in placed:
            tw.append(pt, line, font=FONT, fontsize=fs)
        tw.write_text(page, render_mode=3)
    else:  # write each line in unrotated page space, turned so it reads upright when displayed
        m = page.derotation_matrix
        page.set_rotation(0)
        for pt, line, fs in placed:
            u = pt * m
            tw = fitz.TextWriter(page.rect)
            tw.append(u, line, font=FONT, fontsize=fs)
            tw.write_text(page, render_mode=3, morph=(u, fitz.Matrix(rot)))
        page.set_rotation(rot)
    return "\n".join(written)


def classify(page):
    area = page.rect.width * page.rect.height
    img = 0.0
    for x in page.get_images(full=True):
        try:
            img += sum(r.width * r.height for r in page.get_image_rects(x[0]))
        except Exception:
            pass
    old = page.get_text()
    oq, on = quality(old)
    if on < 5:
        return "no_text", oq, on
    if img >= 0.7 * area:
        return "scan_with_old_ocr", oq, on
    return ("digital_clean" if oq >= 0.8 else "digital_poor"), oq, on


def pix(page):
    return page.get_pixmap(dpi=50, colorspace=fitz.csGRAY, annots=False).samples


def remove_old_text(page):
    """Remove the invisible OCR text; if visible-but-hidden text remains, remove all text."""
    before = page.get_text()
    whole = page.rect * page.derotation_matrix  # redaction areas use unrotated page coordinates
    page.add_redact_annot(whole, fill=False, cross_out=False)
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                          text=fitz.PDF_REDACT_TEXT_REMOVE_INVISIBLE)
    if quality(page.get_text())[1] >= 5 and quality(before)[1] >= 5:
        page.add_redact_annot(whole, fill=False, cross_out=False)
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE,
                              text=fitz.PDF_REDACT_TEXT_REMOVE)


def build(path, plan):
    """Apply plan {page_no: action} to a fresh copy; returns the document."""
    doc = fitz.open(path)
    for n, (action, res) in plan.items():
        page = doc[n - 1]
        if action == "replace":
            remove_old_text(page)
        add_layer(page, res)
    return doc


def process(rel):
    global FONT
    FONT = FONT or fitz.Font("helv")
    path = ROOT / rel
    js = ocr_file(path, ".json")
    rows = []
    if not js:
        return [[rel, "", "", "", "", "", "", "keep", "no OCR file"]]
    pages = {p["page"]: p["result"] for p in json.loads(js.read_text())["pages"]}
    orig = fitz.open(path)
    info, plan = {}, {}
    for i, page in enumerate(orig):
        res = pages.get(i + 1)
        cls, oq, on = classify(page)
        new = "\n".join(l for b in (res or {}).get("parsing_res_list", []) for l in block_lines(b))
        nq, nn = quality(new)
        if res is None:
            act, why = "keep", "no OCR for this page"
        elif cls.startswith("digital"):
            act, why = "keep", "page has its own digital text"
        elif cls == "no_text":
            act, why = ("add", "page had no text") if nn >= 3 else ("keep", "OCR found no words either")
        elif nq >= oq and nq * nn >= 0.9 * oq * on:
            act, why = "replace", "OCR text reads better than the old layer"
        else:
            act, why = "keep", "old text layer reads as well or better"
        info[i + 1] = [cls, round(oq, 3), on, round(nq, 3), nn, act, why]
        if act != "keep":
            plan[i + 1] = (act, res)

    if plan and not DRY:
        ref = fitz.open(path)  # untouched copy for render comparison (inspecting a page can alter its render)
        for attempt in range(3):
            doc = build(path, plan)
            looks_same = {n: pix(ref[n - 1]) == pix(doc[n - 1]) for n in plan}  # render all before reading text
            failed = []
            for n in plan:
                if not looks_same[n]:
                    failed.append((n, "keep", "writing text would change how the page looks"))
                    continue
                q2, n2 = quality(doc[n - 1].get_text())
                oq, on = info[n][1], info[n][2]
                if n2 < 0.9 * info[n][4] or (on >= 5 and (q2 < oq - 0.02 or q2 * n2 < 0.9 * oq * on)):
                    failed.append((n, "keep", "written text did not extract cleanly"))
                elif n2 > 1.2 * info[n][4] + 5:
                    failed.append((n, "keep", "old text layer could not be removed"))
            if not failed:
                break
            for n, act, why in failed:
                plan.pop(n)
                info[n][5:7] = [act, why]
            doc.close()
            if not plan:
                doc = None
                break
        if plan and doc is not None:
            doc.subset_fonts()
            tmp = path.with_name(path.name + ".tmp")
            doc.save(tmp, garbage=3, deflate=True)
            doc.close()
            check = fitz.open(tmp)
            ok = check.page_count == orig.page_count and all(pix(check[n - 1]) == pix(ref[n - 1]) for n in plan)
            check.close()
            if ok:
                os.replace(tmp, path)
            else:
                tmp.unlink()
                for n in plan:
                    info[n][5:7] = ["keep", "saved file did not match the original page"]
        ref.close()
    orig.close()
    return [[rel, n] + v for n, v in sorted(info.items())]


def main():
    rels = [r["path"] for r in csv.DictReader(open(REPORTS / "ocr_list.csv")) if r["path"].startswith(ONLY)]
    out = []
    with ProcessPoolExecutor(WORKERS) as ex:
        for k, rows in enumerate(ex.map(process, rels, chunksize=2), 1):
            out.extend(rows)
            if k % 100 == 0:
                print(f"{k}/{len(rels)} PDFs", flush=True)
    name = "text_layer_decisions.dry.csv" if DRY else "text_layer_decisions.csv"
    merged = merge_rows(REPORTS / name, out, ONLY, dicts=False)
    with open(REPORTS / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["path", "page", "page_type", "old_quality", "old_words", "ocr_quality", "ocr_words", "decision", "reason"])
        w.writerows(merged)
    from collections import Counter
    print(Counter((r[2], r[7]) for r in out))
    print("written", REPORTS / name)


if __name__ == "__main__":
    main()
