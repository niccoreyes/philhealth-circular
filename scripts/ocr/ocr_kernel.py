# PhilHealth circulars OCR on Kaggle (GPU T4 x2, 4 CPUs, 32 GB RAM) with PaddleOCR-VL 1.8 + vLLM.
# launch_ocr.py fills TODO before each push. For <dir>/<name>.pdf it writes <dir>/<name>.paddleocr.md,
# <dir>/<name>.paddleocr.json and picture crops in <dir>/<name>.paddleocr-img/ (same names as in the repo).
#
# Memory plan (32 GB RAM):
#   2 vLLM servers, 1 API process each, multimodal cache OFF   ~6 GB (GPU: 60% each = 8.7 GB; model 1.8 + profiling peak 5.5 + KV cache ~1.4)
#   4 OCR workers (Paddle + layout model)                     ~8 GB
#   pages in flight: <= 16-page chunks per worker (~6 MB/page) ~2 GB
#   headroom for OS / spikes                                   >12 GB, guarded by MEM_MIN_AVAIL_MB
# --- settings ---
LIMIT_PAGES = 0          # >0: test mode, stop after about this many pages
TIME_BUDGET_H = 11.0     # stop taking new PDFs after this many hours
HARD_STOP_H = 11.5       # abandon PDFs still running (they are redone next run) and pack up
WORKERS_PER_GPU = 2      # OCR pipelines feeding each vLLM server
CHUNK_PAGES = 16         # big PDFs are OCR'd this many pages at a time
TODO = None              # list of relative PDF paths to process; None = all
PAGE_TIMEOUT_S = 600     # minimum silence before a worker counts as stuck
SEC_PER_PAGE_LIMIT = 60  # ...or this many seconds per page of the current chunk, whichever is longer
INIT_TIMEOUT_S = 900     # same, for model loading
MEM_MIN_AVAIL_MB = 4000  # below this, the biggest worker is restarted before the system runs out
MAX_ATTEMPTS = 2         # a PDF that kills/stalls a worker this often is skipped for this run
STATS_EVERY_S = 60
# Per-file reading settings, chosen by a "__v<TAG>.pdf" filename suffix (used by the retry pass).
VARIANTS = {
    "A": {"use_ocr_for_image_block": True, "repetition_penalty": 1.05},
    "B": {"use_ocr_for_image_block": True, "repetition_penalty": 1.2},
    "C": {"use_layout_detection": False, "prompt_label": "ocr", "repetition_penalty": 1.1},
}
# --- end settings ---

import base64, glob, hashlib, io, json, os, shutil, signal, subprocess, sys, tarfile, time, urllib.request
from pathlib import Path

START = float(os.environ.get("OCR_START", time.time()))
os.environ["OCR_START"] = str(START)
WORK = Path("/kaggle/working")
OUT = WORK / "out"
STATE = WORK / "state"            # claims, attempts, chunk cache, heartbeats
TMP = Path("/kaggle/tmp/chunks")  # split PDFs
VPY = "/kaggle/tmp/venv/bin/python"        # paddle + paddleocr
SPY = "/kaggle/tmp/vllmenv/bin/python"     # vLLM server (own torch)
MODEL = "PaddleOCR-VL-1.8-0.9B"
VLLM_YAML = """dtype: half
gpu-memory-utilization: 0.6
max-num-seqs: 64
attention-backend: TRITON_ATTN
mm-processor-cache-gb: 0
api-server-count: 1
"""
# T4 notes: FlashInfer can't JIT here (no libcuda.so), so Triton attention. The multimodal cache
# defaults to 4 GB x (api servers + 1) per server = 40 GB for two servers; pages are never
# repeated, so it is turned off.


def sh(cmd, check=True):
    print("+", cmd, flush=True)
    return subprocess.run(cmd, shell=True, check=check).returncode


def elapsed_h():
    return (time.time() - START) / 3600


def key(rel):
    return hashlib.md5(rel.encode()).hexdigest()[:16]


def server_up(port):
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/models", timeout=5)
        return True
    except Exception:
        return False


# ---------------------------------------------------------------- results

def out_path(rel, ext):
    """<name>.pdf -> <name>.paddleocr<ext> (ext: ".md", ".json" or "-img")."""
    return OUT / (rel[:-4] + ".paddleocr" + ext)


