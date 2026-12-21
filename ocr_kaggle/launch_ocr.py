"""Push the OCR job to Kaggle for every PDF not yet saved in ocr_output/.

Reads ocr_output/_received.jsonl (written by collect_ocr.py), puts the remaining PDF paths into the
job's TODO list, and pushes it as a new version of the Kaggle kernel. Safe to run again after a run
dies: it always continues from what is already saved locally.

Usage: python ocr_kaggle/launch_ocr.py [--dry-run]
"""
import csv, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "ocr_kaggle"
LEDGER = ROOT / "ocr_output" / "_received.jsonl"

done = set()
if LEDGER.exists():
    done = {json.loads(l)["path"] for l in LEDGER.read_text().splitlines() if l.strip()}
rows = list(csv.DictReader(open(ROOT / "ocr_list.csv")))
todo = [r["path"] for r in rows if r["path"] not in done]
pages = sum(int(r["pages"]) for r in rows if r["path"] not in done)
print(f"{len(done)} PDFs already saved, {len(todo)} to do ({pages} pages)")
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
