"""Sealed runner: held-out comparison of WI, MT, RE and CE on the shoe gaze images. Refuses to run on a broken seal or overwrite results."""
import argparse
import collections
import glob
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

from gaze_attr import crop_image, f_measure, gaze_map, predict_arm, recall  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SHOE_ATTRS = {"Is this shoe feminine?": "feminine", "Is this shoe formal?": "formal", "Is this shoe open?": "open",
              "Is this shoe pointy?": "pointy", "Is this shoe sporty?": "sporty"}
ARMS = ("WI", "MT", "RE", "CE")


def load(raw_dir):
    import matio
    by = collections.defaultdict(lambda: {"answers": [], "maps": [], "gray": None})
    for f in sorted(glob.glob(os.path.join(raw_dir, "*.mat"))):
        p = matio.load_from_mat(f)["data"].properties
        att = SHOE_ATTRS.get(str(p["att"][0]))
        ans = int(p["answer"][0][0])
        if att is None or ans not in (0, 1):
            continue
        d = by[(att, str(p["im_name"][0]))]
        d["answers"].append(ans)
        d["maps"].append(gaze_map(p["gx"], p["gy"], p["valid"]))
        if d["gray"] is None:
            d["gray"] = crop_image(np.asarray(p["image"], float)).mean(axis=2) / 255.0
    data = collections.defaultdict(list)
    for (att, name), d in sorted(by.items()):
        yes, n = sum(d["answers"]), len(d["answers"])
        if 2 * yes == n:
            continue
        y = int(2 * yes > n)
        data[att].append({"name": name, "y": y, "gray": d["gray"], "maps": d["maps"] if y == 1 else []})
    return data


def evaluate(items, repeats, folds, seed0):
    from sklearn.model_selection import StratifiedKFold
    y = np.array([d["y"] for d in items])
    out = {a: {"f": [], "recall": [], "predictions": []} for a in ARMS}
    for r in range(repeats):
        preds = {a: np.zeros(len(items), int) for a in ARMS}
        for tr, te in StratifiedKFold(folds, shuffle=True, random_state=seed0 + r).split(np.zeros(len(y)), y):
            for a in ARMS:
                preds[a][te] = predict_arm(a, [items[i] for i in tr], [items[i] for i in te], seed0 + r)
        for a in ARMS:
            out[a]["f"].append(f_measure(y, preds[a]))
            out[a]["recall"].append(recall(y, preds[a]))
            out[a]["predictions"].append(preds[a].tolist())
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--raw", default=os.path.join(PKG, "private", "data", "raw"))
    ap.add_argument("--repeats", type=int, default=10)
    ap.add_argument("--folds", type=int, default=5)
    ap.add_argument("--seed", type=int, default=229)
    ap.add_argument("--pkg", default=PKG)
    a = ap.parse_args(argv)
    if not os.path.exists(os.path.join(a.pkg, "results", "freeze.json")):
        raise SystemExit("no seal: results/freeze.json missing")
    broken = integrity.check_seal(a.pkg)
    if broken:
        raise SystemExit("seal broken: " + "; ".join(broken))
    out_path = os.path.join(a.pkg, "results", a.name, "results.json")
    if os.path.exists(out_path):
        raise SystemExit(f"refusing to overwrite {out_path}")
    progress = os.path.join(a.pkg, "results", a.name, "progress.jsonl")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    data = load(a.raw)
    res = {"started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "args": vars(a), "attributes": {}}
    for att, items in sorted(data.items()):
        n_pos = sum(d["y"] for d in items)
        if n_pos < a.folds or len(items) - n_pos < a.folds:
            res["attributes"][att] = {"n": len(items), "n_pos": n_pos, "skipped": "too few of one class"}
            continue
        res["attributes"][att] = {"n": len(items), "n_pos": n_pos, "images": [d["name"] for d in items],
                                  "labels": [d["y"] for d in items], **evaluate(items, a.repeats, a.folds, a.seed)}
        integrity.append_progress(progress, {"attribute": att, "done": time.time()})
    res["finished"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    with integrity.open_new(out_path) as f:
        json.dump(res, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
