"""Separate validator for results/main: recomputes labels from the raw .mat answers, F and recall from saved
predictions, the primary endpoint, discordant pairs and the paired bootstrap, and rejects planted corruptions.
Written from PROTOCOL.md and the paper's F-measure definition; imports no producer module."""
import collections
import copy
import glob
import hashlib
import json
import os
import sys

import numpy as np

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

QUESTIONS = {"Is this shoe feminine?": "feminine", "Is this shoe formal?": "formal", "Is this shoe open?": "open",
             "Is this shoe pointy?": "pointy", "Is this shoe sporty?": "sporty"}
ARMS = ("WI", "MT", "RE", "CE")
REPEATS, FOLDS, SEED0 = 10, 5, 229
TOL = 1e-9


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def raw_labels(raw_dir):
    import matio
    votes = collections.defaultdict(list)
    n_files = 0
    for path in sorted(glob.glob(os.path.join(raw_dir, "*.mat"))):
        n_files += 1
        props = matio.load_from_mat(path)["data"].properties
        att = QUESTIONS.get(str(props["att"][0]))
        answer = int(props["answer"][0][0])
        if att is not None and answer in (0, 1):
            votes[(att, str(props["im_name"][0]))].append(answer)
    labels = collections.defaultdict(dict)
    for (att, name), v in votes.items():
        if 2 * sum(v) != len(v):
            labels[att][name] = int(2 * sum(v) > len(v))
    return n_files, {a: dict(sorted(d.items())) for a, d in labels.items()}