def page_result(rel, i, r):
    """One page result -> (markdown, json); image crops saved now so nothing big is kept."""
    dest = out_path(rel, ".md")
    img_dir_name = Path(rel[:-4]).name + ".paddleocr-img"
    img_dir = dest.parent / img_dir_name
    md = r.markdown
    text = md.get("markdown_texts", "") if isinstance(md, dict) else str(md)
    imgs = md.get("markdown_images", {}) if isinstance(md, dict) else {}
    for name, im in (imgs or {}).items():
        new = f"p{i}_{Path(name).name}"
        try:
            img_dir.mkdir(parents=True, exist_ok=True)
            im.save(img_dir / new)
            text = text.replace(name, f"{img_dir_name}/{new}")
        except Exception:
            pass
    j = r.json
    j = j.get("res", j) if isinstance(j, dict) else j
    if isinstance(j, dict):
        j.pop("input_path", None)
        j["page_index"] = i - 1          # index within the whole PDF, not the chunk
    j = json.loads(json.dumps(j, ensure_ascii=False, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    return f"<!-- page {i} -->\n{text.strip()}\n", {"page": i, "result": j}


def save_result(rel, parts, pages_json):
    dest = out_path(rel, ".md")
    dest.parent.mkdir(parents=True, exist_ok=True)
    out_path(rel, ".json").write_text(json.dumps(
        {"source": rel, "engine": "PaddleOCR-VL-1.8",
         "coords": "pixels of the page image the model saw; scale by PDF page size / (width,height)",
         "pages": pages_json}, ensure_ascii=False))
    dest.write_text("\n".join(parts))
    return len(parts)


def emit(rel):
    """Send this PDF's .md + .json through the live log; collect_ocr.py saves it locally."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as t:
        for ext in (".md", ".json"):
            t.add(out_path(rel, ext), arcname=rel[:-4] + ".paddleocr" + ext)
    b = base64.b64encode(buf.getvalue()).decode()
    size = 3000                      # lines stay under 4 KB so parallel workers' lines never interleave
    parts = [b[i:i + size] for i in range(0, len(b), size)] or [""]
    for i, c in enumerate(parts):
        os.write(1, f"@@OCR@@ {i} {len(parts)} {c} {rel}\n".encode())


# ---------------------------------------------------------------- shared state (files, so restarts are safe)

def beat(gpu, slot, what, pages=0):
    (STATE / f"hb_{gpu}_{slot}.json").write_text(json.dumps({"t": time.time(), "what": what, "pages": pages}))


def attempts(rel):
    f = STATE / "attempts" / key(rel)
    return int(f.read_text()) if f.exists() else 0


def add_attempt(rel):
    f = STATE / "attempts" / key(rel)
    f.write_text(str(attempts(rel) + 1))


def claim(rel):
    try:
        os.close(os.open(STATE / "claims" / key(rel), os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        return True
    except FileExistsError:
        return False


def release(rel):
    (STATE / "claims" / key(rel)).unlink(missing_ok=True)


# ---------------------------------------------------------------- worker

def split_pdf(src, rel):
    """Split into CHUNK_PAGES-page PDFs (no rendering, just page copies). Returns [(first_page, path)]."""
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(src)
    n = len(doc)
    if n <= CHUNK_PAGES:
        doc.close()
        return n, [(1, src)]
    out = []
    d = TMP / key(rel)
    d.mkdir(parents=True, exist_ok=True)
    for a in range(0, n, CHUNK_PAGES):
        p = d / f"c{a // CHUNK_PAGES:03d}.pdf"
        if not p.exists():
            new = pdfium.PdfDocument.new()
            new.import_pages(doc, list(range(a, min(a + CHUNK_PAGES, n))))
            new.save(str(p))
            new.close()
        out.append((a + 1, str(p)))
    doc.close()
    return n, out


def predict_kwargs(rel):
    """Reading settings for this file: VARIANTS[tag] for "...__v<tag>.pdf", else library defaults."""
    stem = Path(rel).stem
    if "__v" in stem:
        return dict(VARIANTS.get(stem.rsplit("__v", 1)[1], {}))
    return {}


def run_one(pipe, gpu, slot, rel, src):
    t0 = time.time()
    cache = STATE / "chunks" / key(rel)          # finished chunks survive a worker restart
    cache.mkdir(parents=True, exist_ok=True)
    try:
        npg, chunks = split_pdf(src, rel)
        parts, pages_json = [], []
        for first, path in chunks:
            if elapsed_h() > HARD_STOP_H:
                return dict(path=rel, status="stopped: time budget", gpu=gpu)
            cf = cache / f"{first:05d}.json"
            if cf.exists():
                got = json.loads(cf.read_text())
            else:
                beat(gpu, slot, rel, min(CHUNK_PAGES, npg))
                got = []
                for i, r in enumerate(pipe.predict(path, **predict_kwargs(rel)), first):
                    got.append(page_result(rel, i, r))
                    del r
                    beat(gpu, slot, rel, min(CHUNK_PAGES, npg))
                cf.write_text(json.dumps(got, ensure_ascii=False))
            for t, j in got:
                if isinstance(j.get("result"), dict):
                    j["result"]["page_count"] = npg
                parts.append(t); pages_json.append(j)
        n = save_result(rel, parts, pages_json)
        emit(rel)
        shutil.rmtree(cache, ignore_errors=True)
        shutil.rmtree(TMP / key(rel), ignore_errors=True)
        return dict(path=rel, pages=n, seconds=round(time.time() - t0, 1), status="ok", gpu=gpu)
    except Exception as e:
        return dict(path=rel, status=f"error: {e!r}"[:500], seconds=round(time.time() - t0, 1), gpu=gpu)


def wait_server(gpu, max_s=1200):
    t0 = time.time()
    while time.time() - t0 < max_s and not server_up(8110 + gpu):
        time.sleep(15)


def worker(gpu, slot, use_server):
    os.environ["CUDA_VISIBLE_DEVICES"] = str(gpu)
    beat(gpu, slot, "init")
    from paddleocr import PaddleOCRVL
    import paddlex.inference.pipelines.paddleocr_vl.pipeline as vlp
    vlp.MAX_NUM_VLM_BATCHES_IN_FLIGHT = 4   # default 16 batches x 8 pages in flight per worker
    if use_server:
        pipe = PaddleOCRVL(vl_rec_backend="vllm-server", vl_rec_server_url=f"http://127.0.0.1:{8110 + gpu}/v1")
    else:
        pipe = PaddleOCRVL()
    files = json.load(open(WORK / "files.json"))
    log = open(WORK / f"log_gpu{gpu}_{slot}.jsonl", "a")
    mine = STATE / f"current_{gpu}_{slot}"
    pages_done = 0
    # resume the PDF this slot was on before a restart, then take unclaimed ones in order
    order = []
    if mine.exists() and mine.read_text():
        order.append(mine.read_text())
    order += [r for r, _ in files]
    src_of = dict(files)
    for rel in order:
        if elapsed_h() > TIME_BUDGET_H or (LIMIT_PAGES and pages_done >= LIMIT_PAGES // (2 * WORKERS_PER_GPU)):
            break
        if out_path(rel, ".md").exists():
            continue
        resumed = mine.exists() and mine.read_text() == rel
        if not resumed and not claim(rel):
            continue
        if attempts(rel) >= MAX_ATTEMPTS:
            print(gpu, slot, {"path": rel, "status": "skipped after repeated failures"}, flush=True)
            mine.write_text("")
            continue
        mine.write_text(rel)
        add_attempt(rel)
        for attempt in (1, 2):
            rec = run_one(pipe, gpu, slot, rel, src_of[rel])
            if rec["status"] == "ok" or "Connection" not in rec["status"] or attempt == 2:
                break
            wait_server(gpu)
        mine.write_text("")
        if rec["status"] == "ok":
            pages_done += rec["pages"]
        log.write(json.dumps(rec) + "\n"); log.flush()
        print(gpu, slot, rec, flush=True)
    beat(gpu, slot, "done")


# ---------------------------------------------------------------- supervisor

def start_server(g):
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(g))
    return subprocess.Popen(
        f"/kaggle/tmp/vllmenv/bin/paddleocr genai_server --model_name {MODEL} --backend vllm "
        f"--host 127.0.0.1 --port {8110 + g} --backend_config /kaggle/tmp/vllm.yaml "
        f">> {WORK}/vllm_gpu{g}.log 2>&1", shell=True, env=env, start_new_session=True)


def mem_avail_mb():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) // 1024
    return 0


def rss_mb(pid):
    try:
        for line in open(f"/proc/{pid}/status"):
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) // 1024
    except Exception:
        pass
    return 0


def kill_tree(p):
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except Exception:
        p.kill()
    p.wait()


def fix_opencv(py, keep):
    """vLLM needs opencv-python-headless, paddlex pins opencv-contrib-python; both write the same cv2/
    folder and parallel installs leave a random mix that sometimes fails to import. Keep one."""
    import json as _j
    out = subprocess.run(f"uv pip list --python {py} --format json", shell=True, capture_output=True, text=True).stdout
    pkgs = {p["name"].lower(): p["version"] for p in _j.loads(out or "[]") if "opencv" in p["name"].lower()}
    print(f"opencv packages in {py}: {pkgs}", flush=True)
    if keep not in pkgs:
        return subprocess.run(f'{py} -c "import cv2"', shell=True).returncode == 0
    others = [n for n in pkgs if n != keep]
    if others:
        sh(f"uv pip uninstall -q --python {py} {' '.join(others)}", check=False)
    sh(f"uv pip install -q --python {py} --reinstall --no-deps {keep}=={pkgs[keep]}", check=False)
    return subprocess.run(f'{py} -c "import cv2; print(\'cv2 ok\', cv2.__version__)"', shell=True).returncode == 0


def main():
    for d in ("claims", "attempts", "chunks"):
        (STATE / d).mkdir(parents=True, exist_ok=True)
    subprocess.run("nvidia-smi --query-gpu=name,memory.total --format=csv; free -m; nproc; df -h /kaggle/working /kaggle/tmp", shell=True)
    sh("pip install -q uv")
    # Separate envs: Kaggle's torch, Paddle, and vLLM's torch must not share one env.
    sh("uv venv -q /kaggle/tmp/venv --python 3.12")
    sh(f"uv pip install -q --python {VPY} paddlepaddle-gpu==3.3.1 "
       "--extra-index-url https://www.paddlepaddle.org.cn/packages/stable/cu126/")
    sh(f'uv pip install -q --python {VPY} "paddleocr[doc-parser]" pypdfium2')
    sh(f'{VPY} -c "import paddle; print(paddle.__version__, paddle.version.cuda())"')
    if not fix_opencv(VPY, "opencv-contrib-python"):
        print("ABORT: OpenCV broken in the OCR environment", flush=True)
        return

    use_server = False
    servers = []
    sh("uv venv -q /kaggle/tmp/vllmenv --python 3.12")
    if sh(f'uv pip install -q --python {SPY} "paddleocr" "paddlex[genai-vllm-server]"', check=False) == 0 \
            and fix_opencv(SPY, "opencv-python-headless") \
            and sh(f'{SPY} -c "import cv2, vllm, paddleocr; print(\'vllm env ok\', vllm.__version__)"', check=False) == 0:
        sh("mkdir -p /kaggle/tmp/cudalib && ln -sf $(ldconfig -p | grep -m1 'libcuda.so.1 ' | awk '{print $NF}') /kaggle/tmp/cudalib/libcuda.so", check=False)
        os.environ["LIBRARY_PATH"] = "/kaggle/tmp/cudalib:" + os.environ.get("LIBRARY_PATH", "")
        Path("/kaggle/tmp/vllm.yaml").write_text(VLLM_YAML)
        servers = [start_server(g) for g in (0, 1)]
        t0 = time.time()
        while time.time() - t0 < 1200:
            if all(server_up(8110 + g) for g in (0, 1)):
                use_server = True
                break
            if any(s.poll() is not None for s in servers):
                break
            time.sleep(10)
        print(f"vLLM servers up: {use_server} after {round(time.time() - t0)}s", flush=True)
        sh(f"grep -hE 'non-default args|mm_processor_cache|api_server_count' {WORK}/vllm_gpu0.log | head -3 | cut -c1-400", check=False)
        if not use_server:
            sh(f"grep -nE 'Error|ERROR|Traceback' {WORK}/vllm_gpu0.log | head -40; tail -60 {WORK}/vllm_gpu0.log", check=False)
            for s in servers:
                kill_tree(s)
            # the local (non-server) engine is ~10x slower: stop instead of burning the GPU budget on it
            print("ABORT: vLLM servers did not start; not falling back to the slow engine", flush=True)
            return

    import re as _re
    pdfs = sorted(glob.glob("/kaggle/input/**/*.pdf", recursive=True))
    def rel(p):
        # path from the year folder on (".../pdfs/2024/..." or ".../<dataset>/2024/...")
        parts = Path(p).parts
        i = next(k for k, x in enumerate(parts) if _re.fullmatch(r"(19|20)\d\d", x))
        return "/".join(parts[i:])
    files = [(rel(p), p) for p in pdfs]
    if TODO is not None:
        want = set(TODO)
        files = [f for f in files if f[0] in want]
    files.sort(key=lambda f: -os.path.getsize(f[1]))   # big first: the end of the run is then short
    print(f"{len(pdfs)} PDFs found, to process: {len(files)}, server={use_server}", flush=True)
    json.dump(files, open(WORK / "files.json", "w"))

    per_gpu = WORKERS_PER_GPU if use_server else 1
    slots = [(g, s) for s in range(per_gpu) for g in (0, 1)]

    def launch(k):
        g, s = slots[k]
        beat(g, s, "init")
        return subprocess.Popen([VPY, __file__, "--worker", str(g), str(s), "1" if use_server else "0"],
                                start_new_session=True)

    def restart(k, why):
        g, s = slots[k]
        kill_tree(procs[k])
        try:
            what = json.loads((STATE / f"hb_{g}_{s}.json").read_text())["what"]
        except Exception:
            what = "?"
        print(f"supervisor: restarting worker {g}/{s} ({why}) on {what}", flush=True)
        restarts[k] += 1
        if elapsed_h() < TIME_BUDGET_H and restarts[k] <= 20:
            procs[k] = launch(k)     # it resumes its PDF from the chunk cache unless attempts are used up
        else:
            del procs[k]

    procs = {k: launch(k) for k in range(len(slots))}
    restarts = {k: 0 for k in procs}
    last_stats = 0
    mem_cooldown = 0
    while procs:
        time.sleep(10)
        avail = mem_avail_mb()
        if time.time() - last_stats > STATS_EVERY_S:
            last_stats = time.time()
            gpu = subprocess.run("nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader",
                                 shell=True, capture_output=True, text=True).stdout.strip().replace("\n", " | ")
            w = {f"{slots[k][0]}/{slots[k][1]}": rss_mb(p.pid) for k, p in procs.items()}
            sv = [rss_mb(s.pid) for s in servers]
            done = len(list(OUT.rglob("*.paddleocr.md"))) if OUT.exists() else 0
            print(f"stats: t={elapsed_h():.2f}h done={done} ram_avail={avail}MB workers_rss={w} "
                  f"gpu=[{gpu}] load={os.getloadavg()[0]:.1f}", flush=True)
        if use_server:   # restart a crashed vLLM server; its workers wait (wait_server) and retry
            for g in (0, 1):
                if servers[g].poll() is not None:
                    print(f"server {g} exited ({servers[g].returncode}); restarting", flush=True)
                    kill_tree(servers[g])
                    servers[g] = start_server(g)
        for k, p in list(procs.items()):
            if p.poll() is not None:
                del procs[k]
        if avail and avail < MEM_MIN_AVAIL_MB and procs and time.time() > mem_cooldown:
            k = max(procs, key=lambda k: rss_mb(procs[k].pid))
            restart(k, f"low memory: {avail} MB available")
            mem_cooldown = time.time() + 90
            continue
        for k, p in list(procs.items()):
            g, s = slots[k]
            try:
                hb = json.loads((STATE / f"hb_{g}_{s}.json").read_text())
            except Exception:
                continue
            if hb["what"] == "done":
                continue
            limit = INIT_TIMEOUT_S if hb["what"] == "init" else max(PAGE_TIMEOUT_S, SEC_PER_PAGE_LIMIT * hb.get("pages", 0))
            if time.time() - hb["t"] > limit:
                restart(k, f"silent {round(time.time() - hb['t'])}s")
    for s in servers:
        kill_tree(s)
    sh(f"cd {WORK} && (cat log_gpu*.jsonl > ocr_log.jsonl || true) && mkdir -p out "
       "&& tar czf ocr_out.tgz out ocr_log.jsonl && rm -rf out files.json state", check=False)
    print("total seconds", round(time.time() - START), flush=True)


if __name__ == "__main__":
    if "--worker" in sys.argv:
        i = sys.argv.index("--worker")
        g, s, srv = (int(x) for x in sys.argv[i + 1:i + 4])
        worker(g, s, bool(srv))
    else:
        main()
