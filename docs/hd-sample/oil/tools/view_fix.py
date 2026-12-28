#!/usr/bin/env python3
"""Repaint single views of a ship sheet (used to fix in-between views that are not turned enough).

  view_fix.py prep <look> <idx> <dir>      pose guide + the two neighbouring views (full sail) as references
  view_fix.py measure <png> <idx> [full]   heading error in degrees of a one-ship picture (full: sails ignored)
  view_fix.py patch <look> <idx> <full.png> <half.png> <furled.png>
                                           put the three pictures into the sheets of the look (same scale and
                                           place for the three sail states); the old sheets go to sheets2/old/
  view_fix.py mirror <look> <src> [...]    view (8 - src) mod 16 becomes the mirror image of view src
  view_fix.py errors <look>                heading error of the 16 views, from the furled sheets

idx is the view number 0..15 (22.5 degrees each, 0 = east, clockwise). Run inside docs/hd-sample/oil.
"""
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "sheets2")
K_GROUND = 0.78
STATES = ("full", "half", "furled")


def load(path):
    a = np.array(Image.open(path).convert("RGBA"))
    a[a[..., 3] < 24] = 0
    return a


def slots(arr):
    """Label the eight ships of a 3x3 sheet: {slot 0..7 (clockwise from east): mask}. Same rule as build_ships.py."""
    alpha = arr[..., 3] > 60
    lab, n = ndimage.label(ndimage.binary_dilation(alpha, iterations=4))
    sizes = ndimage.sum(alpha, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    big = [int(i) + 1 for i in order[:8]]
    cents = {k: ndimage.center_of_mass(alpha, lab, k) for k in big}
    for i in order[8:]:
        k = int(i) + 1
        if sizes[i] < 30:
            continue
        cy, cx = ndimage.center_of_mass(alpha, lab, k)
        near = min(big, key=lambda b: (cents[b][0] - cy) ** 2 + (cents[b][1] - cx) ** 2)
        if math.hypot(cents[near][0] - cy, cents[near][1] - cx) < 200:
            lab[lab == k] = near
    H, W = alpha.shape
    out = {}
    for k in big:
        ys, xs = np.where((lab == k) & alpha)
        ang = math.degrees(math.atan2(ys.mean() - H / 2, xs.mean() - W / 2)) % 360
        out[int(round(ang / 45)) % 8] = lab == k
    assert len(out) == 8, "sheet does not hold eight ships"
    return out


def sail_mask(a):
    rgb = a[..., :3].astype(np.float32)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    lum = rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114
    m = (a[..., 3] > 120) & (lum > 150) & ((mx - mn) / np.maximum(mx, 1) < 0.38)
    return ndimage.binary_opening(m, iterations=1)


def pca(mask):
    ys, xs = np.where(mask)
    cx, cy = xs.mean(), ys.mean()
    w, vec = np.linalg.eigh(np.cov(np.vstack([xs - cx, ys - cy])))
    return cx, cy, vec[:, 1], math.sqrt(w[1])


def heading_error(mask, idx):
    cx, cy, u, rod = pca(mask)
    th = idx * math.pi / 8
    if u @ np.array([math.cos(th), K_GROUND * math.sin(th)]) < 0:
        u = -u
    return (math.degrees(math.atan2(u[1] / K_GROUND, u[0])) - idx * 22.5 + 540) % 360 - 180


def one_ship(path):
    """Alpha picture of a single ship: keep the biggest blob and what touches it."""
    a = load(path)
    alpha = a[..., 3] > 60
    lab, n = ndimage.label(ndimage.binary_dilation(alpha, iterations=6))
    sizes = ndimage.sum(alpha, lab, range(1, n + 1))
    keep = lab == (int(np.argmax(sizes)) + 1)
    a[~keep] = 0
    return a


def view_of(look, state, idx):
    """Cut view idx out of the sheets of a look."""
    v, k = ("c", (idx - 1) // 2) if idx % 2 else ("a", idx // 2)
    arr = load(os.path.join(SRC, "%s-%s-%s.png" % (look, state, v)))
    m = slots(arr)[k]
    a = arr.copy()
    a[~m] = 0
    ys, xs = np.where(a[..., 3] > 60)
    return a[max(0, ys.min() - 20):ys.max() + 21, max(0, xs.min() - 20):xs.max() + 21]


def clock(idx):
    th = idx * math.pi / 8
    phi = math.degrees(math.atan2(K_GROUND * math.sin(th), math.cos(th))) % 360
    hours = (3 + phi / 30) % 12
    h, mnt = int(hours), int(round((hours - int(hours)) * 60))
    return phi, "%d:%02d" % (h if h else 12, mnt)


def prep(look, idx, out):
    os.makedirs(out, exist_ok=True)
    S = 1024
    im = Image.new("RGB", (S, S), (236, 232, 222))
    d = ImageDraw.Draw(im)
    th = idx * math.pi / 8
    ux, uy = math.cos(th), math.sin(th) * K_GROUND
    vx, vy = -math.sin(th), math.cos(th) * K_GROUND
    L, B, cx, cy = 330, 78, S / 2, S / 2
    pts = []
    for t in np.linspace(0, 2 * math.pi, 90):
        a, b = math.cos(t), math.sin(t)
        a = a if a < 0 else a ** 0.75
        w = B * (1 - 0.55 * max(0, math.cos(t)) ** 2)
        pts.append((cx + ux * L * a + vx * w * b, cy + uy * L * a + vy * w * b))
    d.polygon(pts, fill=(150, 120, 90), outline=(60, 40, 25))
    d.line([(cx - ux * (L + 60), cy - uy * (L + 60)), (cx + ux * (L + 90), cy + uy * (L + 90))], fill=(40, 30, 20), width=8)
    tip = (cx + ux * (L + 90), cy + uy * (L + 90))
    d.ellipse([tip[0] - 26, tip[1] - 26, tip[0] + 26, tip[1] + 26], fill=(220, 30, 30))
    for f in (-0.45, 0.05, 0.5):                                   # three mast stubs: they stay upright on the screen
        mx, my = cx + ux * L * f, cy + uy * L * f
        d.line([(mx, my), (mx, my - 150)], fill=(90, 60, 35), width=12)
    im.save(os.path.join(out, "guide.png"))
    for nm, j in (("prev", (idx - 1) % 16), ("next", (idx + 1) % 16)):
        a = view_of(look, "full", j)
        h, w = a.shape[:2]
        side = max(h, w) + 40
        t = Image.new("RGBA", (side, side), (236, 232, 222, 255))
        t.alpha_composite(Image.fromarray(a, "RGBA"), ((side - w) // 2, (side - h) // 2))
        t.convert("RGB").resize((768, 768), Image.LANCZOS).save(os.path.join(out, nm + ".png"))
    phi, hhmm = clock(idx)
    print(look, idx, "screen angle %.1f" % phi, "clock", hhmm)


def rod_target(look, idx):
    """Expected PCA length of view idx: smooth two-theta fit through the eight even views (furled)."""
    th, rods = [], []
    for j in range(0, 16, 2):
        a = view_of(look, "furled", j)
        th.append(j * math.pi / 8)
        rods.append(pca(a[..., 3] > 100)[3])
    th = np.array(th)
    A = np.vstack([np.ones(8), np.cos(2 * th), np.sin(2 * th)]).T
    c = np.linalg.lstsq(A, np.array(rods), rcond=None)[0]
    t = idx * math.pi / 8
    return float(c @ np.array([1, math.cos(2 * t), math.sin(2 * t)]))


def sheet_path(look, st, idx):
    return os.path.join(SRC, "%s-%s-%s.png" % (look, st, "c" if idx % 2 else "a"))


def keep_old(path):
    os.makedirs(os.path.join(SRC, "old"), exist_ok=True)
    keep = os.path.join(SRC, "old", os.path.basename(path))
    if not os.path.exists(keep):
        shutil.copy(path, keep)


def anchor(arr, mask):
    ys, xs = np.where(mask & (arr[..., 3] > 60))
    return (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2


def put(look, idx, pics):
    """Replace view idx in the three sheets. pics = {state: (RGBA array, anchor x, anchor y)}; the anchor of
    every state lands on the middle of the old furled ship, so the three sail states stay in register.
    If the new ship would touch a neighbour, it is pushed outward along its ring direction."""
    k = idx // 2
    old = load(sheet_path(look, "furled", idx))
    ox, oy = anchor(old, slots(old)[k])
    ring = math.radians(k * 45)
    base = {}
    for st in STATES:
        arr = load(sheet_path(look, st, idx))
        arr[ndimage.binary_dilation(slots(arr)[k], iterations=3)] = 0
        base[st] = arr
    for push in range(0, 200, 20):
        out, ok = {}, True
        for st in STATES:
            sheet = Image.fromarray(base[st], "RGBA")
            a, ax, ay = pics[st]
            x = int(round(ox - ax + push * (0 if abs(math.cos(ring)) < 0.3 else math.copysign(1, math.cos(ring)))))
            y = int(round(oy - ay + push * (0 if abs(math.sin(ring)) < 0.3 else math.copysign(1, math.sin(ring)))))
            layer = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
            layer.paste(Image.fromarray(a, "RGBA"), (x, y))
            if np.array(layer)[..., 3].sum() < a[..., 3].sum() * 0.999:      # part of the ship fell off the sheet
                ok = False
                break
            sheet.alpha_composite(layer)
            out[st] = sheet
            try:
                slots(np.array(sheet))
            except AssertionError:
                ok = False
                break
        if ok:
            for st in STATES:
                keep_old(sheet_path(look, st, idx))
                out[st].save(sheet_path(look, st, idx))
            if push:
                print("   pushed outward by", push, "px")
            return
    raise SystemExit("no room for view %d of %s" % (idx, look))


def patch(look, idx, files):
    """Put three one-ship pictures (full, half, furled) into the sheets as view idx."""
    new = {st: one_ship(f) for st, f in zip(STATES, files)}
    cx, cy, u, rod = pca(new["furled"][..., 3] > 100)
    sc = rod_target(look, idx) / rod
    fy, fx = np.where(new["furled"][..., 3] > 60)
    ax, ay = (fx.min() + fx.max()) / 2 * sc, (fy.min() + fy.max()) / 2 * sc
    pics = {}
    for st in STATES:
        a = new[st]
        im = Image.fromarray(a, "RGBA").convert("RGBa")
        im = im.resize((round(a.shape[1] * sc), round(a.shape[0] * sc)), Image.LANCZOS).convert("RGBA")
        pics[st] = (np.array(im), ax, ay)
    put(look, idx, pics)
    print("patched", look, idx, "scale %.3f" % sc)


def mirror(look, pairs):
    """pairs of (source view, target view = (8 - source) mod 16): the target becomes the mirror image of the
    source. Used where a painted view shows the ship the wrong way round or not turned enough."""
    todo = []
    for src in pairs:
        dst = (8 - src) % 16
        assert dst % 2 == src % 2
        pics = {}
        f = load(sheet_path(look, "furled", src))
        ax, ay = anchor(f, slots(f)[src // 2])
        for st in STATES:
            arr = load(sheet_path(look, st, src))
            arr[~slots(arr)[src // 2]] = 0
            pics[st] = (np.ascontiguousarray(arr[:, ::-1]), arr.shape[1] - 1 - ax, ay)
        todo.append((dst, pics))
    for dst, pics in todo:
        put(look, dst, pics)
        print("mirrored", look, (8 - dst) % 16, "->", dst)


def errors(look):
    return [round(heading_error(view_of(look, "furled", i)[..., 3] > 100, i)) for i in range(16)]


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "prep":
        prep(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    elif cmd == "measure":
        a = one_ship(sys.argv[2])
        full = len(sys.argv) > 4
        m = (a[..., 3] > 100) & (~sail_mask(a) if full else True)
        frac = float((a[..., 3] > 100).mean())
        print("%.1f" % heading_error(m, int(sys.argv[3])), "opaque %.2f" % frac)
    elif cmd == "patch":
        patch(sys.argv[2], int(sys.argv[3]), sys.argv[4:7])
    elif cmd == "mirror":
        mirror(sys.argv[2], [int(v) for v in sys.argv[3:]])
    elif cmd == "errors":
        print(sys.argv[2], errors(sys.argv[2]))
