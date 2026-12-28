#!/usr/bin/env python3
"""Step R4-1: take foreign symbols off the generic harbour paintings (test/build tool, not part of the game).

usage: port_fix.py            rewrites docs/hd-sample/oil/ports/port-<name>.png in place (keeps a copy in ports/orig/)
Then run build_oil.py to write oil/ports/*.webp again.

1. LIONS: the carved winged lion of St Mark sits on the bastion of every harbour painting. It is kept on the
   two Venetian landmarks (landmark-venezia, landmark-candia) and replaced by plain masonry elsewhere,
   cloned from the same wall (the shift with the closest colour, brightness matched, soft edge).
2. SKYLINE: CLONES lists hand-placed rectangles (dst <- src) that paint domed mosques and minarets out of
   non-Ottoman skylines with sky and roofs from the same picture.
"""
import os
import shutil
import numpy as np
from PIL import Image
from scipy import ndimage

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ports")

# [x0, y0, x1, y1] of the lion panel (with its small pediment) in the 2172 x 724 source picture
LIONS = {
    "barbary-large": [1703, 353, 1780, 400], "barbary-small": [1586, 369, 1653, 415],
    "greek-large": [1632, 358, 1694, 404], "greek-small": [1700, 377, 1777, 432],
    "iberian-large": [1805, 357, 1873, 415], "iberian-small": [1653, 365, 1727, 421],
    "northern-large": [1743, 352, 1817, 404], "northern-small": [1660, 352, 1746, 411],
    "ottoman-large": [1762, 353, 1838, 402], "ottoman-small": [1623, 347, 1724, 415],
    "river-med": [1630, 346, 1684, 391],
    # venetian-* also stand for Genoa, Spain, France, Papal States ... (the flag shows the owner)
    "venetian-large": [1660, 370, 1725, 420], "venetian-small": [1590, 380, 1683, 438],
}
# Narrow gate towers have too little wall beside the panel to clone from: there the carving inside the frame
# is smoothed into a blank stone plaque instead ([x0, y0, x1, y1] of the inside of the frame).
PLAQUES = {"river-med": [1637, 352, 1679, 385]}
# name -> list of (dst [x0, y0, x1, y1], src offset [dx, dy]); filled in after looking at the pictures
CLONES = {
    # London & co.: the domed mosque with two minarets (and a small domed hall) -> cloud from higher up
    "northern-large": [([1080, 232, 1295, 328], [0, -96], 16)],
    # Italian and Spanish towns: domed mosque with three minarets on the hillside -> the hills to its right
    "venetian-large": [([770, 292, 950, 368], [182, 0], 6)],
    # Greek towns: two minarets -> the mountains beside them (the domed church stays)
    "greek-large": [([648, 238, 670, 330], [-26, 0], 5), ([760, 220, 782, 322], [-26, 0], 5)],
}


def feather(h, w, r):
    m = np.zeros((h + 2 * r, w + 2 * r), np.float32)
    m[r:r + h, r:r + w] = 1
    return ndimage.gaussian_filter(m, r / 2.0)


def paste(a, x0, y0, x1, y1, sx, sy, r=6, match=True):
    """Copy a[y0+sy.., x0+sx..] onto the rectangle with a soft edge of r px, brightness matched to its ring."""
    X0, Y0, X1, Y1 = x0 - r, y0 - r, x1 + r, y1 + r
    dst = a[Y0:Y1, X0:X1].astype(np.float32)
    src = a[Y0 + sy:Y1 + sy, X0 + sx:X1 + sx].astype(np.float32)
    if match:
        ring = np.ones(dst.shape[:2], bool)
        ring[r * 2:-r * 2, r * 2:-r * 2] = False
        k = (dst[ring].mean(0) + 1) / (src[ring].mean(0) + 1)
        src = np.clip(src * k, 0, 255)
    m = feather(y1 - y0, x1 - x0, r)[..., None]
    a[Y0:Y1, X0:X1] = (src * m + dst * (1 - m)).astype(np.uint8)


