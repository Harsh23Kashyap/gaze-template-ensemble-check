"""Discriminating-power check: can a 60-image held-out evaluation resolve an F-measure gap between two classifiers?"""
import json
import sys

import numpy as np

rng = np.random.default_rng(229)


def f_measure(tp, fp, fn):
    return 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)


def sim(n_pos, n_neg, rec_a, fpr_a, rec_b, fpr_b, reps=4000):
    """Independent errors per method: a conservative case (paired errors would shrink the SD)."""
    d = np.empty(reps)
    for i in range(reps):
        tpa = rng.binomial(n_pos, rec_a); fpa = rng.binomial(n_neg, fpr_a)
        tpb = rng.binomial(n_pos, rec_b); fpb = rng.binomial(n_neg, fpr_b)
        d[i] = f_measure(tpa, fpa, n_pos - tpa) - f_measure(tpb, fpb, n_pos - tpb)
    return float(d.mean()), float(d.std())


cases = {
    "pointy_large_gap_one_attribute": dict(n_pos=30, n_neg=30, rec_a=0.70, fpr_a=0.30, rec_b=0.35, fpr_b=0.30),
    "shoe_average_small_gap_five_attributes": dict(n_pos=150, n_neg=150, rec_a=0.70, fpr_a=0.30, rec_b=0.63, fpr_b=0.30),
}
out = {}
for name, c in cases.items():
    mean, sd = sim(**c)
    out[name] = {"inputs": c, "mean_gap": round(mean, 3), "sd_gap": round(sd, 3), "gap_over_sd": round(mean / sd, 2)}
json.dump(out, sys.stdout, indent=1)
