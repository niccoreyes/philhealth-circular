#!/usr/bin/env python3
"""Merge a second-pass OCR run into the <name>.paddleocr.md/.json files, page by page.

Usage: python scripts/ocr/merge_retry.py --raw <folder with the run's files> [--imgs <extracted
ocr_out.tgz>/out] [--dry-run]. The pages to redo come from reports/ocr_retry_pages.json; each was
uploaded as single-page PDFs <name>__p<NNN>__v<A|B|C>.pdf (see VARIANTS in ocr_kernel.py).

For each page listed there are up to five versions:
  orig   the first-pass OCR page (already in <name>.paddleocr.md)
  A/B/C  second-pass readings (see VARIANTS in ocr_kernel.py)
  layer  the text layer built into the PDF (pdftotext)
Rules:
  - an OCR version is unusable if it is blank (< 5 words) or contains a runaway repeat loop
  - if the PDF page has a clean text layer, pick the usable OCR version that best matches it
    (average of word recall and precision); if none matches at least 0.6, use the text layer itself
  - otherwise pick the usable OCR version with the most dictionary words; if none is usable,
    use the text layer when it has >= 30 words and >= 70% real words, else keep the original and
    report it unresolved. A looping reading also competes as a copy with the repeat trimmed to one.
Writes the chosen page into <pdf>.md / <pdf>.json (json keeps the chosen reading's blocks and
positions, plus a "retry" note), copies its image crops, and records every decision in
reports/ocr_retry_log.json. Run with --dry-run to only print the decisions.
"""
import csv, json, re, shutil, subprocess, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "reports"
RAW = Path(sys.argv[sys.argv.index("--raw") + 1]) if "--raw" in sys.argv else None
IMGS = Path(sys.argv[sys.argv.index("--imgs") + 1]) if "--imgs" in sys.argv else None  # extracted final package
DRY = "--dry-run" in sys.argv
WORDS = set(w.strip().lower() for w in open("/usr/share/dict/words"))
WORDS |= set("""philhealth circular shall hci hcis pcb konsulta nhip annex yakap covid dengue
ang mga ng sa ay na at ito para kung ano hindi mula kanilang paano tanong sagot miyembro maaari
dapat kaukulang lamang bilang nito ba o din rin pa po kanyang ating iyong namin tungkol layunin""".split())
TAG = re.compile(r"<[^>]+>")
LOOP = re.compile(r"(\b[\w,;.()'/-]+(?:\s+[\w,;.()'/-]+){1,8}?)(?:\s+\1){4,}")
PAGE_SPLIT = re.compile(r"(<!-- page \d+ -->)")
VARIANT_NOTE = {
    "A": "read text inside picture blocks; repetition penalty 1.05",
    "B": "read text inside picture blocks; repetition penalty 1.2",
    "C": "whole page read as plain text (no layout blocks); repetition penalty 1.1",
}


def toks(t):
    return re.findall(r"[A-Za-z]{3,}", t)


def stats(text):
    plain = TAG.sub(" ", text)
    w = toks(plain)
    good = sum(x.lower() in WORDS or x.lower().rstrip("s") in WORDS for x in w)
    m = LOOP.search(plain)
    return dict(words=len(plain.split()), good=good, q=round(good / len(w), 3) if w else 0,
                loop=bool(m and len(m.group(0)) > 300), plain=plain)


def match(cand, ref):
    a = Counter(x.lower() for x in toks(ref))
    b = Counter(x.lower() for x in toks(cand))
    c = sum((a & b).values())
    rec, pre = c / max(sum(a.values()), 1), c / max(sum(b.values()), 1)
    return round((rec + pre) / 2, 3), round(rec, 3), round(pre, 3)


def md_pages(text):
    """-> {page_no: body} from a '<!-- page N -->' Markdown file."""
    parts = PAGE_SPLIT.split(text)
    out = {}
    for i in range(1, len(parts), 2):
        out[int(re.search(r"\d+", parts[i]).group())] = parts[i + 1]
    return out


