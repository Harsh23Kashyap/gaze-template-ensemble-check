# Paper selection

Quick depth (speed first). The first candidate that passed the feasibility gate was taken; the second was listed but not assessed.

## Candidate 1: Learning Attributes from Human Gaze

- Venue and year: IEEE Winter Conference on Applications of Computer Vision (WACV), 2017. DOI 10.1109/WACV.2017.63.
- Authors: Nils Murrugarra-Llerena (first author), Adriana Kovashka. The PDF lists both at "Department of Computer Science, University of Pittsburgh". This matches his Pitt PhD on the official page, so authorship is verified.
- Open-access PDF: https://people.cs.pitt.edu/~nineil/gaze_proj/murrugarra_llerena_kovashka_wacv2017.pdf (10 pages; supplement 2 pages).
- Code: none released. His CV says the project used "matlab, python, and caffe". Reimplementation with pip packages (scikit-learn, scikit-image, numpy) is needed.
- Data: gaze data at https://people.cs.pitt.edu/~nineil/gaze_proj/data/shoes_faces_data.zip (982,361,736 bytes, 2,536 .mat files across user folders) and scenes_data.zip (1,429,846,154 bytes). The readme gives no license. Each file is a MATLAB classdef object `eye_data` holding gaze x and y, a validity mask, the 1920x1080 screen image as shown, the source image name, the question and the participant's yes or no answer. One sample file fetched by HTTP range request decoded with the pip package mat-io 1.0.2 (BSD-3-Clause); scipy alone returns an opaque object.
- License handling: no data license, so the raw files stay in the shared cache and private/; public files carry only derived numbers and templates, never the images. Face images are PubFig celebrities, so no face image goes on any page.

### Feasibility gate

- Authorship: pass (first author, Pitt affiliation in the PDF).
- Access: pass (paper and data on a public Pitt page).
- Artifact: partial. No code; the method (OR-ed gaze maps, threshold 0.1, 15x15 grid template, K-means k=5 clusters of positive images, one linear SVM per cluster, OR of the five predictions) is described fully enough on pages 3 to 5 to reimplement.
- Data: partial. Training images and gaze are public. The test set (341 Shoes and 660 Faces images with dataset labels) is not released and the image list is not given. A scaled reproduction must evaluate by held-out cross-validation inside the 300 shoe gaze images, using the participants' majority labels.
- Compute fit: pass. 300 shoe images x 5 attributes, HOG features, linear SVMs: seconds to minutes on a CPU, well under 15 minutes per run. One 982 MB download into the shared cache.
- Scale: the headline shoe effect in Table 1 is MT 0.66 vs whole image 0.60 average F-measure (5 attributes), mostly driven by "pointy" (0.46 vs 0.17). With about 60 labelled images per attribute the held-out estimate will be noisy; the effect may only be detectable on "pointy".
- Toolchain: pip only. GIST has no maintained pip wheel, so the run uses HOG (scikit-image) and records the missing GIST half as a setting difference.
- Gate result: PASS with stated adaptations (no released test set, no GIST, shoes first).

### Substance scores

- Scientific value 30: 20. A cheap human signal (about one minute per image-attribute pair) that changes where an attribute classifier looks.
- Centrality 25: 22. First-author paper and the core of his PhD thesis on attributes.
- Headroom 20: 13. Open questions: does the gain survive held-out evaluation at this scale, and does a random template of matched area do as well.
- Scale invariance 15: 9. The data set is small by design, but the test set differs from the paper's.
- Application and fit 10: 8. Matches his stated focus on attribute recognition and gaze prediction.
- Total: 72 of 100.

## Candidate 2: not assessed

- A second paper from his attribute-learning line of work would have been checked next. Candidate 1 passed the gate first, so no second paper was opened or verified, per the speed-first rule.

## Chosen paper

Chosen paper: Learning Attributes from Human Gaze (WACV 2017). It was the first candidate to pass the gate: public gaze data that decodes with a pip package, a method short enough to reimplement, and a primary shoe experiment that runs in minutes on a CPU. Reproduction target: Table 1 shoe rows, MULTIPLE TEMPLATES vs WHOLE IMAGE and RANDOM, with the held-out evaluation and HOG-only features recorded as differences.
