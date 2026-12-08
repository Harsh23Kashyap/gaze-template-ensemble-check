# Gap

## Demonstrated
- The paper (WACV 2017) builds attribute templates from eye-tracking gaze: per-pixel max of the gaze maps of positive training images, threshold 0.1, then a 15x15 grid mask. MULTIPLE TEMPLATES (MT) clusters the positives with K-means (k=5), trains one linear SVM per cluster on masked HOG+GIST features, and predicts positive if any of the five says positive.
- Data: 300 shoe and 480 face images with gaze from 14 participants; test on 341 Shoes and 660 Faces images with dataset labels, pooled so negatives dominate. Metric: F-measure.
- Table 1 (HOG+GIST): shoe average F 0.66 for MT against 0.60 for WHOLE IMAGE (WI) and 0.57 for RANDOM ENSEMBLE (RE). Of 5 shoe attributes MT beats WI on 3 and loses on 2; pointy carries most of the gap (0.46 against 0.17).

## Reproducible here
- Gaze files, shown images, questions and yes or no answers are public. A range-read slice of one participant folder (172 of 2,536 files) decodes with mat-io 1.0.2 and shows that every folder mixes shoe and face questions, plus extra questions (comfortable, fashionable) and calibration screens.
- The test set is not released, so evaluation must be held-out cross-validation inside the gaze images. GIST has no maintained pip package, so features are HOG only.
- Not reproducible here: the pooled test-set F values themselves, and the face rows (face images are celebrities; kept out of public files).

## Weakness
- MT differs from WI in two ways at once: the gaze mask and the 5-cluster OR ensemble. An OR over five classifiers raises recall, and F-measure on a negative-dominated test set rewards recall. The paper's RE control varies the mask but keeps the ensemble; no arm keeps the ensemble and drops the mask. So the table cannot say whether the pointy gain comes from where people looked or from the OR.
- One test split, no confidence intervals, k=5 untuned.

## Prior work
- The paper itself reports RANDOM and RANDOM ENSEMBLE (matched-area random templates), which control for mask area but not for the ensemble. No later work was searched (quick depth).

## Outcomes
- Useful: the cluster ensemble on whole images (no gaze mask) matches MT on pointy within the tie margin, so the gain is an ensemble effect; or it stays at WI level while MT is higher, so the mask matters.
- Tie: MT, WI and the whole-image ensemble all sit inside the margin; the design then says nothing about mechanism.
- Failure: the baseline does not show MT above WI on pointy in our held-out setting, so the mechanism question has nothing to explain.
