#!/usr/bin/env python3
"""Download every PhilHealth circular (with annexes and Tamang Sagot FAQs).

Layout produced at the repository root:
  index.json                 all circulars, one record each
  index.csv                  same, flat table
  <year>/<id>/                 id = PC<year>-<number>, e.g. 2014/PC2014-0033/
      metadata.json          number, title, publication, source URLs, files
      <id>.pdf               the circular
      annex/<name>.pdf       annexes
      tamang_sagot/<name>.pdf  FAQ documents (Tamang Sagot)

Each file entry also lists its OCR files (<name>.paddleocr.md / .json, or .azureocr.*) when they exist;
OCR itself is done by scripts/ocr/.

Re-running is safe: existing files are skipped. Use --years 2024 2025 to limit.
Requires: requests, beautifulsoup4.
"""
import argparse, csv, json, re, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, unquote, urlparse

import requests
from bs4 import BeautifulSoup

BASE = "https://www.philhealth.gov.ph/circulars/"
UA = {"User-Agent": "Mozilla/5.0 (circular-archiver)"}
OUT = Path(__file__).resolve().parents[2]  # repository root: year folders live directly here
session = requests.Session()
session.headers.update(UA)


def get(url, **kw):
    for attempt in range(4):
        try:
            r = session.get(url, timeout=60, **kw)
            if r.status_code == 404:
                return r
            r.raise_for_status()
            return r
        except requests.RequestException as e:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def clean(s):
    return re.sub(r"\s+", " ", s or "").strip()


def slug(s, maxlen=100):
    s = re.sub(r"[^\w.\-]+", "_", s).strip("_")
    return s[:maxlen] or "file"


def year_pages():
    soup = BeautifulSoup(get(BASE).text, "html.parser")
    years = {}
    for a in soup.find_all("a", href=True):
        m = re.match(r"^(\d{4})/archives\.php$", a["href"])
        if m:
            years[m.group(1)] = urljoin(BASE, a["href"])
    return years


def circular_id(number, year, fallback):
    """PhilHealth's current naming, applied to every year: PC<year>-<4-digit number>[-<letter>].
    "2024-0029" -> PC2024-0029; "43, s-2000" -> PC2000-0043; "033-2015" -> PC2015-0033;
    "11-B, s-2011" -> PC2011-0011-B. The number as listed on the site stays in "number"."""
    n = number.strip()
    m = re.match(r"^(\d{4})-(\d+)$", n)
    if m:
        return f"PC{m.group(1)}-{int(m.group(2)):04d}"
    m = re.match(r"^(\d+)-?([A-Za-z]?)\s*,?\s*s[-.]?\s*(\d{4})$", n)
    if m:
        return f"PC{m.group(3)}-{int(m.group(1)):04d}" + (f"-{m.group(2).upper()}" if m.group(2) else "")
    m = re.match(r"^(\d+)-(\d{4})$", n)
    if m:
        return f"PC{m.group(2)}-{int(m.group(1)):04d}"
    return f"PC{year}-{slug(number or fallback, 40)}"


def parse_year(year, url):
    soup = BeautifulSoup(get(url).text, "html.parser")
    items = []
    for i, li in enumerate(soup.select("div.lselect2 li")):
        links = [a for a in li.find_all("a", href=True) if a["href"].lower().split("?")[0].endswith(".pdf")]
        if not links:
            continue
        num_span = li.find("span")
        m = re.search(r"Circular No\.?\s*([^)]*)\)", clean(num_span.get_text()) if num_span else "")
        number = clean(m.group(1)) if m else ""
        main, annexes, ts = None, [], []
        for a in links:
            entry = {"label": clean(a.get_text()), "url": urljoin(url, a["href"])}
            if a.find_parent("div", class_="ts") or "tamang sagot" in entry["label"].lower():
                ts.append(entry)
            elif main is None:
                main = entry
            else:
                annexes.append(entry)
        pub = clean(li.find("i").get_text()) if li.find("i") else ""
        pm = re.search(r"(\d{2}-\d{2}-\d{4})", pub)
        publisher = clean(pub.split("|")[0]) if "|" in pub else ""
        cid = circular_id(number, year, main["url"].rsplit("/", 1)[-1] if main else str(i))
        items.append({
            "id": cid,
            "year": int(year),
            "number": number,
            "title": main["label"] if main else "",
            "publication_date": pm.group(1) if pm else None,  # MM-DD-YYYY as on site
            "publisher": publisher,
            "source_page": url,
            "main": main,
            "annexes": annexes,
            "tamang_sagot": ts,
        })
    # disambiguate duplicate ids within a year
    seen = {}
    for it in items:
        n = seen.get(it["id"], 0)
        seen[it["id"]] = n + 1
        if n:
            it["id"] = f"{it['id']}_{n+1}"
    return items


