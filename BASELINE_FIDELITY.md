# Baseline fidelity

Written before any classifier was trained.

## Reported
- Table 1, page 6 (HOG+GIST, F-measure): pointy WI 0.17, MT 0.46, RE 0.10; shoe average WI 0.60, MT 0.66, RE 0.57. The authors release no code, outputs, logs or checkpoints, so the baseline is a fresh run, not a replay.

## Ours
- Held-out 5-fold cross-validation inside the 300 shoe gaze images instead of the unreleased 341-image test set; labels by majority vote of the participants' answers (ties dropped).
- HOG only (scikit-image, 9 orientations, 8x8 cells); no GIST.
- Balanced-ish classes (paper design: 30 present, 18 absent, 12 uncertain per attribute) instead of a negative-dominated pooled test set, so absolute F values will be higher than the paper's and only the ordering is comparable.
- Templates built from training folds only; C from {0.1, 1, 10, 100} by inner 3-fold CV; class weight on negatives equal to the positive to negative ratio.

## Tolerance
- Ordering check only: pass if MT F on pointy exceeds WI F on pointy, averaged over 10 repeats of 5-fold CV, on the development slice. Absolute values are not compared.

## Verdict
- Not run. The development slice (folder 1) holds 8 pointy images with 1 yes answer, and majority labels need several participants per image; the full shoe set needs all 14 folders, about 78 min of transfer, which does not fit the 20 min time box. No F-measure was computed. Command to run: see PROTOCOL.md, Unrun.