def f_score(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    tp = float((y * p).sum())
    denom = float(y.sum() + p.sum())
    return 0.0 if tp == 0 else 2 * tp / denom


def recall_score(y, p):
    y, p = np.asarray(y), np.asarray(p)
    return 0.0 if y.sum() == 0 else float(((y == 1) & (p == 1)).sum()) / float(y.sum())


def check_results(res, labels, primary):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    atts = res.get("attributes", {})
    add("attribute set equals the 5 shoe attributes", set(atts) == set(QUESTIONS.values()), str(sorted(atts)))
    for att, rec in sorted(atts.items()):
        truth = labels.get(att, {})
        names = rec.get("images", [])
        add(f"{att}: image list equals raw non-tied images in sorted order", names == list(truth), f"{len(names)} vs {len(truth)}")
        add(f"{att}: no duplicate images", len(set(names)) == len(names))
        add(f"{att}: labels equal raw majority", rec.get("labels") == [truth.get(n) for n in names])
        add(f"{att}: n and n_pos recomputed", rec.get("n") == len(truth) and rec.get("n_pos") == sum(truth.values()),
            f"n {rec.get('n')} vs {len(truth)}, n_pos {rec.get('n_pos')} vs {sum(truth.values())}")
        y = np.array(rec.get("labels", []))
        for arm in ARMS:
            a = rec.get(arm, {})
            preds = a.get("predictions", [])
            shape_ok = len(preds) == REPEATS and all(len(p) == len(y) and set(p) <= {0, 1} for p in preds)
            add(f"{att} {arm}: {REPEATS} binary prediction vectors of length n", shape_ok)
            if not shape_ok:
                continue
            f_re = [f_score(y, p) for p in preds]
            r_re = [recall_score(y, p) for p in preds]
            add(f"{att} {arm}: stored F equals recomputed F per repeat",
                len(a.get("f", [])) == REPEATS and max(abs(u - v) for u, v in zip(a["f"], f_re)) < TOL)
            add(f"{att} {arm}: stored recall equals recomputed recall per repeat",
                len(a.get("recall", [])) == REPEATS and max(abs(u - v) for u, v in zip(a["recall"], r_re)) < TOL)

    recomputed = {}
    p = atts.get("pointy", {})
    try:
        y = np.array(p["labels"])
        pr = {arm: np.array(p[arm]["predictions"]) for arm in ARMS}
        mean_f = {arm: float(np.mean([f_score(y, v) for v in pr[arm]])) for arm in ARMS}
        mean_r = {arm: float(np.mean([recall_score(y, v) for v in pr[arm]])) for arm in ARMS}
        per_rep = [int((pr["MT"][r] != pr["CE"][r]).sum()) for r in range(REPEATS)]
        avg = {arm: pr[arm].mean(axis=0) for arm in ARMS}
        disc_avg = int(((avg["MT"] >= 0.5) != (avg["CE"] >= 0.5)).sum())
        disc_strict = int(((avg["MT"] > 0.5) != (avg["CE"] > 0.5)).sum())
        recomputed = {"pointy_n": int(len(y)), "pointy_n_pos": int(y.sum()), "mean_f": mean_f, "mean_recall": mean_r,
                      "ce_minus_mt": mean_f["CE"] - mean_f["MT"], "ce_minus_wi": mean_f["CE"] - mean_f["WI"],
                      "mt_minus_wi": mean_f["MT"] - mean_f["WI"], "discordant_per_repeat": per_rep,
                      "discordant_repeat_averaged_majority": disc_avg,
                      "discordant_repeat_averaged_strict_majority": disc_strict,
                      "discordant_rule_note": "PROTOCOL.md does not fix the threshold; at least 5 of 10 repeats positive "
                                              "gives the reported count, more than 5 of 10 gives the strict count"}
    except (KeyError, ValueError, TypeError) as e:
        add("pointy primary endpoint computable", False, repr(e))
        return checks, recomputed
    add("primary.json n and n_pos", primary["n_images"] == recomputed["pointy_n"] and primary["n_positive"] == recomputed["pointy_n_pos"])
    add("primary.json mean F per arm", all(abs(primary["mean_f_over_10_repeats"][a] - mean_f[a]) < TOL for a in ARMS))
    add("primary.json mean recall per arm", all(abs(primary["mean_recall_over_10_repeats"][a] - mean_r[a]) < TOL for a in ARMS))
    add("primary.json CE minus MT, CE minus WI, MT minus WI",
        all(abs(primary[k] - recomputed[k]) < TOL for k in ("ce_minus_mt", "ce_minus_wi", "mt_minus_wi")))
    add("primary.json discordant per repeat", primary["discordant_per_repeat"] == per_rep, str(per_rep))
    add("primary.json repeat-averaged discordant count (image positive when at least 5 of 10 repeats predict positive)",
        primary["discordant_images_mt_vs_ce_repeat_averaged"] == disc_avg, f"{disc_avg}; strict rule gives {disc_strict}")
    return checks, recomputed


def check_splits(res):
    from sklearn.model_selection import StratifiedKFold
    checks = []
    for att, rec in sorted(res["attributes"].items()):
        y = np.array(rec["labels"])
        ok = True
        for r in range(REPEATS):
            seen = np.zeros(len(y), int)
            for _, te in StratifiedKFold(FOLDS, shuffle=True, random_state=SEED0 + r).split(np.zeros(len(y)), y):
                seen[te] += 1
                pos = int(y[te].sum())
                ok &= abs(pos - y.sum() / FOLDS) < 1 + TOL
            ok &= bool((seen == 1).all())
        checks.append({"name": f"{att}: seeds {SEED0} to {SEED0 + REPEATS - 1} give 5 disjoint stratified test folds covering every image",
                       "ok": bool(ok), "detail": ""})
    return checks


def bootstrap(res, n_boot=2000, seed=229):
    p = res["attributes"]["pointy"]
    y = np.array(p["labels"], float)
    avg = {arm: np.array(p[arm]["predictions"], float).mean(axis=0) for arm in ARMS}
    rng = np.random.default_rng(seed)
    diffs = {"ce_minus_mt": [], "ce_minus_wi": [], "mt_minus_ce": []}
    for _ in range(n_boot):
        idx = rng.integers(0, len(y), len(y))
        f = {arm: f_score(y[idx], avg[arm][idx]) for arm in ARMS}
        diffs["ce_minus_mt"].append(f["CE"] - f["MT"])
        diffs["ce_minus_wi"].append(f["CE"] - f["WI"])
        diffs["mt_minus_ce"].append(f["MT"] - f["CE"])
    point = {arm: f_score(y, avg[arm]) for arm in ARMS}
    return {"definition": "soft F 2*sum(y*p)/(sum(y)+sum(p)) on per-image predictions averaged over 10 repeats; "
                          "paired resampling of images, 2,000 resamples, numpy default_rng seed 229, percentile 2.5 and 97.5",
            "point_soft_f": point,
            "intervals_95": {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in diffs.items()}}


def outcome(rec, boot):
    m, iv = rec["mean_f"], boot["intervals_95"]
    if m["MT"] <= m["WI"]:
        return "inconclusive for mechanism: baseline ordering MT above WI fails"
    if max(rec["discordant_repeat_averaged_majority"], rec["discordant_repeat_averaged_strict_majority"]) < 8:
        return f"inconclusive for mechanism: {rec['discordant_repeat_averaged_majority']} discordant images, under the floor of 8"
    if abs(rec["ce_minus_mt"]) <= 0.05 and iv["ce_minus_wi"][0] > 0 and rec["mean_recall"]["CE"] > rec["mean_recall"]["WI"]:
        return "outcome (a) ensemble"
    if abs(rec["ce_minus_wi"]) <= 0.05 and iv["mt_minus_ce"][0] > 0:
        return "outcome (b) mask"
    if m["WI"] < m["CE"] < m["MT"] and iv["ce_minus_wi"][0] > 0 and iv["mt_minus_ce"][0] > 0:
        return "outcome (c) both"
    return "inconclusive for mechanism"


def corruptions(res):
    att = "pointy"
    out = []
    c = copy.deepcopy(res); im = c["attributes"][att]["images"]; im[0], im[1] = im[1], im[0]
    out.append(("reorder: swap the first two pointy image names", c))
    c = copy.deepcopy(res); c["attributes"][att]["CE"]["f"][0] += 0.01
    out.append(("score change: CE F of repeat 1 plus 0.01", c))
    c = copy.deepcopy(res); a = c["attributes"][att]
    a["images"][-1] = a["images"][-1] + "_x"
    out.append(("membership change: replace one pointy image name", c))
    c = copy.deepcopy(res); a = c["attributes"][att]
    del a["images"][-1], a["labels"][-1]
    for arm in ARMS:
        a[arm]["predictions"] = [p[:-1] for p in a[arm]["predictions"]]
    a["n"] -= 1
    out.append(("membership change: drop one pointy image everywhere", c))
    c = copy.deepcopy(res); c["attributes"][att]["labels"][0] ^= 1
    out.append(("label flip: first pointy label", c))
    c = copy.deepcopy(res); c["attributes"][att]["MT"]["predictions"][0][0] ^= 1
    out.append(("prediction flip: MT repeat 1 image 1", c))
    return out


def main():
    res_path = os.path.join(PKG, "results", "main", "results.json")
    prim_path = os.path.join(PKG, "results", "main", "primary.json")
    out_path = os.path.join(PKG, "results", "main-validation.json")
    with open(res_path) as f:
        res = json.load(f)
    with open(prim_path) as f:
        primary = json.load(f)
    n_files, labels = raw_labels(os.path.join(PKG, "private", "data", "raw"))
    checks = [{"name": "results.json sha256 equals primary.json source_sha256", "ok": sha256(res_path) == primary["source_sha256"], "detail": ""},
              {"name": "raw .mat files present", "ok": n_files == 2536, "detail": f"{n_files} of 2536"}]
    broken = integrity.check_seal(PKG)
    checks.append({"name": "freeze.json seal intact", "ok": not broken, "detail": "; ".join(broken)})
    c, recomputed = check_results(res, labels, primary)
    checks += c + check_splits(res)
    boot = bootstrap(res)
    recomputed["bootstrap"] = boot
    recomputed["outcome"] = outcome(recomputed, boot)
    recomputed["primary_endpoint"] = {"ce_minus_mt": recomputed["ce_minus_mt"], "ce_minus_wi": recomputed["ce_minus_wi"]}
    tests = []
    for name, bad in corruptions(res):
        bad_checks, _ = check_results(bad, labels, primary)
        tests.append({"name": name, "rejected": not all(x["ok"] for x in bad_checks)})
    rec = {"label": "separately implemented local validation", "validator": "validate/validate_main.py",
           "inputs": {os.path.relpath(p, PKG): sha256(p) for p in (res_path, prim_path, os.path.join(PKG, "results", "freeze.json"))},
           "raw_inputs": {"private/data/raw/*.mat": n_files},
           "passed": all(x["ok"] for x in checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
           "not_checked": "feature extraction, templates and SVM fitting (PROTOCOL.md, Validation scope)"}
    with integrity.open_new(out_path) as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "failed": [x["name"] for x in checks if not x["ok"]],
                      "tests": tests, "outcome": recomputed["outcome"], "intervals": boot["intervals_95"]}, indent=1))
    return 0 if rec["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
