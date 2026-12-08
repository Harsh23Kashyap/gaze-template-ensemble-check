"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


ARMS = ("WI", "RE", "MT", "CE")


def project_results():
    """Pointy cases and per-repeat F from the validated run; repeat-averaged disagreement must equal the recorded count."""
    res = json.load(open(os.path.join(PKG, "results", "main", "results.json")))["attributes"]["pointy"]
    primary = json.load(open(os.path.join(PKG, "results", "main", "primary.json")))
    n = res["n"]
    cases = []
    for i, img in enumerate(res["images"]):
        votes = {a: [p[i] for p in res[a]["predictions"]] for a in ARMS}
        name = os.path.splitext(os.path.basename(img))[0].replace("pointy_img_", "")
        cases.append({"id": name, "label": res["labels"][i], "votes": votes})
    discordant = sum((sum(c["votes"]["MT"]) >= 5) != (sum(c["votes"]["CE"]) >= 5) for c in cases)
    assert discordant == primary["discordant_images_mt_vs_ce_repeat_averaged"], "discordant count differs from primary.json"
    assert n == primary["n_images"] == len(cases)
    return {"attribute": "pointy", "cases": cases, "f_per_repeat": {a: res[a]["f"] for a in ARMS},
            "mean_f": {a: primary["mean_f_over_10_repeats"][a] for a in ARMS}}


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data.update(project_results())
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