def mirror_fill(a, x0, y0, x1, y1, r=6):
    """Fill the rectangle with the wall on both sides reflected inwards (left half from the left, right half
    from the right), so the masonry courses run on and there is no edge; the two halves meet softly in the middle."""
    w, h = x1 - x0, y1 - y0
    hw = (w + 1) // 2 + r
    Y0, Y1 = y0 - r, y1 + r
    left = a[Y0:Y1, x0 - hw:x0][:, ::-1].astype(np.float32)        # reflected about x0
    right = a[Y0:Y1, x1:x1 + hw][:, ::-1].astype(np.float32)       # reflected about x1
    fill = np.zeros((Y1 - Y0, w, 3), np.float32)
    t = np.clip((np.arange(w) - (w / 2 - r)) / (2 * r), 0, 1)[None, :, None]   # 0 left .. 1 right
    L = left[:, :w] if left.shape[1] >= w else np.concatenate([left, left[:, ::-1]], 1)[:, :w]
    R = right[:, ::-1][:, -w:] if right.shape[1] >= w else np.concatenate([right[:, ::-1], right], 1)[:, -w:]
    fill = L * (1 - t) + R * t
    dst = a[Y0:Y1, x0:x1].astype(np.float32)
    m = np.ones((Y1 - Y0, w), np.float32)
    m[:r] *= np.linspace(0, 1, r)[:, None]
    m[-r:] *= np.linspace(1, 0, r)[:, None]
    m = m[..., None]
    a[Y0:Y1, x0:x1] = (fill * m + dst * (1 - m)).astype(np.uint8)


def blank_plaque(a, x0, y0, x1, y1, r=3):
    """Smooth the inside of a carved frame into plain dressed stone: a vertical blend of the rows just above and
    below it, with the fine grain of the stone kept as low-contrast noise."""
    rng = np.random.default_rng(7)
    top = a[y0 - 4:y0, x0:x1].astype(np.float32).mean(0)
    bot = a[y1:y1 + 4, x0:x1].astype(np.float32).mean(0)
    h = y1 - y0
    t = np.linspace(0, 1, h)[:, None, None]
    fill = top[None] * (1 - t) + bot[None] * t
    fill = ndimage.gaussian_filter(fill, (2, 6, 0))
    grain = ndimage.gaussian_filter(rng.normal(0, 1, (h, x1 - x0)), 0.8)[..., None] * 6
    fill = np.clip(fill + grain, 0, 255)
    m = feather(h - 2 * r, x1 - x0 - 2 * r, r)[..., None]
    m = np.pad(m, ((0, max(0, h - m.shape[0])), (0, max(0, x1 - x0 - m.shape[1])), (0, 0)))[:h, :x1 - x0]
    dst = a[y0:y1, x0:x1].astype(np.float32)
    a[y0:y1, x0:x1] = (fill * m + dst * (1 - m)).astype(np.uint8)


def best_shift(a, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    ring = np.concatenate([a[y0 - 10:y0, x0:x1].reshape(-1, 3), a[y1:y1 + 10, x0:x1].reshape(-1, 3),
                           a[y0:y1, x0 - 10:x0].reshape(-1, 3), a[y0:y1, x1:x1 + 10].reshape(-1, 3)]).astype(np.float32)
    ref, refsd = ring.mean(0), ring.std(0).mean()
    best = None
    cands = [(d, 0) for d in range(w + 8, w + 70, 2)] + [(-d, 0) for d in range(w + 8, w + 70, 2)] + \
            [(0, d) for d in range(h + 6, h + 40, 2)]
    for sx, sy in cands:
        if x0 + sx - 8 < 0 or x1 + sx + 8 > a.shape[1] or y1 + sy + 8 > a.shape[0]:
            continue
        p = a[y0 + sy - 6:y1 + sy + 6, x0 + sx - 6:x1 + sx + 6].reshape(-1, 3).astype(np.float32)
        score = np.abs(p.mean(0) - ref).sum() + abs(p.std(0).mean() - refsd) * 1.5 + abs(sx) * 0.02
        if best is None or score < best[0]:
            best = (score, sx, sy)
    return best[1], best[2]


def main():
    orig = os.path.join(BASE, "orig")
    os.makedirs(orig, exist_ok=True)
    for name in sorted(set(LIONS) | set(CLONES)):
        src = os.path.join(BASE, "port-" + name + ".png")
        keep = os.path.join(orig, "port-" + name + ".png")
        if not os.path.exists(keep):
            shutil.copy2(src, keep)
        a = np.array(Image.open(keep).convert("RGB"))
        if name in PLAQUES:
            blank_plaque(a, *PLAQUES[name])
            print(name, "lion -> blank plaque")
        elif name in LIONS:
            x0, y0, x1, y1 = LIONS[name]
            x0, y0, x1, y1 = x0 - 6, y0 - (3 if name.startswith("river") else 12), x1 + 6, y1 + 6
            mirror_fill(a, x0, y0, x1, y1, r=6)
            print(name, "lion -> plain masonry")
        for (x0, y0, x1, y1), (sx, sy), r in CLONES.get(name, []):
            paste(a, x0, y0, x1, y1, sx, sy, r=r, match=True)
        Image.fromarray(a).save(src)


if __name__ == "__main__":
    main()
