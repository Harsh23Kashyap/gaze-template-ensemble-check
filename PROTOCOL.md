# Protocol

## Status at registration
- UNRUN; locally frozen on 2026-12-05. No classifier has been trained on any gaze data. The baseline is also unrun (BASELINE_FIDELITY.md, Verdict), so this protocol runs baseline and extension together on the full shoe set.

## Question
- Does the pointy gain of MULTIPLE TEMPLATES (MT) over WHOLE IMAGE (WI) come from the gaze mask or from the 5-cluster OR ensemble?

## Hypothesis
- The ensemble explains most of it: a whole-image cluster ensemble (CE), same K-means split and OR rule as MT but no mask, reaches MT's pointy F within 0.05 and exceeds WI.

## Data
- All 2,536 .mat files of shoes_faces_data.zip (members pinned by name, size and CRC-32 in private/data/zip_index.json), fetched with scripts/fetch_members.py. Only shoe questions for the 5 paper attributes are used; comfortable, fashionable and calibration screens are dropped.
- Label per image and attribute: majority of the participants' yes or no answers; exact ties dropped.

## Evaluation cohort
- Rule fixed now: every shoe image with a non-tied majority label for pointy (expected about 60 images, about 30 positive by the paper's design). The other 4 attributes are secondary.
- Development slice used before the seal: participant folder 1 (172 files), only to count questions and answers (results/exposure-ledger.md). It stays inside the cohort, since no model was fitted on it.
- Discriminating-power check (scripts/power_check.py, results/power-check.json, 4,000 simulations, independent errors): with 30 positives and 30 negatives a 0.28 F gap has SD 0.106 (gap over SD 2.6); with all 5 attributes pooled (150 and 150) a 0.046 gap has SD 0.041 (1.15). The paper's shoe-average gap (0.06) cannot be resolved at this size, so the design was changed before the seal: the primary endpoint is pointy only. Halving the pointy cohort would raise the SD by about 1.4 times to about 0.15 (gap over SD under 2), so the full pointy set is the smallest cohort that clears the floor.

## Methods
- src/gaze_attr.py and src/run_experiment.py. Image cropped as in the released eye_data.m, grey, resized to 150x150. HOG: 9 orientations, 10x10 pixel cells, 2x2 blocks. Template: per-pixel max of normalised gaze maps of training positives, threshold 0.1, 15x15 grid. Linear SVM, negative class weight equal to the positive to negative ratio, C in {0.1, 1, 10, 100} by inner stratified 3-fold CV on F. K-means k=5 over whole-image HOG of training positives; each cluster SVM trains on that cluster's positives and all negatives; OR of the cluster predictions.
- Arms: WI, MT, RE (random template per cluster with as many cells as the single template), CE (MT with the mask set to the whole image).
- Templates come only from training folds.

## Control
- CE is the strongest equally informed control for the ensemble: same clusters, same OR, same features, no gaze. RE controls for mask area.

## Primary endpoint
- Pointy F-measure of CE minus MT, and of CE minus WI, each averaged over 10 repeats of stratified 5-fold CV (seeds 229 to 238). Numerical target for the hypothesis: |CE minus MT| at most 0.05 and CE minus WI at least 0.10.

## Analysis plan
- Independent unit: the image. Pooled out-of-fold predictions per repeat give one F per arm per repeat; the interval is a paired bootstrap over images (2,000 resamples, seed 229) on the repeat-averaged per-image predictions.
- Minimum detectable effect about 0.21 F (2 SD at SD 0.106, from the power check). Discordant-pair floor: at least 8 images where MT and CE predictions differ; fewer is inconclusive.
- Tie margin: 0.05 F. Outcome (a) ensemble: CE within 0.05 of MT and CE minus WI interval above 0. Outcome (b) mask: CE within 0.05 of WI and MT minus CE interval above 0. Outcome (c) both: CE strictly between with both intervals above 0. Anything else, or the baseline ordering MT above WI failing, is inconclusive for mechanism.
- Mechanism check: pointy recall for WI, CE and MT; outcome (a) requires CE recall above WI recall.

## Secondary measures
- F and recall for feminine, formal, open and sporty; RE on all attributes; shoe average with its interval, reported as underpowered.

## Costs
- Transfer about 735 MB, about 78 min at the tested rate. CPU: 4 arms x 5 folds x 10 repeats x 5 attributes with inner CV; estimate under 15 min on this laptop, not measured.

## Rerun tolerance
- A clean rerun with the same seeds should give identical predictions; allowed drift 0.01 F per arm from library threading.

## Failure handling
- A failed run keeps its directory and logs; a fix is an AMENDMENT-<n>.md and a new run name. A partial download is resumed; files are never edited.

## Validation scope
- A separate validator recomputes F and recall from the saved predictions and the majority labels; it does not check feature extraction.

## Unrun
- Full data fetch: `cd ./scripts && python3 fetch_members.py shoes_faces_data/`
- Baseline and extension (one run): `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./src/run_experiment.py --name main`
- Paired bootstrap: computed by the separate validator from the per-image labels and per-repeat predictions that the runner saves in results/main/results.json.