def download(entry, dest: Path, known_bytes=None):
    """known_bytes: size recorded at first download; kept, because the PDF's text layer may be edited later."""
    entry["path"] = str(dest.relative_to(OUT))
    size = None
    if dest.exists() and dest.stat().st_size > 0:
        entry["status"] = "ok"
        size = known_bytes
    else:
        try:
            r = get(entry["url"])
            if r.status_code == 404 or not r.content.startswith(b"%PDF"):
                entry["status"] = f"missing ({r.status_code})"
                return entry
            dest.parent.mkdir(parents=True, exist_ok=True)
            tmp = dest.with_suffix(".part")
            tmp.write_bytes(r.content)
            tmp.rename(dest)
            entry["status"] = "ok"
        except Exception as e:
            entry["status"] = f"error: {e}"
            return entry
    entry["bytes"] = size or dest.stat().st_size
    add_ocr_paths(entry, dest)
    return entry


def add_ocr_paths(entry, pdf: Path):
    """Point the entry at its OCR files, if they have been made (see scripts/ocr)."""
    for engine in (".paddleocr", ".azureocr"):
        for key, ext in (("ocr_markdown", ".md"), ("ocr_json", ".json")):
            f = pdf.with_name(pdf.stem + engine + ext)
            if f.exists() and key not in entry:
                entry[key] = str(f.relative_to(OUT))


def process(item):
    d = OUT / str(item["year"]) / item["id"]
    jobs = []
    if item["main"]:
        jobs.append((item["main"], d / f"{item['id']}.pdf"))
    for a in item["annexes"]:
        name = slug(Path(unquote(urlparse(a["url"]).path)).stem)
        jobs.append((a, d / "annex" / f"{name}.pdf"))
    for t in item["tamang_sagot"]:
        name = slug(Path(unquote(urlparse(t["url"]).path)).stem)
        jobs.append((t, d / "tamang_sagot" / f"{name}.pdf"))
    known, meta = {}, d / "metadata.json"
    if meta.exists():
        old = json.loads(meta.read_text())
        known = {e["path"]: e.get("bytes") for e in [old["main"], *old["annexes"], *old["tamang_sagot"]]
                 if e and e.get("path")}
    for entry, dest in jobs:
        download(entry, dest, known.get(str(dest.relative_to(OUT))))
    d.mkdir(parents=True, exist_ok=True)
    (d / "metadata.json").write_text(json.dumps(item, indent=2, ensure_ascii=False))
    print(f"  {item['id']}: {sum(e.get('status')=='ok' for e,_ in jobs)}/{len(jobs)} files", flush=True)
    return item


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", nargs="*", help="only these years")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    years = year_pages()
    if args.years:
        years = {y: u for y, u in years.items() if y in args.years}
    all_items = []
    for y, url in sorted(years.items(), reverse=True):
        items = parse_year(y, url)
        print(f"{y}: {len(items)} circulars", flush=True)
        with ThreadPoolExecutor(args.workers) as ex:
            all_items += list(ex.map(process, items))

    # merge with previously indexed years when running a subset
    idx_path = OUT / "index.json"
    if args.years and idx_path.exists():
        old = [i for i in json.loads(idx_path.read_text()) if str(i["year"]) not in years]
        all_items = old + all_items
    all_items.sort(key=lambda i: (i["year"], i["id"]), reverse=True)
    OUT.mkdir(exist_ok=True)
    idx_path.write_text(json.dumps(all_items, indent=2, ensure_ascii=False))
    with open(OUT / "index.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "year", "number", "title", "publication_date", "publisher",
                    "main_path", "main_ocr_markdown", "annex_count", "tamang_sagot_count", "main_url"])
        for i in all_items:
            m = i["main"] or {}
            w.writerow([i["id"], i["year"], i["number"], i["title"], i["publication_date"],
                        i["publisher"], m.get("path", ""), m.get("ocr_markdown", ""), len(i["annexes"]),
                        len(i["tamang_sagot"]), m.get("url", "")])
    bad = [(i["id"], e["url"], e.get("status")) for i in all_items
           for e in [i["main"], *i["annexes"], *i["tamang_sagot"]] if e and e.get("status") != "ok"]
    print(f"\nDone: {len(all_items)} circulars. {len(bad)} files not downloaded.")
    for b in bad:
        print("  ", *b)


if __name__ == "__main__":
    main()
