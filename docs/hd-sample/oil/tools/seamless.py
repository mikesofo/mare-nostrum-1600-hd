"""Make a square texture tile seamlessly (blend with a half-offset copy). Shared by the build scripts."""
import numpy as np


def seamless(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w = a.shape[:2]
    wy = 0.5 - 0.5 * np.cos(np.linspace(0, 2 * np.pi, h))
    wx = 0.5 - 0.5 * np.cos(np.linspace(0, 2 * np.pi, w))
    m = np.clip(np.minimum.outer(wy, wx) * 2.2, 0, 1)[..., None]
    return a * m + np.roll(a, (h // 2, w // 2), axis=(0, 1)) * (1 - m)
