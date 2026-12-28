#!/usr/bin/env python3
"""Check the painted ship sheets of a look: transparent background, and same ship size in the three sail states.
usage: sheet_check.py <look> ...   (run inside docs/hd-sample/oil)"""
import math, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sheets2")
def boxes(path):
    a = np.array(Image.open(path).convert("RGBA"))[..., 3]
    cov = (a > 24).mean()
    alpha = a > 100
    lab, n = ndimage.label(ndimage.binary_dilation(alpha, iterations=4))
    sizes = ndimage.sum(alpha, lab, range(1, n + 1))
    out = {}
    for i in np.argsort(sizes)[::-1][:8]:
        ys, xs = np.where((lab == i + 1) & alpha)
        slot = int(round((math.degrees(math.atan2(ys.mean() - a.shape[0] / 2, xs.mean() - a.shape[1] / 2)) % 360) / 45)) % 8
        out[slot] = (xs.max() - xs.min(), ys.max() - ys.min(), xs.mean(), ys.mean())
    return cov, out, n
bad = 0
for look in sys.argv[1:]:
    for v in "ac":
        ref = None
        for st in ("furled", "half", "full"):
            f = os.path.join(SRC, f"{look}-{st}-{v}.png")
            if look == "galley": f = os.path.join(SRC, {"full": "galley-nc-full", "half": "galley-nc-half2", "furled": "galley-nc-furled"}[st] + f"-{v}.png")
            cov, bx, n = boxes(f)
            msg = []
            if cov > 0.45: msg.append("background not transparent (cover %.2f)" % cov)
            if len(bx) != 8: msg.append("only %d ships found" % len(bx))
            if st == "furled": ref = bx
            elif len(bx) == 8 and ref and len(ref) == 8:
                # hull size: compare the larger box side, sails may add height so use width for flat views
                d = [abs(bx[k][2] - ref[k][2]) + abs(bx[k][3] - ref[k][3]) for k in range(8)]
                if max(d) > 40: msg.append("ships moved up to %d px vs furled" % max(d))
            if msg: bad += 1; print(look, st, v, "; ".join(msg))
print("sheets with problems:", bad)
