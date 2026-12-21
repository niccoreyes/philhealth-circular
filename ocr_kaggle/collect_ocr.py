"""Save OCR results locally while a Kaggle OCR run is still going.

The Kaggle job prints each finished PDF's .md + .json (gzipped, base64) into its live log as
"@@OCR@@ <i> <n> <chunk> <relative/path.pdf>" lines. This script stays connected to that live
log, rebuilds every file whose chunks have all arrived, and writes it to ocr_output/<same path>.
Already-saved files are skipped, so reconnecting (which replays the log from the start) is safe.

Usage: python ocr_kaggle/collect_ocr.py philhealth-ocr-full [target_folder]
Exits when the Kaggle run has finished (complete / error / cancelled).
"""
import base64, io, json, sys, tarfile, threading, time
from pathlib import Path

from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import (
    ApiGetKernelSessionLogsStreamRequest, ApiGetKernelSessionStatusRequest)

USER = None  # Kaggle username, read from your local Kaggle login (kaggle.json / access token)
SLUG = sys.argv[1] if len(sys.argv) > 1 else "philhealth-ocr-full"
ROOT = Path(__file__).resolve().parent.parent
DEST = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT / "ocr_output"   # optional target folder
LEDGER = DEST / "_received.jsonl"
DEST.mkdir(exist_ok=True)

received = set()
if LEDGER.exists():
    for line in LEDGER.read_text().splitlines():
        if line.strip():
            received.add(json.loads(line)["path"])
pending = {}  # rel -> {i: chunk}
counts = {"new": 0}


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def handle_line(line):
    if not line.startswith("@@OCR@@ "):
        return
    try:
        _, i, n, chunk, rel = line.rstrip("\n").split(" ", 4)
        i, n = int(i), int(n)
    except ValueError:
        return
    if rel in received:
        return
    parts = pending.setdefault(rel, {})
    parts[i] = chunk
    if len(parts) < n:
        return
    data = base64.b64decode("".join(parts[k] for k in range(n)))
    del pending[rel]
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as t:
        for m in t.getmembers():
            if not m.isfile() or m.name.startswith("/") or ".." in Path(m.name).parts:
                continue  # only plain files inside ocr_output
            out = DEST / m.name
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(t.extractfile(m).read())
    received.add(rel)
    with open(LEDGER, "a") as f:
        f.write(json.dumps({"path": rel, "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "run": SLUG}) + "\n")
    counts["new"] += 1
    if counts["new"] % 10 == 0:
        log(f"saved {counts['new']} new files this session, {len(received)} total")


def status(client):
    r = ApiGetKernelSessionStatusRequest()
    r.user_name, r.kernel_slug = USER, SLUG
    return str(client.kernels.kernels_api_client.get_kernel_session_status(r).status)


def follow(client):
    """Read the live log until the stream closes. Returns normally on close or error."""
    req = ApiGetKernelSessionLogsStreamRequest()
    req.user_name, req.kernel_slug, req.wait_for_logs_url_seconds = USER, SLUG, 30
    resp = client.kernels.kernels_api_client.get_kernel_session_logs_stream(req)
    resp.encoding = "utf-8"
    carry = {}
    for raw in resp.iter_lines(decode_unicode=True):
        if not raw or not raw.startswith("data:"):
            continue
        try:
            ev = json.loads(raw[5:])
        except ValueError:
            continue
        stream = ev.get("stream_name", "stdout")
        text = carry.get(stream, "") + ev.get("data", "")
        lines = text.split("\n")
        carry[stream] = lines.pop()
        for line in lines:
            handle_line(line)


def main():
    api = KaggleApi()
    api.authenticate()
    global USER
    USER = api.get_config_value("username")
    log(f"collector for {SLUG}: {len(received)} files already saved in {DEST}")
    while True:
        with api.build_kaggle_client() as client:
            try:
                follow(client)
            except Exception as e:
                log(f"stream dropped: {e!r}"[:200])
            st = status(client)
        if any(k in st for k in ("COMPLETE", "ERROR", "CANCEL")):
            # one last full read so nothing printed just before the end is missed
            with api.build_kaggle_client() as client:
                try:
                    follow(client)
                except Exception:
                    pass
            log(f"run finished ({st}); {len(received)} files saved, {len(pending)} incomplete")
            return
        time.sleep(20)


if __name__ == "__main__":
    main()
