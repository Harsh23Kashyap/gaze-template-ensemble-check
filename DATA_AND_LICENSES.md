# Data and licenses

| Item | Source | License | How it is used here |
|---|---|---|---|
| Our code (src/, scripts/, tests/, validate/, website/) | this project | MIT (LICENSE) | published |
| Paper and supplement | https://people.cs.pitt.edu/~nineil/gaze_proj/ (author copies) | IEEE copyright | read only; not redistributed; numbers cited with the DOI 10.1109/WACV.2017.63 |
| Gaze data, shoes_faces_data.zip | https://people.cs.pitt.edu/~nineil/gaze_proj/data/shoes_faces_data.zip | none stated | fetched locally into private/data/raw/; never published. Results files hold derived labels, scores and image names only |
| Face images in the archive | same archive | none stated; images of real people | not studied, not published |
| Python packages | PyPI, pinned in environment/uv.lock | numpy BSD-3-Clause, scipy BSD-3-Clause, scikit-learn BSD-3-Clause, scikit-image BSD-3-Clause, mat-io BSD-3-Clause, pytest MIT | installed, not redistributed |
| Site build tools | npm, pinned in website/package-lock.json | Vite MIT, TypeScript Apache-2.0 | installed, not redistributed |

Shoe image file names appear in results and the site to identify cases; no image pixels are published.
