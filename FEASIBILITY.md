# Feasibility

## Tools
- Python 3.12.13 (uv-managed), uv 0.11.31.
- numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, scikit-image 0.25.2, mat-io 1.0.2, pytest 8.4.1. Lockfile: environment/uv.lock (sha256 b0a4885c36a90ff01ea1f48340bbdecf9d5f4eb00c6f4f351f9cc149cf665a33).
- Install used: `cd environment && UV_CACHE_DIR=<shared cache>/uv uv lock && uv sync`.

## Inputs
- Archive: https://people.cs.pitt.edu/~nineil/gaze_proj/data/shoes_faces_data.zip, 982,361,736 bytes, 2,551 entries (2,536 .mat files in 14 participant folders). The whole archive was not downloaded; its central directory was read by HTTP range request and saved as private/data/zip_index.json (sha256 e032cf30cc5bee0248faab4b9aab21c5381923fbd412edeedfa387372150ca9e), which pins name, size and CRC-32 of every member. Python's zipfile checks each member CRC on read.
- Development slice: participant folder 1, 172 of 175 .mat files fetched (68 MB) before the server reset the connection after 5 min 18 s.

## Preflight
- All 172 slice files decode with mat-io 1.0.2: fields gx, gy, valid (1x303 in the sample), image (1080x1920x3), im_name, att, answer.
- Each folder mixes shoe and face questions and adds questions the paper does not report (comfortable, fashionable) and calibration screens ("Please. Look the red square."). Shoe files must be found by the question text.
- Shoe questions in folder 1: 8 images each for pointy, feminine, sporty and formal and 10 for open; pointy had 1 yes and 7 no.
- Transfer rate: about 172 files in 318 s with 8 parallel range readers, so all 2,536 files would take about 78 min at that rate. That does not fit this stage's time box, so the baseline is unrun.
- The uv Python has no CA bundle for the Pitt server (CERTIFICATE_VERIFY_FAILED); fetching runs under the system python3 (3.14.6), which needs only the standard library.

## Disk
- The shared cache was at 19 GB, above its 18 GB cap, so the slice is kept in private/data/raw/ inside the package (68 MB) rather than in the cache.
