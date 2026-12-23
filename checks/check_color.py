"""Run the background-color decision from Contest.py on test images, without ROS.

    python checks/check_color.py
"""
import numpy as np

NAMES = {(255, 255, 255): "White", (0, 0, 0): "Black", (0, 0, 255): "Red", (0, 255, 0): "Green",
         (255, 0, 0): "Blue", (0, 255, 255): "Yellow", (255, 0, 255): "Pink", (255, 128, 0): "SkyBlue"}
COMMAND = {"Red": "-1", "Blue": "+1", "SkyBlue": "+1"}


def decide(bgr):
    """Most common color in steps of 15, then the nearest named color."""
    h, w = bgr.shape[:2]
    mid = bgr[round(h * .1):round(h * .9), round(w * .1):round(w * .9)].reshape(-1, 3) // 15 * 15
    colors, counts = np.unique(mid, axis=0, return_counts=True)
    top = colors[counts.argmax()].astype(int)
    name = min(NAMES, key=lambda c: np.sum((top - np.array(c)) ** 2))
    return COMMAND.get(NAMES[name], "0")


def scene(rng, background, cover, noise):
    """A 36 x 64 frame: one background, one gray object covering part of it, camera noise."""
    img = np.empty((36, 64, 3))
    img[:] = background
    img.reshape(-1, 3)[:int(cover * 36 * 64)] = (127, 127, 127)
    return np.clip(img + rng.normal(0, noise, img.shape), 0, 255).astype(np.uint8)


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    cases = {"red": ((40, 30, 200), "-1"), "blue": ((190, 70, 30), "+1"), "white": ((235, 235, 235), "0")}
    print("share of frames decided correctly, 200 frames each")
    for cover in (0.0, 0.2, 0.4, 0.6):
        row = [np.mean([decide(scene(rng, bg, cover, 6)) == want for _ in range(200)])
               for bg, want in cases.values()]
        print(f"  object covers {cover:.0%}: " + ", ".join(f"{n} {r:.0%}" for n, r in zip(cases, row)))
    print(f"pixels per frame after the 0.05 resize: 1/{1 / 0.05**2:.0f} of the original")
    print(f"possible colors after binning: {len(range(0, 256, 15)) ** 3} instead of {256 ** 3:,}")
