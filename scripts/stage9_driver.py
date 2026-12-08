"""Stage 9 driver: fetch each participant folder, then run the sealed runner, one gzip receipt per expensive call."""
import json
import os
import sys
import time

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
RUN = sys.argv[1] if len(sys.argv) > 1 else "main"
FOLDERS = [str(i) for i in range(1, 15)]


def log(progress, rec):
    rec["t"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    integrity.append_progress(progress, rec)
    print(json.dumps(rec), flush=True)


def main():
    broken = integrity.check_seal(PKG)
    if broken:
        raise SystemExit("seal broken: " + "; ".join(broken))
    rdir = os.path.join(PKG, "results", RUN)
    os.makedirs(os.path.join(rdir, "receipts"), exist_ok=True)
    progress = os.path.join(rdir, "driver-progress.jsonl")
    for f in FOLDERS:
        for attempt in range(1, 4):
            rp = os.path.join(rdir, "receipts", f"fetch-{f}-try{attempt}.json.gz")
            rec = integrity.run_with_receipt([sys.executable, "fetch_members.py", f"shoes_faces_data/{f}/"], rp,
                                             cwd=os.path.join(PKG, "scripts"), timeout=1800)
            log(progress, {"step": "fetch", "folder": f, "attempt": attempt, "rc": rec["returncode"],
                           "seconds": rec["seconds"], "stdout": rec["stdout"].strip()[-200:]})
            if rec["returncode"] == 0:
                break
        else:
            log(progress, {"step": "fetch", "folder": f, "status": "failed after 3 attempts"})
            return 2
    rp = os.path.join(rdir, "receipts", "run_experiment.json.gz")
    rec = integrity.run_with_receipt([PY, os.path.join(PKG, "src", "run_experiment.py"), "--name", RUN], rp,
                                     cwd=PKG, timeout=6 * 3600)
    log(progress, {"step": "run_experiment", "rc": rec["returncode"], "seconds": rec["seconds"],
                   "stderr_tail": rec["stderr"].strip()[-500:]})
    return rec["returncode"] if rec["returncode"] is not None else 3


if __name__ == "__main__":
    sys.exit(main())
