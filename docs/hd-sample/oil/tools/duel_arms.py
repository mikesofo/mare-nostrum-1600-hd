#!/usr/bin/env python3
"""Step R4-2: find the sword arm in the painted fencer poses (test/build tool, not part of the game).

For the windup (1), strike (2) and parry (3) cells of every oil/duel/fencer-*.webp sheet: the blade (the longest
thin grey-metal streak), its hilt end H and tip T, and the shoulder S. build_oil.py stores them in the manifest
as meta.arms = { "1": [Sx, Sy, Hx, Hy, Tx, Ty, r], ... } in cell pixels (r: half width of the sleeve), so the
game can turn the painted arm and blade to the high / mid / low lines of the Fine fencer.

usage: duel_arms.py [sheet.webp ...]  prints the arms; with --show writes /tmp/duel_arms_<name>.png overlays.
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage


def blade(part, cell, wide=0.040):
    """(H, T): hilt end and tip of the blade in one RGBA cell, or None. The tip is the extreme point of the figure
    (rightmost for windup / strike, topmost on the right half for the parry); the thin blade is then followed back,
    column by column (row by row for the parry), until it widens into the guard and the hand."""
    al = part[..., 3] > 90
    h, w = al.shape
    thr = max(10, wide * h)
    if cell == 3:
        sub = al[:, w // 2:]
        ys, xs = np.where(sub)
        i = np.argmin(ys)
        T = np.array([xs[i] + w // 2, ys[i]], np.float32)
        line = lambda k: al[k, :]
        n = h
    else:
        ys, xs = np.where(al[: int(h * 0.75)])
        i = np.argmax(xs)
        T = np.array([xs[i], ys[i]], np.float32)
        line = lambda k: al[:, k]
        n = w
    cur = T[0] if cell == 3 else T[1]
    k = int(T[1] if cell == 3 else T[0])
    step = 1 if cell == 3 else -1
    run_wide = 0
    last = None
    while 0 <= k < n:
        col = line(k)
        lab, m = ndimage.label(col)
        if not m:
            break
        # the run nearest the blade line so far
        best, bd = None, 1e9
        for j in range(1, m + 1):
            idx = np.where(lab == j)[0]
            d = abs((idx[0] + idx[-1]) / 2 - cur)
            if d < bd:
                bd, best = d, idx
        if bd > thr * 1.5:
            break
        L = best[-1] - best[0] + 1
        if L > thr:
            run_wide += 1
            if run_wide >= 3:
                break
        else:
            run_wide = 0
            cur = (best[0] + best[-1]) / 2
            last = k
        k += step
    if last is None:
        return None
    H = np.array([cur, last], np.float32) if cell == 3 else np.array([last, cur], np.float32)
    if np.linalg.norm(T - H) < 0.15 * h:
        return None
    return H, T


def blade_thin(part):
    """Windup: the blade is the longest thin straight streak in the upper part of the figure (its tip is not
    always the rightmost point: the free hand may reach further). (H, T) or None."""
    al = (part[..., 3] > 90).astype(np.float32)
    h, w = al.shape
    mass = ndimage.uniform_filter(al, 13)
    thin = (al > 0) & (mass < 0.36)
    thin[int(h * 0.62):] = False
    lab, n = ndimage.label(ndimage.binary_dilation(thin, iterations=1))
    best = None
    for i in range(1, n + 1):
        ys, xs = np.where((lab == i) & thin)
        if len(xs) < 40:
            continue
        pts = np.stack([xs, ys], 1).astype(np.float32)
        c = pts.mean(0)
        _, sv, vt = np.linalg.svd(pts - c, full_matrices=False)
        d = vt[0]
        proj = (pts - c) @ d
        length = proj.max() - proj.min()
        off = np.abs((pts - c) @ np.array([-d[1], d[0]]))
        if np.percentile(off, 90) > 0.035 * h or length < 0.25 * h:
            continue
        if best is None or length > best[0]:
            best = (length, c + d * proj.min(), c + d * proj.max())
    if not best:
        return None
    _, p0, p1 = best
    return (p0, p1) if p0[0] < p1[0] else (p1, p0)          # the figures face right: the hilt is the left end


def shoulder(cell, part, H, T):
    h = part.shape[0]
    d = (T - H) / (np.linalg.norm(T - H) + 1e-6)
    if cell == 2:                                   # lunge: the arm is straight, in line with the blade
        return H - d * 0.30 * h
    if cell == 1:                                   # windup: the hand is drawn back near the shoulder
        return H + np.array([-0.07, 0.04]) * h
    return H + np.array([-0.13, -0.10]) * h        # parry: hand in front of the chest, shoulder up and back


# Read off the sheets by eye where the windup blade crosses the body (S, H, T in cell pixels)
MANUAL = {
    "northern": {"1": [62, 78, 100, 88, 265, 82]},
    "greek": {"1": [32, 75, 66, 36, 140, 20]},
    "corsair": {"1": [62, 62, 110, 75, 280, 72]},
    "ottoman": {"1": [75, 75, 55, 100, 255, 125]},
    "steppe": {"1": [50, 75, 72, 85, 290, 100]},
}


def arms(sheet_path, cells, group=None):
    a = np.array(Image.open(sheet_path).convert("RGBA"))
    out = {}
    for k in (1, 2, 3):
        x, y, w, h = cells[k][:4]
        part = a[y:y + h, x:x + w]
        b = (blade_thin(part) if k == 1 else None) or blade(part, k) or blade(part, k, 0.060) or blade(part, k, 0.085)
        if not b:
            continue
        H, T = b
        S = shoulder(k, part, H, T)
        r = 0.065 * cells[0][3]
        out[str(k)] = [round(float(v), 1) for v in (S[0], S[1], H[0], H[1], T[0], T[1], r)]
    for k, v in MANUAL.get(group, {}).items():
        out[k] = [float(x) for x in v] + [round(0.065 * cells[0][3], 1)]
    return out


if __name__ == "__main__":
    ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
    s = open(os.path.join(ROOT, "oil", "manifest.js"), encoding="utf-8").read()
    files = json.loads(s[s.index("{"):s.rindex("}") + 1])["files"]
    names = [n for n in files if n.startswith("duel/fencer-")]
    for n in names:
        path = os.path.join(ROOT, "oil", n + ".webp")
        res = arms(path, files[n]["cells"], n.split("-")[1])
        print(n, res)
        if "--show" in sys.argv:
            im = Image.open(path).convert("RGBA")
            d = ImageDraw.Draw(im)
            for k, v in res.items():
                x, y = files[n]["cells"][int(k)][:2]
                S, H, T = (x + v[0], y + v[1]), (x + v[2], y + v[3]), (x + v[4], y + v[5])
                d.line([S, H], fill=(0, 160, 255, 255), width=4)
                d.line([H, T], fill=(255, 0, 0, 255), width=3)
                d.ellipse([S[0] - 6, S[1] - 6, S[0] + 6, S[1] + 6], outline=(0, 200, 0, 255), width=3)
            im.save("/tmp/duel_arms_" + n.split("-")[1] + ".png")
