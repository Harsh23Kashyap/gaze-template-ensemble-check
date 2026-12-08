"""Compares the clean rerun (results/rerun) with the first run (results/main) by PROTOCOL.md, Rerun tolerance:
identical predictions expected, mean F drift up to 0.01 per arm allowed. Writes results/rerun.json once."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

ARMS = ("WI", "MT", "RE", "CE")
EXACT = ("n", "n_pos", "images", "labels")
F_TOL = 0.01


def load(rel):
    path = os.path.join(PKG, rel)
    with open(path, "rb") as f:
        raw = f.read()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def main():
    first, h1 = load("results/main/results.json")
    second, h2 = load("results/rerun/results.json")
    diffs, compared, exact_pred = [], [], True
    a1, a2 = first["attributes"], second["attributes"]
    if sorted(a1) != sorted(a2):
        diffs.append({"field": "attributes", "first": sorted(a1), "rerun": sorted(a2)})
    for att in sorted(set(a1) & set(a2)):
        for k in EXACT:
            compared.append(f"attributes.{att}.{k}")
            if a1[att].get(k) != a2[att].get(k):
                diffs.append({"field": f"attributes.{att}.{k}", "rule": "exact"})
        for arm in ARMS:
            for k in ("predictions", "f", "recall"):
                compared.append(f"attributes.{att}.{arm}.{k}")
                if a1[att][arm][k] != a2[att][arm][k]:
                    exact_pred &= k != "predictions"
                    gap = abs(sum(a1[att][arm]["f"]) - sum(a2[att][arm]["f"])) / len(a1[att][arm]["f"])
                    if k == "f" and gap <= F_TOL:
                        continue
                    diffs.append({"field": f"attributes.{att}.{arm}.{k}", "rule": "exact" if k != "f" else f"mean F within {F_TOL}",
                                  "mean_f_gap": gap})
    rec = {"label": "clean rerun",
           "environment": "same locked environment (environment/.venv from uv.lock, Python 3.12.13), no new build; "
                          "python -B with PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty folder so no "
                          "existing bytecode is read, PYTHONNOUSERSITE=1; new run directory results/rerun",
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
                        "PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/tmp/s229-empty-pycache PYTHONNOUSERSITE=1 "
                        "environment/.venv/bin/python -B src/run_experiment.py --name rerun",
                        "environment/.venv/bin/python -B validate/compare_rerun.py"],
           "inputs": {"results/main/results.json": h1, "results/rerun/results.json": h2},
           "arms_rerun": list(ARMS), "attributes_rerun": sorted(a2),
           "compared": compared, "excluded_fields": ["started", "finished", "args.name"],
           "tolerances": {"predictions, labels, images, n, n_pos, recall": "exact", "f": f"mean over 10 repeats within {F_TOL} per arm"},
           "predictions_identical": exact_pred, "matched": not diffs, "differences": diffs}
    with integrity.open_new(os.path.join(PKG, "results", "rerun.json")) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "predictions_identical": exact_pred, "differences": diffs[:10]}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
