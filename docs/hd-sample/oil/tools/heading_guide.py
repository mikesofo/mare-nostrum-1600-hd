#!/usr/bin/env python3
"""Draw the heading guide for the second ship sheet (views turned 22.5 degrees): eight hull outlines in a
3x3 ring, each with a red bow, at the exact headings wanted. Given to the image model as a reference.
Also: `heading_guide.py check <sheet.png> a|c` prints the heading error of each ship of a sheet in degrees."""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

K_GROUND = 0.78
S = 1254


def guide(odd, path):
    im = Image.new("RGB", (S, S), (236, 232, 222))
    d = ImageDraw.Draw(im)
    R = S * 0.32
    for k in range(8):
        pos = math.radians(k * 45)
        cx = S / 2 + R * (0 if abs(math.cos(pos)) < 0.3 else math.copysign(1, math.cos(pos)))   # 3x3 grid cells
        cy = S / 2 + R * (0 if abs(math.sin(pos)) < 0.3 else math.copysign(1, math.sin(pos)))
        th = math.radians(k * 45 + (22.5 if odd else 0))
        ux, uy = math.cos(th), math.sin(th) * K_GROUND
        vx, vy = -math.sin(th), math.cos(th) * K_GROUND
        L, B = 135, 32
        pts = []
        for t in np.linspace(0, 2 * math.pi, 60):
            a, b = math.cos(t), math.sin(t)
            a = a if a < 0 else a ** 0.75                      # blunt stern, pointed bow
            w = B * (1 - 0.55 * max(0, math.cos(t)) ** 2)
            pts.append((cx + ux * L * a + vx * w * b, cy + uy * L * a + vy * w * b))
        d.polygon(pts, fill=(150, 120, 90), outline=(60, 40, 25))
        d.line([(cx - ux * L, cy - uy * L), (cx + ux * (L + 34), cy + uy * (L + 34))], fill=(40, 30, 20), width=5)
        tip = (cx + ux * (L + 34), cy + uy * (L + 34))
        d.ellipse([tip[0] - 15, tip[1] - 15, tip[0] + 15, tip[1] + 15], fill=(220, 30, 30))
    im.save(path)


def check(path, odd):
    a = np.array(Image.open(path).convert("RGBA"))
    alpha = a[..., 3] > 100
    lab, n = ndimage.label(ndimage.binary_dilation(alpha, iterations=4))
    sizes = ndimage.sum(alpha, lab, range(1, n + 1))
    big = [int(i) + 1 for i in np.argsort(sizes)[::-1][:8]]
    out = {}
    for k in big:
        ys, xs = np.where((lab == k) & alpha)
        slot = int(round((math.degrees(math.atan2(ys.mean() - a.shape[0] / 2, xs.mean() - a.shape[1] / 2)) % 360) / 45)) % 8
        w, vec = np.linalg.eigh(np.cov(np.vstack([xs - xs.mean(), ys - ys.mean()])))
        u = vec[:, 1]
        th = math.radians(slot * 45 + (22.5 if odd else 0))
        if u @ np.array([math.cos(th), K_GROUND * math.sin(th)]) < 0:
            u = -u
        out[slot] = round((math.degrees(math.atan2(u[1] / K_GROUND, u[0])) - math.degrees(th) + 540) % 360 - 180)
    return [out.get(i) for i in range(8)]


if __name__ == "__main__":
    if sys.argv[1] == "check":
        print(sys.argv[2], check(sys.argv[2], sys.argv[3] == "c"))
    else:
        guide(False, sys.argv[1] + "-a.png")
        guide(True, sys.argv[1] + "-c.png")
