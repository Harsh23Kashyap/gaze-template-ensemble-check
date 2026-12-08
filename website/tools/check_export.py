"""Check an exported case against website/dist/data.json: provenance, case id, votes and compare counts. Exit 1 on any mismatch."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "dist", "data.json")


def check(path):
    exp = json.load(open(path))
    data = json.load(open(DATA))
    problems = []
    if exp.get("schema") != 1 or exp.get("package_version") != data["package_version"]:
        problems.append("schema or package version differs")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the built data")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim ids missing or unknown")
    case = next((c for c in data["cases"] if c["id"] == exp.get("case_id")), None)
    if case is None:
        problems.append(f"case {exp.get('case_id')} not in the data")
    else:
        if exp.get("majority_label") != case["label"] or exp.get("votes") != case["votes"]:
            problems.append("label or votes differ from the data")
        cmp = exp.get("compare", {})
        for side in ("a", "b"):
            arm = cmp.get(side)
            if arm not in case["votes"] or cmp.get(f"{side}_pointy_repeats") != sum(case["votes"][arm]):
                problems.append(f"compare {side} count differs")
        if cmp.get("repeats") != len(case["votes"]["MT"]):
            problems.append("repeat count differs")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(check(sys.argv[1]))
