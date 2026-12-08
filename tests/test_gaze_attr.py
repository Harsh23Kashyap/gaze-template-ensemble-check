import json
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import gaze_attr as g  # noqa: E402
import run_experiment as r  # noqa: E402


def test_f_measure_and_recall():
    assert g.f_measure([1, 1, 0, 0], [1, 0, 1, 0]) == pytest.approx(0.5)
    assert g.f_measure([1, 0], [0, 0]) == 0.0
    assert g.recall([1, 1, 0], [1, 0, 1]) == pytest.approx(0.5)


def test_template_turns_on_cells_with_gaze():
    m = np.zeros((g.SIDE, g.SIDE))
    m[5, 5] = 1.0
    cells = g.template([m])
    assert cells.sum() == 1 and cells[0, 0]


def test_random_template_matches_area():
    cells = g.random_template(17, np.random.default_rng(0))
    assert cells.sum() == 17


def _items(n, seed):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        y = i % 2
        img = rng.random((60, 60)) * 0.2
        if y:
            img[:20, :20] += 0.8
        m = np.zeros((g.SIDE, g.SIDE))
        m[10, 10] = 1.0
        out.append({"y": y, "gray": img, "maps": [m] if y else []})
    return out


@pytest.mark.parametrize("arm", ["WI", "MT", "RE", "CE"])
def test_arms_run_and_separate_easy_data(arm):
    tr, te = _items(30, 1), _items(10, 2)
    p = g.predict_arm(arm, tr, te, seed=0, k=2)
    assert p.shape == (10,)
    if arm in ("WI", "MT", "CE"):
        assert g.f_measure([d["y"] for d in te], p) > 0.8


def test_runner_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        r.main(["--name", "x", "--pkg", str(tmp_path)])


def test_runner_refuses_broken_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "a.txt").write_text("1")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"a.txt": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal broken"):
        r.main(["--name", "x", "--pkg", str(tmp_path)])


def test_runner_refuses_overwrite(tmp_path):
    (tmp_path / "results" / "x").mkdir(parents=True)
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {}}))
    (tmp_path / "results" / "x" / "results.json").write_text("{}")
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        r.main(["--name", "x", "--pkg", str(tmp_path)])
