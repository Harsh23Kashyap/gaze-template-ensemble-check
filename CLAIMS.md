# Claims

Every sentence and number planned for the site or the email. Machine-readable copy: claims.json.

| ID | Claim | Label | Evidence |
|---|---|---|---|
| C1 | On pointy (42 shoe images, 10 positive), mean F over 10 repeats of 5-fold cross-validation was 0.400 for the whole-image cluster ensemble (CE) and 0.382 for MULTIPLE TEMPLATES (MT). | actual local execution | results/main/primary.json#/n_images; results/main/primary.json#/n_positive; results/main/primary.json#/mean_f_over_10_repeats/CE; results/main/primary.json#/mean_f_over_10_repeats/MT |
| C2 | CE minus MT was 0.019, inside the 0.05 tie margin, with a paired bootstrap 95% interval of -0.018 to 0.083 over 2,000 resamples. | separately implemented local validation | results/main/primary.json#/ce_minus_mt; results/main-validation.json#/recomputed/bootstrap/intervals_95/ce_minus_mt; PROTOCOL.md |
| C3 | CE minus WHOLE IMAGE (WI) was 0.048, under the 0.10 target, with an interval of -0.001 to 0.126. | separately implemented local validation | results/main/primary.json#/ce_minus_wi; results/main-validation.json#/recomputed/bootstrap/intervals_95/ce_minus_wi |
| C4 | MT and CE disagreed on 2 of 42 images after averaging over repeats (1 under a strict majority rule), under the pre-registered floor of 8, so the outcome is inconclusive for mechanism. | separately implemented local validation | results/main/primary.json#/discordant_images_mt_vs_ce_repeat_averaged; results/main-validation.json#/recomputed/discordant_repeat_averaged_strict_majority; results/main/primary.json#/discordant_floor |
| C5 | On pointy, WI scored 0.353 and the random-template ensemble (RE) 0.352. | actual local execution | results/main/primary.json#/mean_f_over_10_repeats/WI; results/main/primary.json#/mean_f_over_10_repeats/RE |
| C6 | Pointy recall was 0.24 for WI, 0.27 for CE and 0.29 for MT. | actual local execution | results/main/primary.json#/mean_recall_over_10_repeats |
| C7 | MT was above WI on pointy by 0.029, below the minimum detectable effect of about 0.21 F. | actual local execution | results/main/primary.json#/mt_minus_wi; PROTOCOL.md; results/power-check.json |
| C8 | The paper reports pointy F of 0.17 for WI and 0.46 for MT on its pooled test set, and MT above WI on 3 of 5 shoe attributes. | paper report | BASELINE_FIDELITY.md; GAP.md |
| C9 | On the other 4 shoe attributes WI scored higher than MT: feminine 0.834 vs 0.767 (45 images), formal 0.831 vs 0.751 (51), open 0.729 vs 0.605 (51), sporty 0.832 vs 0.793 (57). | actual local execution | results/main/results.json#/attributes/feminine/WI/f; results/main/results.json#/attributes/feminine/MT/f; results/main/results.json#/attributes/formal; results/main/results.json#/attributes/open; results/main/results.json#/attributes/sporty |
| C10 | We read this as a difference in setup (held-out cross-validation inside the 300 gaze images, near-balanced classes, HOG without GIST), not as a test of the paper's result. | actual local execution | BASELINE_FIDELITY.md; PROTOCOL.md |
| C11 | A separate validator recomputed labels from 2,536 raw answer files and passed 95 of 95 checks; 6 of 6 planted corruptions were rejected. | separately implemented local validation | results/main-validation.json#/passed; results/main-validation.json#/raw_inputs; results/main-validation.json#/corruption_tests |
| C12 | A clean rerun in the same locked environment gave identical predictions for all 4 arms and 5 attributes. | clean rerun | results/rerun.json#/predictions_identical; results/rerun.json#/matched |
| C13 | The protocol expected about 60 pointy images with 30 positive. | actual local execution | results/main/primary.json#/expected_by_protocol |

F for C9 and the per-attribute values are means of the 10 per-repeat F values stored at the evidence pointer. C8 quotes Table 1, page 6 of the paper.
