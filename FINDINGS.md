# Findings

Paper: Learning Attributes from Human Gaze (Murrugarra-Llerena and Kovashka, WACV 2017). Question: does the pointy gain of MULTIPLE TEMPLATES (MT) over WHOLE IMAGE (WI) come from the gaze mask or from the 5-cluster OR ensemble?

## Primary result

- On pointy (42 shoe images with a non-tied majority label, 10 of them positive), mean F over 10 repeats of stratified 5-fold cross-validation was 0.400 for the whole-image cluster ensemble (CE, same clusters and OR rule as MT, no gaze mask) and 0.382 for MT.
- CE minus MT was 0.019, inside the 0.05 tie margin; the paired bootstrap 95% interval (2,000 resamples over images) was -0.018 to 0.083.
- CE minus WI was 0.048, under the 0.10 target; its interval was -0.001 to 0.126, so it does not exclude 0.
- MT and CE disagreed on 2 of 42 images after averaging over repeats (1 under a strict majority rule), under the pre-registered floor of 8.
- Outcome: inconclusive for mechanism. The data are consistent with the ensemble explaining the MT gain, but they cannot separate it from the mask at this size.

## Controls beside it

- WI scored 0.353 and the random-template ensemble (RE) 0.352 on pointy.
- Pointy recall: WI 0.24, CE 0.27, MT 0.29. CE recall sits above WI, as the ensemble account predicts, but by 0.03.

## Baseline ordering

- MT above WI on pointy held: 0.382 against 0.353, a 0.029 gap. The minimum detectable effect from the power check was about 0.21 F, so this gap is not resolvable either.
- The paper reports pointy WI 0.17 and MT 0.46 on its pooled test set. Our absolute values are not comparable (see Limits); only the direction matches.

## What failed or differed

- On the other 4 shoe attributes WI scored higher than MT: feminine 0.834 vs 0.767 (45 images), formal 0.831 vs 0.751 (51), open 0.729 vs 0.605 (51), sporty 0.832 vs 0.793 (57). The paper's Table 1 has MT above WI on 3 of 5 shoe attributes. We read this as a difference in setup (held-out cross-validation inside the 300 gaze images with near-balanced classes, HOG without GIST), not as a test of the paper's result.
- The pointy cohort was 42 images with 10 positives; the protocol expected about 60 and 30.

## Checks

- A separate validator, which imports no producer code, recomputed labels from the 2,536 raw answer files and F, recall and the endpoint for every arm and repeat: 95 of 95 checks passed and 6 of 6 planted corruptions were rejected.
- A clean rerun in the same locked environment gave identical predictions for all 4 arms and 5 attributes.

## Limits

- The paper's 341-image test set is not released, so evaluation is held out inside the gaze images; absolute F values are not comparable to Table 1.
- Features are HOG only (9 orientations, 10x10 pixel cells); GIST has no maintained pip package. The pre-run baseline note listed 8x8 cells; the sealed code uses 10x10.
- The protocol did not fix the threshold for the repeat-averaged discordant count; both readings (2 and 1) are under the floor.
- The validator does not check feature extraction, templates or SVM fitting.
- Face attributes were not studied; the face images are of real people and stay out of public files.
- No later literature was searched.

## Unrun

- Shoe-average F with its interval (a secondary measure in the protocol).
- The pre-run baseline check on the development slice alone (BASELINE_FIDELITY.md) was not run; the ordering was checked on the full pointy cohort instead.
