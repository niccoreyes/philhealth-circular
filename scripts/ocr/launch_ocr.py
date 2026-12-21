"""Push the OCR job to Kaggle for every PDF that has no <name>.paddleocr.md next to it yet.

Puts the remaining PDF paths into the job's TODO list and pushes it as a new version of the Kaggle
kernel. Safe to run again after a run dies: it always continues from what is already saved locally.
The PDFs must first be uploaded as the Kaggle dataset named in kernel-metadata.json.

Usage: python scripts/ocr/launch_ocr.py [--dry-run]
"""
import csv, json, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

pdfs = sorted(str(p.relative_to(ROOT)) for p in ROOT.glob("[12][0-9][0-9][0-9]/**/*.pdf"))
todo = [p for p in pdfs if not (ROOT / (p[:-4] + ".paddleocr.md")).exists()]
pages_of = {r["path"]: int(r["pages"]) for r in csv.DictReader(open(ROOT / "reports" / "ocr_list.csv"))}
print(f"{len(pdfs) - len(todo)} PDFs already have OCR, {len(todo)} to do "
      f"({sum(pages_of.get(p, 0) for p in todo)} pages)")
if not todo or "--dry-run" in sys.argv:
    sys.exit(0)

src = (HERE / "ocr_kernel.py").read_text()
assert "TODO = None " in src and "LIMIT_PAGES = 0 " in src
src = src.replace("TODO = None ", "TODO = " + json.dumps(todo) + " ", 1)
with tempfile.TemporaryDirectory() as d:
    (Path(d) / "ocr_kernel.py").write_text(src)
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi(); api.authenticate()
    meta = (HERE / "kernel-metadata.json").read_text().replace("KAGGLE_USERNAME", api.get_config_value("username"))
    (Path(d) / "kernel-metadata.json").write_text(meta)
    subprocess.run(["kaggle", "kernels", "push", "-p", d, "--accelerator", "NvidiaTeslaT4"], check=True)
