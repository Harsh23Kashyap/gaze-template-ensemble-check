# src

- gaze_attr.py: data loading from the .mat answers, majority labels, gaze templates, HOG features and the four arms (WI, MT, RE, CE).
- run_experiment.py: the sealed runner; `python -B src/run_experiment.py --name <run>` writes results/<run>/.

Both files are sealed in results/freeze.json; do not edit them.
