"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    res = json.load(open(os.path.join(PKG, "results", "main", "results.json")))["attributes"]["pointy"]
    primary = json.load(open(os.path.join(PKG, "results", "main", "primary.json")))
    if len(data["cases"]) != res["n"]:
        problems.append("case count differs from results.json")
    for i, case in enumerate(data["cases"]):
        if not res["images"][i].endswith(case["id"] + ".jpg") or case["label"] != res["labels"][i]:
            problems.append(f"case {i} id or label differs")
        for arm, votes in case["votes"].items():
            if votes != [p[i] for p in res[arm]["predictions"]]:
                problems.append(f"case {i} {arm} votes differ")
    for arm, fs in data["f_per_repeat"].items():
        if fs != res[arm]["f"] or data["mean_f"][arm] != primary["mean_f_over_10_repeats"][arm]:
            problems.append(f"{arm} F values differ")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
