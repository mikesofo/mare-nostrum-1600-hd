#!/usr/bin/env python3
"""Step R4-6: the winged lion of St Mark on the stern of the painted galley (duel stage deck-galley).

The galley behind the fencers is the enemy ship, so the lion may show only when the enemy is Venetian.

usage: duel_fix.py            rewrites docs/hd-sample/oil/duel/deck-galley.png without the lion
                              (the first run keeps the painting as it came in duel/orig/)
Then run build_oil.py: it writes oil/duel/deck-galley.webp (neutral stern) and cuts the small picture
oil/duel/deck-galley-lion.webp out of duel/orig/ (see DUEL_OVERLAYS there), which the game draws on top
of the stage for a Venetian enemy only.

The lion is taken off by painting the panel's own red lacquer over it (a blur of the lacquer colours
around it, never of the gilding, plus brush grain), and the gilded scroll that already sits at the fore end of the
panel is repeated, mirrored, at the aft end, so the panel carries a plain symmetric scroll ornament.
"""
import os
import shutil
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "duel")
NAME = "deck-galley"
# the lion with its book, inside the red panel, in the 1672 x 941 painting: a polygon that stays clear of the gilt frame
LION_POLY = [(1446, 435), (1458, 402), (1470, 396), (1486, 396), (1494, 391), (1556, 384), (1560, 392), (1557, 404),
             (1552, 416), (1550, 430), (1547, 444), (1546, 451), (1446, 451)]
# the scroll at the fore end of the panel: [x0, y0, x1, y1]; it is mirrored and pasted with its centre at SCROLL_TO
SCROLL = [1415, 422, 1447, 452]
SCROLL_TO = (1522, 437)


def gold(a):
    """Gilding: bright and yellow against the dark red lacquer."""
    r, g, b = [a[..., k].astype(np.int32) for k in range(3)]
    return (g > 62) & (r > 100) & (g - b > 18) & (g * 100 > r * 44)


def main():
    src = os.path.join(BASE, NAME + ".png")
    keep = os.path.join(BASE, "orig", NAME + ".png")
    if not os.path.exists(keep):
        os.makedirs(os.path.dirname(keep), exist_ok=True)
        shutil.copy2(src, keep)
    a = np.asarray(Image.open(keep).convert("RGB")).astype(np.float32)
    H, W = a.shape[:2]
    poly = np.zeros((H, W), np.uint8)
    cv2.fillPoly(poly, [np.array(LION_POLY, np.int32)], 255)
    poly = poly > 0
    # the red lacquer around the lion: not gold (with a margin), not inside the polygon, near it
    near = ndimage.binary_dilation(poly, iterations=14) & ~poly
    red = near & ~ndimage.binary_dilation(gold(a), iterations=3)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red &= (r > g * 1.9) & (r < 150) & (r > 40)                 # lacquer only: no sky, sea or shadowed gilding
    # normalized blur of the lacquer colours fills the polygon (no gold can bleed in); wider blurs reach the middle
    fill = np.zeros_like(a)
    done = np.zeros((H, W), np.float32)
    for sig in (5.0, 10.0, 20.0, 40.0):
        wgt = ndimage.gaussian_filter(red.astype(np.float32), sig)
        f = np.stack([ndimage.gaussian_filter(a[..., k] * red, sig) / np.maximum(wgt, 1e-6) for k in range(3)], axis=-1)
        k = np.clip(wgt / 0.08, 0, 1) * (1 - done)
        fill += f * k[..., None]
        done += k
    fill /= np.maximum(done, 1e-6)[..., None]
    # brush grain like the panel beside it: short strokes along the sheer of the stern
    rng = np.random.default_rng(7)
    n = rng.normal(0, 1, (H, W)).astype(np.float32)
    grain = ndimage.gaussian_filter(n, (0.7, 2.2)) * 16.0 + ndimage.gaussian_filter(n, 5.0) * 26.0
    fill = fill * (1 + grain[..., None] / 100.0)
    # the scroll (gold pixels only, soft edge), mirrored
    x0, y0, x1, y1 = SCROLL
    sc = a[y0:y1, x0:x1][:, ::-1]
    sm = ndimage.gaussian_filter(ndimage.binary_dilation(gold(a[y0:y1, x0:x1])[:, ::-1], iterations=1).astype(np.float32), 0.7)
    cx, cy = SCROLL_TO
    h, w = sm.shape
    X, Y = cx - w // 2, cy - h // 2
    k = sm[..., None]
    fill[Y:Y + h, X:X + w] = fill[Y:Y + h, X:X + w] * (1 - k) + sc * k
    soft = ndimage.gaussian_filter(poly.astype(np.float32), 1.2)
    soft = np.where(ndimage.binary_dilation(poly, iterations=1), np.maximum(soft, poly), 0)[..., None]   # full inside, 1 px soft rim
    res = a * (1 - soft) + fill * soft
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(src)
    print("wrote", os.path.relpath(src))


if __name__ == "__main__":
    main()
