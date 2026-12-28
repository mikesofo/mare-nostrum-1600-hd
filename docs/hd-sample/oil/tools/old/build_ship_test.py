#!/usr/bin/env python3
"""Build the assets for docs/hd-sample/oil/ship-test.html (a stand-alone test, not part of the game).

Inputs (all under docs/hd-sample/oil/):
  sheets/<ship>-8a.png   eight painted oblique views, main compass headings (3x3 layout, centre empty)
  sheets/<ship>-8c.png   the same sheet with every ship turned 22.5 deg clockwise in place (in-between headings)
  map/candia-map-painted.png, map/game-terrain.png, map/game-hud.png
  galley.png             side view; its Venetian banner is cropped for the flag sprite
Outputs: ship-test-assets/{galleon,galley}-{1x,2x}.png, flag-{1x,2x}.png, map.jpg, hud.png, meta.js
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageChops, ImageEnhance
from scipy import ndimage

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "ship-test-assets")
os.makedirs(OUT, exist_ok=True)

# Hull length on the map at 1280x720, 25% larger than the game's current sprites (51 / 45 px).
TARGET = {"galleon": 64, "galley": 56}
OUTLINE = (34, 22, 16)
# Painted map -> game geography (1280x720 px): game = painted * FIT_S + (FIT_TX, FIT_TY). Found by a mask search.
FIT_S, FIT_TX, FIT_TY = 1.09, -64, 40


def clean(im):
    a = np.array(im.convert("RGBA"))
    a[a[..., 3] < 24] = 0
    return Image.fromarray(a, "RGBA")


def slice_sheet(path, odd):
    """Return {heading index 0..15: RGBA crop}. Index k = k * 22.5 deg clockwise from east (screen coords).

    Both sheets use the 3x3 layout. In the main sheet the ship at position angle p sails towards p;
    in the in-between sheet (odd=True) the ship at the same position sails towards p + 22.5 deg."""
    im = clean(Image.open(path))
    arr = np.array(im)
    alpha = arr[..., 3] > 60
    lab, n = ndimage.label(ndimage.binary_dilation(alpha, iterations=4))
    sizes = ndimage.sum(alpha, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    big = [int(i) + 1 for i in order[:8]]
    cents = {k: ndimage.center_of_mass(alpha, lab, k) for k in big}
    # loose fragments join the nearest ship if close, otherwise they are dropped
    for i in order[8:]:
        k = int(i) + 1
        if sizes[i] < 40:
            continue
        cy, cx = ndimage.center_of_mass(alpha, lab, k)
        near = min(big, key=lambda b: (cents[b][0] - cy) ** 2 + (cents[b][1] - cx) ** 2)
        if math.hypot(cents[near][0] - cy, cents[near][1] - cx) < 190:
            lab[lab == k] = near
    H, W = alpha.shape
    out = {}
    for k in big:
        ys, xs = np.where((lab == k) & alpha)
        ang = math.degrees(math.atan2(ys.mean() - H / 2, xs.mean() - W / 2)) % 360
        idx = (int(round(ang / 45)) % 8) * 2 + (1 if odd else 0)
        piece = arr.copy()
        piece[lab != k] = 0
        out[idx] = Image.fromarray(piece, "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    want = set(range(1, 16, 2)) if odd else set(range(0, 16, 2))
    assert set(out) == want, (path, sorted(out))
    return out


def resized(im, f):
    w, h = max(1, round(im.width * f)), max(1, round(im.height * f))
    return im.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")


def outlined(im, px):
    """Thin dark outline around the silhouette, then the sprite on top."""
    pad = px + 1
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(im, (pad, pad))
    a = np.array(big.getchannel("A"))
    solid = a > 100
    ring = ndimage.binary_dilation(solid, structure=ndimage.generate_binary_structure(2, 2), iterations=px)
    ol = np.zeros(a.shape + (4,), np.uint8)
    ol[..., :3] = OUTLINE
    ol[..., 3] = np.where(ring, 225, 0)
    res = Image.fromarray(ol, "RGBA")
    res.alpha_composite(big)
    return res


def area_root(im):
    return math.sqrt((np.array(im.getchannel("A")) > 100).sum())


def build_ship(name):
    a = slice_sheet(os.path.join(BASE, "sheets", f"{name}-8a.png"), odd=False)
    b = slice_sheet(os.path.join(BASE, "sheets", f"{name}-8c.png"), odd=True)
    f_a = TARGET[name] / a[0].width
    f_b = f_a * np.mean([area_root(v) for v in a.values()]) / np.mean([area_root(v) for v in b.values()])
    views = {k: (a[k], f_a) for k in a}
    views.update({k: (b[k], f_b) for k in b})
    meta = {"len": TARGET[name]}
    for m in (1, 2):
        sprites, pivots, anchors = [], [], []
        for k in range(16):
            src, f = views[k]
            spr = outlined(resized(src, f * m), m)
            al = np.array(spr.getchannel("A")).astype(float)
            ys, xs = np.mgrid[0:al.shape[0], 0:al.shape[1]]
            px, py = (xs * al).sum() / al.sum(), (ys * al).sum() / al.sum()
            # flag anchor: the highest painted point near the middle of the ship (a mast head)
            solid = al > 120
            win = np.abs(xs - px) <= 0.13 * TARGET[name] * m
            rows = np.where((solid & win).any(axis=1))[0]
            top = rows.min()
            ax = xs[top][(solid & win)[top]].mean()
            sprites.append(spr)
            pivots.append((px, py))
            anchors.append((ax - px, top - py))
        ext = max(max(px, s.width - px, py, s.height - py) for s, (px, py) in zip(sprites, pivots))
        if m == 1:
            cell1 = int(math.ceil(ext * 2 / 4) * 4) + 8
        cell = cell1 * m                      # the 2x atlas uses exactly twice the 1x cell
        assert ext * 2 <= cell, (name, m, ext, cell)
        atlas = Image.new("RGBA", (cell * 16, cell), (0, 0, 0, 0))
        for k, (s, (px, py)) in enumerate(zip(sprites, pivots)):
            atlas.alpha_composite(s, (k * cell + round(cell / 2 - px), round(cell / 2 - py)))
        atlas.save(os.path.join(OUT, f"{name}-{m}x.png"), optimize=True)
        if m == 1:
            meta["cell"] = cell
            meta["anchors"] = [[round(x, 1), round(y, 1)] for x, y in anchors]
    return meta


def build_flag():
    im = clean(Image.open(os.path.join(BASE, "galley.png"))).crop((120, 122, 520, 398))
    arr = np.array(im)
    lab, n = ndimage.label(arr[..., 3] > 80)
    keep = 1 + int(np.argmax(ndimage.sum(arr[..., 3] > 80, lab, range(1, n + 1))))
    arr[lab != keep] = 0
    im = Image.fromarray(arr, "RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    rgb = ImageEnhance.Color(im.convert("RGB")).enhance(1.35)
    rgb = ImageEnhance.Brightness(rgb).enhance(1.15)
    im = Image.merge("RGBA", (*rgb.split(), im.getchannel("A")))
    meta = {}
    for m in (1, 2):
        f = 13 * m / im.height
        s = outlined(resized(im, f), m)
        s.save(os.path.join(OUT, f"flag-{m}x.png"), optimize=True)
        if m == 1:
            meta = {"w": s.width, "h": s.height}
    return meta


def build_map():
    src = Image.open(os.path.join(BASE, "map", "candia-map-painted.png")).convert("RGB")
    sw, sh = src.size
    k = 1.5                                   # output 1920x1080
    kx, ky = sw / 1280, sh / 720
    pad = int(math.ceil(max(0, FIT_TY) / FIT_S * ky)) + 4
    a = np.array(src)
    a = np.concatenate([a[pad:0:-1], a], axis=0)   # mirror a strip of sea above the top edge
    src = Image.fromarray(a)
    coef = (kx / (k * FIT_S), 0, -FIT_TX * kx / FIT_S, 0, ky / (k * FIT_S), -FIT_TY * ky / FIT_S + pad)
    out = src.transform((1920, 1080), Image.AFFINE, coef, resample=Image.BICUBIC)
    out.save(os.path.join(OUT, "map.jpg"), quality=90)
    # how well the painted coast follows the game's coast
    g = np.array(Image.open(os.path.join(BASE, "map", "game-terrain.png")).convert("RGB")).astype(int)
    p = np.array(out.resize((1280, 720), Image.LANCZOS)).astype(int)
    gl = (g[..., 2] - g[..., 0]) < 25
    pl = ndimage.binary_opening((p[..., 0] - p[..., 2]) > 25, iterations=2)
    iou = (gl & pl).sum() / (gl | pl).sum()
    # sea mask (both agree it is sea), used only to keep the demo ships off the land
    return {"coastOverlap": round(float(iou), 3)}


def build_hud():
    on = Image.open(os.path.join(BASE, "map", "game-hud.png")).convert("RGB")
    off = Image.open(os.path.join(BASE, "map", "game-terrain.png")).convert("RGB")
    diff = np.array(ImageChops.difference(on, off)).sum(axis=2) > 0
    mask = ndimage.binary_fill_holes(ndimage.binary_closing(diff, iterations=2))
    rgba = np.dstack([np.array(on), np.where(mask, 255, 0).astype(np.uint8)])
    Image.fromarray(rgba, "RGBA").save(os.path.join(OUT, "hud.png"), optimize=True)


meta = {"galleon": build_ship("galleon"), "galley": build_ship("galley"), "flag": build_flag(), "map": build_map()}
build_hud()
with open(os.path.join(OUT, "meta.js"), "w") as fh:
    fh.write("// Generated by tools/build_ship_test.py\nwindow.SHIP_TEST_META = " + json.dumps(meta) + ";\n")
print(json.dumps(meta))
