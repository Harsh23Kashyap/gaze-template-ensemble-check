"""Gaze templates, masked HOG features and the four classifier arms: WI, MT, RE and the whole-image cluster ensemble (CE)."""
import numpy as np
from skimage.feature import hog
from skimage.transform import resize
from sklearn.cluster import KMeans
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.svm import LinearSVC

GRID = 15
SIDE = 150
CROP = (104, 1005, 509, 1410)  # 0-based form of the 1-based inclusive crop in the released eye_data.m


def crop_image(screen):
    r0, r1, c0, c1 = CROP
    return screen[r0:r1, c0:c1]


def gaze_map(gx, gy, valid, side=SIDE):
    m = np.zeros((side, side))
    r0, r1, c0, c1 = CROP
    for x, y, v in zip(np.ravel(gx), np.ravel(gy), np.ravel(valid)):
        if not v:
            continue
        row, col = y * 1080 - r0, x * 1920 - c0
        if 0 <= row < r1 - r0 and 0 <= col < c1 - c0:
            m[int(row * side / (r1 - r0)), int(col * side / (c1 - c0))] += 1
    return m


def template(maps, thresh=0.1, grid=GRID):
    """OR (per-pixel max) of normalised maps, threshold, then turn on every grid cell holding a supra-threshold pixel."""
    if len(maps) == 0:
        return np.ones((grid, grid), bool)
    m = np.max(np.stack([x / x.max() if x.max() > 0 else x for x in maps]), axis=0)
    m = m / m.max() if m.max() > 0 else m
    on = m >= thresh
    side = on.shape[0]
    cells = np.zeros((grid, grid), bool)
    edges = np.linspace(0, side, grid + 1).astype(int)
    for i in range(grid):
        for j in range(grid):
            cells[i, j] = on[edges[i]:edges[i + 1], edges[j]:edges[j + 1]].any()
    return cells if cells.any() else np.ones((grid, grid), bool)


def random_template(n_on, rng, grid=GRID):
    cells = np.zeros(grid * grid, bool)
    cells[rng.choice(grid * grid, size=max(1, n_on), replace=False)] = True
    return cells.reshape(grid, grid)


def features(gray, cells):
    """HOG of the image with cells outside the template set to zero."""
    img = resize(gray, (SIDE, SIDE), anti_aliasing=True)
    mask = np.kron(cells, np.ones((SIDE // GRID, SIDE // GRID)))
    return hog(img * mask, orientations=9, pixels_per_cell=(10, 10), cells_per_block=(2, 2), feature_vector=True)


def fit_svm(X, y, seed):
    pos, neg = max(1, int(y.sum())), max(1, int((1 - y).sum()))
    svm = LinearSVC(class_weight={0: pos / neg, 1: 1.0}, max_iter=20000, random_state=seed)
    k = min(3, pos, neg)
    if k < 2:
        return svm.set_params(C=1.0).fit(X, y)
    gs = GridSearchCV(svm, {"C": [0.1, 1, 10, 100]}, cv=StratifiedKFold(k, shuffle=True, random_state=seed), scoring="f1")
    return gs.fit(X, y).best_estimator_


def predict_arm(arm, train, test, seed, k=5):
    """train/test: lists of dicts with keys gray, maps (list of gaze maps), y. Returns test predictions."""
    rng = np.random.default_rng(seed)
    ytr = np.array([d["y"] for d in train])
    full = np.ones((GRID, GRID), bool)
    if arm == "WI":
        clf = fit_svm(np.stack([features(d["gray"], full) for d in train]), ytr, seed)
        return clf.predict(np.stack([features(d["gray"], full) for d in test]))
    pos = [d for d in train if d["y"] == 1]
    kk = min(k, len(pos))
    Xc = np.stack([features(d["gray"], full) for d in pos])
    labels = KMeans(kk, n_init=10, random_state=seed).fit_predict(Xc)
    negs = [d for d in train if d["y"] == 0]
    st_cells = template([m for d in pos for m in d["maps"]])
    preds = np.zeros(len(test), int)
    for c in range(kk):
        members = [d for d, l in zip(pos, labels) if l == c]
        if arm == "MT":
            cells = template([m for d in members for m in d["maps"]])
        elif arm == "RE":
            cells = random_template(int(st_cells.sum()), rng)
        elif arm == "CE":
            cells = full
        else:
            raise ValueError(arm)
        subset = members + negs
        X = np.stack([features(d["gray"], cells) for d in subset])
        clf = fit_svm(X, np.array([d["y"] for d in subset]), seed)
        preds |= clf.predict(np.stack([features(d["gray"], cells) for d in test])).astype(int)
    return preds


def f_measure(y, p):
    y, p = np.asarray(y), np.asarray(p)
    tp = int(((y == 1) & (p == 1)).sum())
    fp = int(((y == 0) & (p == 1)).sum())
    fn = int(((y == 1) & (p == 0)).sum())
    return 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)


def recall(y, p):
    y, p = np.asarray(y), np.asarray(p)
    n = int((y == 1).sum())
    return 0.0 if n == 0 else float(((y == 1) & (p == 1)).sum()) / n
