# Environment

1. Install uv (https://docs.astral.sh/uv/).
2. `cd environment && uv sync --frozen` creates `.venv` from uv.lock with Python 3.12.
3. Fetch the gaze files with the system python3 (standard library only): `cd scripts && python3 fetch_members.py shoes_faces_data/` (all 14 folders, about 735 MB, about 78 min on the tested link). Files land in private/data/raw/ and are never published: the archive has no license and face images are of celebrities.
4. Run tests: `environment/.venv/bin/python -m pytest tests -q`.
