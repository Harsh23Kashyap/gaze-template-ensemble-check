# Ideas

## Candidates
1. Cluster ensemble without gaze: same K-means split and OR rule as MT, but each SVM sees the whole image. Separates the mask effect from the ensemble effect.
2. Wrong-attribute templates: MT with the gaze templates of a different shoe attribute (pointy uses sporty's templates). Tests whether the location is attribute-specific.
3. Threshold sweep: template threshold 0.05, 0.1, 0.2, 0.4, to see whether the 0.1 choice is near a plateau or a peak.
4. k sweep: k in 1, 3, 5, 8, since k=5 was not tuned.
5. Answer-weighted templates: build templates from gaze of the participants who said yes only, against all participants.

## Novelty check
- Not searched (quick depth). The closest paper met in the reading is the source paper itself, whose RANDOM ENSEMBLE baseline keeps the ensemble and randomises the mask; it does not include an ensemble with no mask.

## Chosen hypothesis
- Candidate 1. Hypothesis: the pointy gain of MT over WI comes mostly from the 5-cluster OR ensemble raising recall, not from the gaze mask. Mechanism: an OR of five classifiers predicts positive more often; on pointy, where the single WI classifier has low recall, that alone raises F.
- Outcomes that can be told apart: (a) ensemble explains it: whole-image ensemble F on pointy is within 0.05 of MT and above WI; (b) mask explains it: whole-image ensemble is within 0.05 of WI and MT is above both; (c) both: the ensemble sits strictly between. Mechanism check: the recall of each arm on pointy, which should rise with the OR if (a) holds.
