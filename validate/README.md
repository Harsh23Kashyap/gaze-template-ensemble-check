# validate

- validate_main.py: separate validator for results/main; imports no producer module; needs the raw data in private/data/raw/. Writes results/main-validation.json.
- compare_rerun.py: compares results/rerun with results/main and writes results/rerun.json.
