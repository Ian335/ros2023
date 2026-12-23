"""Compare the line fits on points with a known answer.

60 points follow y = 0.8 x + 2 with 0.3 of noise, 40 are scattered at random.

    python checks/check_ransac.py [--plot]
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from RANSAC import ransac_line_fitting  # noqa: E402

TRUE = (0.8, 2.0)


def points(rng):
    x = rng.uniform(0, 10, 60)
    line = np.column_stack([x, TRUE[0] * x + TRUE[1] + rng.normal(0, 0.3, 60)])
    return np.vstack([line, np.column_stack([rng.uniform(0, 10, 40), rng.uniform(-10, 20, 40)])])


def first_acceptable(data, threshold=1, min_inliers=10):
    """What the course version did: return the first line with enough inliers."""
    while True:
        (x1, y1), (x2, y2) = data[np.random.choice(len(data), 2, replace=False)]
        a = (y2 - y1) / (x2 - x1)
        b = y1 - a * x1
        if np.sum(np.abs(a * data[:, 0] - data[:, 1] + b) / np.hypot(a, 1) < threshold) >= min_inliers:
            return a, b


def error(model):
    x = np.linspace(0, 10, 50)
    return np.sqrt(np.mean((np.polyval(model, x) - np.polyval(TRUE, x)) ** 2))


if __name__ == "__main__":
    rng = np.random.default_rng(3)
    np.random.seed(3)
    err = {"least squares": [], "first acceptable line": [], "RANSAC, best of 100": []}
    for _ in range(200):
        d = points(rng)
        err["least squares"].append(error(np.polyfit(d[:, 0], d[:, 1], 1)))
        err["first acceptable line"].append(error(first_acceptable(d)))
        err["RANSAC, best of 100"].append(error(ransac_line_fitting(d)[0]))
    for k, v in err.items():
        print(f"{k:<24} median error {np.median(v):.3f}, worst {np.max(v):.2f}")
    w = 0.6
    need = np.log(1 - 0.99) / np.log(1 - w**2)
    print(f"samples needed for 99 % at 60 % inliers: {np.ceil(need):.0f}, chance of failing in 100: {(1 - w**2) ** 100:.0e}")

    if "--plot" in sys.argv:
        import matplotlib.pyplot as plt
        d = points(np.random.default_rng(3))
        model, inl = ransac_line_fitting(d)
        fig, ax = plt.subplots(figsize=(6.4, 3.7), dpi=170)
        ax.scatter(*d.T, s=16, color="#b5b5b5", label="all points")
        ax.scatter(*inl.T, s=16, color="#257de0", label="inliers")
        x = np.array([0, 10])
        ax.plot(x, np.polyval(np.polyfit(*d.T, 1), x), color="#8a8a8a", ls="--", lw=1.8, label="least squares")
        ax.plot(x, np.polyval(model, x), color="#f47230", lw=2.2, label="RANSAC")
        ax.set(xlabel="x", ylabel="y")
        ax.legend(frameon=False, fontsize=9, loc="upper left", ncols=2)
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        fig.savefig(ROOT / "images/ransac.png")
