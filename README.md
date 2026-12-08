# Gaze templates or cluster ensemble: a small test on pointy shoes

This project reruns one comparison from Learning Attributes from Human Gaze (Murrugarra-Llerena and Kovashka, WACV 2017, DOI 10.1109/WACV.2017.63) on the authors' released shoe gaze data, and adds one control arm.

## Question

In the paper, MULTIPLE TEMPLATES (MT) beats WHOLE IMAGE (WI) on the pointy attribute. MT masks HOG features with five gaze templates and takes an OR over five classifiers. Does the gain come from the gaze mask or from the five-cluster OR ensemble? The added arm, a whole-image cluster ensemble (CE), keeps the same clusters and OR rule and drops the mask.

## Finding

- Pointy, 42 shoe images with a non-tied majority label, 10 of them positive; mean F over 10 repeats of stratified 5-fold cross-validation: CE 0.400, MT 0.382, WI 0.353, random-template ensemble (RE) 0.352.
- CE minus MT 0.019 (paired bootstrap 95% interval -0.018 to 0.083, 2,000 resamples over images). CE minus WI 0.048, under the 0.10 target (interval -0.001 to 0.126).
- MT and CE disagreed on 2 of 42 images after averaging over repeats, under the pre-registered floor of 8. The outcome is inconclusive for mechanism.
- On the other 4 shoe attributes WI scored above MT (for example feminine 0.834 vs 0.767 on 45 images). The paper reports MT above WI on 3 of 5. We read this as a difference in setup, not a test of the paper.

Full numbers: FINDINGS.md and CLAIMS.md.

## What was done

- Reproduced: WI and MT, reimplemented from the paper (no code was released). Label: actual local execution.
- Extended and measured: CE and RE arms under a sealed protocol (PROTOCOL.md, results/freeze.json). Label: locally frozen, actual local execution.
- Checked: a separate validator that imports no producer code passed 95 of 95 checks and rejected 6 of 6 planted corruptions (separately implemented local validation). A clean rerun gave identical predictions (clean rerun).
- Application: a static site in website/ with the result, a per-repeat chart and a bench over the 42 pointy images, with export (locally QA checked, awaiting deployment).

## Run it

- Environment: `cd environment && uv sync --frozen` (Python 3.12).
- Tests: `environment/.venv/bin/python -B -m pytest tests -q -p no:cacheprovider`
- Data: `cd scripts && python3 fetch_members.py shoes_faces_data/` (about 735 MB, about 78 min on the tested link). The data stays local; it has no license and is not redistributed here.
- Experiment: `environment/.venv/bin/python -B src/run_experiment.py --name <run name>`
- Validator: `environment/.venv/bin/python -B validate/validate_main.py` (needs the fetched data).
- Rerun comparison: `environment/.venv/bin/python -B validate/compare_rerun.py`
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview`.

## Limits

- The paper's 341-image test set is not released, so evaluation is held out inside the 300 gaze images; absolute F values are not comparable to the paper's Table 1.
- HOG only; GIST has no maintained pip package.
- The cohort is small: 10 positives, minimum detectable effect about 0.21 F.
- Face attributes were not studied, and no face images are published.

## Licenses and credits

Our code is MIT (LICENSE). Paper, data and tools: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. Sources: SOURCES.md.

Written with AI assistance and checked by hand. This is an independent project, not affiliated with or endorsed by the paper's authors or the University of Pittsburgh.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