def main():
    if RAW is None:
        sys.exit("give --raw <folder with the second-pass files>")
    retry = json.loads((REPORTS / "ocr_retry_pages.json").read_text())
    pdf_rows = {r["path"]: r for r in csv.DictReader(open(REPORTS / "ocr_list.csv"))}
    log = []
    for entry in retry:
        rel = entry["path"]
        stem_rel = rel[:-4]
        md_path, js_path = ROOT / (stem_rel + ".paddleocr.md"), ROOT / (stem_rel + ".paddleocr.json")
        pages_md = md_pages(md_path.read_text())
        doc = json.loads(js_path.read_text())
        for p in entry["pages"]:
            n = p["page"]
            cands = {"orig": (pages_md.get(n, ""), None)}
            for v in "ABC":
                base = f"{stem_rel}__p{n:03d}__v{v}.paddleocr"
                if (RAW / (base + ".md")).exists():
                    vmd = md_pages((RAW / (base + ".md")).read_text()).get(1, "")
                    vjs = json.loads((RAW / (base + ".json")).read_text())["pages"][0]["result"]
                    cands[v] = (vmd, vjs)
            for k in list(cands):          # loop-trimmed copies: the repeated phrase kept once
                t, j = cands[k]
                if stats(t)["loop"]:
                    cands[k + "*"] = (LOOP.sub(r"\1", t), j)
            layer = subprocess.run(["pdftotext", "-layout", "-f", str(n), "-l", str(n), str(ROOT / rel), "-"],
                                   capture_output=True, text=True, errors="ignore").stdout
            ls = stats(layer)
            layer_clean = pdf_rows[rel]["scan"] != "True" and ls["words"] >= 30 and ls["q"] >= 0.85
            info = {k: {kk: vv for kk, vv in stats(t).items() if kk != "plain"} for k, (t, _) in cands.items()}
            usable = [k for k, s in info.items() if s["words"] >= 5 and not s["loop"]]
            choice, why = None, ""
            if layer_clean:
                scored = {k: match(stats(cands[k][0])["plain"], layer) for k in usable}
                for k, s in scored.items():
                    info[k]["match"] = s
                if scored and max(s[0] for s in scored.values()) >= 0.6:
                    choice = max(scored, key=lambda k: scored[k][0]); why = "best match to the clean text layer"
                else:
                    choice, why = "layer", "no OCR reading matched the clean text layer"
            elif usable:
                choice = max(usable, key=lambda k: info[k]["good"]); why = "most real words"
                if choice.startswith("C"):   # C has no layout/tables: keep a layout reading that is nearly as complete
                    lay = [k for k in usable if not k.startswith("C") and info[k]["good"] >= 0.9 * info[choice]["good"]]
                    if lay:
                        choice = max(lay, key=lambda k: info[k]["good"]); why = "nearly as complete as plain reading, keeps layout/tables"
            elif ls["words"] >= 30 and ls["q"] >= 0.7:
                choice, why = "layer", "every OCR reading blank or looping; text layer readable"
            else:
                choice, why = "orig", "kept: every reading finds the page nearly empty (no usable text layer)"
            log.append(dict(path=rel, page=n, issue=p["issue"], choice=choice, why=why,
                            layer_words=ls["words"], layer_quality=ls["q"], layer_clean=layer_clean, candidates=info))
            if DRY or choice == "orig":
                continue
            jpage = next(x for x in doc["pages"] if x["page"] == n)
            if choice == "layer":
                body = "\n```text\n" + layer.strip("\f\n") + "\n```\n"
                jpage["retry"] = {"source": "pdf_text_layer", "reason": why,
                                  "note": "Markdown for this page is the PDF's own text; blocks below are the first-pass OCR"}
            elif choice == "orig*":
                body = "\n" + cands[choice][0].strip() + "\n"
                jpage["retry"] = {"source": "first pass, repeated phrase trimmed to one copy", "reason": why}
            else:
                body, vjs = cands[choice]
                choice = choice.rstrip("*")
                img_dir = Path(stem_rel).name + ".paddleocr-img"
                vimg = f"{Path(stem_rel).name}__p{n:03d}__v{choice.rstrip('*')}.paddleocr-img"
                for m in set(re.findall(re.escape(vimg) + r"/([\w.\-]+)", body)):
                    new = f"p{n}_r{choice}_{m.split('_', 1)[1] if m.startswith('p1_') else m}"
                    body = body.replace(f"{vimg}/{m}", f"{img_dir}/{new}")
                    if IMGS:
                        src = IMGS / Path(stem_rel).parent / vimg / m
                        if src.exists():
                            (ROOT / Path(stem_rel).parent / img_dir).mkdir(parents=True, exist_ok=True)
                            shutil.copy2(src, ROOT / Path(stem_rel).parent / img_dir / new)
                vjs["page_index"] = n - 1
                vjs["page_count"] = len(doc["pages"])
                jpage["result"] = vjs
                jpage["retry"] = {"source": f"second pass {choice}", "settings": VARIANT_NOTE[choice], "reason": why,
                                  "trimmed_repeat": log[-1]["choice"].endswith("*")}
                body = "\n" + body.strip() + "\n"
            pages_md[n] = body if body.endswith("\n") else body + "\n"
        if not DRY:
            md_path.write_text("\n".join(f"<!-- page {k} -->\n{v.strip()}\n" for k, v in sorted(pages_md.items())))
            js_path.write_text(json.dumps(doc, ensure_ascii=False))
    (REPORTS / ("ocr_retry_log.dry.json" if DRY else "ocr_retry_log.json")).write_text(json.dumps(log, indent=1))
    c = Counter(x["choice"] for x in log)
    print(f"{len(log)} pages: " + ", ".join(f"{k}={v}" for k, v in sorted(c.items())))
    for x in log:
        print(f"  {x['path']} p{x['page']}: {x['choice']:5} ({x['why']})")


if __name__ == "__main__":
    main()
