#!/usr/bin/env python3
"""Paint map views from the game's real data (map-data/*.json, written by extract_map_data.py).

Coastline = the game's coast polygons; relief, biome, sea depth and Baltic ice = the game's own grids
and functions. Only the surface look comes from the painted textures in tex/.
Usage: render_map.py [view ...]   ->  map-out/<view>.jpg (1280x720; candia-page 1920x1080)
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "map-out")
os.makedirs(OUT, exist_ok=True)
FONT_IT = "/usr/share/fonts/eb-garamond/EBGaramond-Italic[wght].ttf"
NIGHT = {"ionian-z2"}
SIZE = {"candia-page": (1920, 1080)}
LABELS_OFF = {"candia-page"}          # the test page draws the game's own HUD and labels on top


def seamless(im):
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    h, w = a.shape[:2]
    wy = 0.5 - 0.5 * np.cos(np.linspace(0, 2 * np.pi, h))
    wx = 0.5 - 0.5 * np.cos(np.linspace(0, 2 * np.pi, w))
    m = np.clip(np.minimum.outer(wy, wx) * 2.2, 0, 1)[..., None]
    return a * m + np.roll(a, (h // 2, w // 2), axis=(0, 1)) * (1 - m)


_TEX = {}


def tex(name):
    if name not in _TEX:
        _TEX[name] = seamless(Image.open(os.path.join(BASE, "tex", name + ".png")))
    return _TEX[name]


def tiled(name, w, h, tile_px, ox=0, oy=0):
    t = Image.fromarray(np.clip(tex(name), 0, 255).astype(np.uint8)).resize((tile_px, tile_px), Image.LANCZOS)
    t = np.asarray(t).astype(np.float32)
    ny, nx = h // tile_px + 2, w // tile_px + 2
    big = np.tile(t, (ny, nx, 1))
    ox, oy = int(ox) % tile_px, int(oy) % tile_px
    return big[oy:oy + h, ox:ox + w]


def fbm(w, h, base, seed, octaves=4):
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cell = max(2, base / (2 ** o))
        g = rng.random((int(h / cell) + 3, int(w / cell) + 3)).astype(np.float32)
        up = np.asarray(Image.fromarray(g).resize((int(g.shape[1] * cell), int(g.shape[0] * cell)), Image.BICUBIC))
        out += up[:h, :w] * amp
        tot += amp
        amp *= 0.5
    return out / tot


def grid(d, key, w, h, nearest=False):
    g = np.asarray(d[key], np.float32).reshape(d["GY"], d["GX"])
    return np.asarray(Image.fromarray(g).resize((w, h), Image.NEAREST if nearest else Image.BICUBIC))


def sstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lum(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def town_marker():
    src = Image.open(os.path.join(BASE, "map", "candia-map-painted.png")).convert("RGB").crop((578, 622, 678, 698))
    w, h = src.size
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.maximum(np.abs(xx - w / 2) / (w / 2), np.abs(yy - h / 2) / (h / 2)) * 0.55 + np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) * 0.45
    a = (sstep(1.0 - r, 0.03, 0.20) * 255).astype(np.uint8)
    out = src.convert("RGBA")
    out.putalpha(Image.fromarray(a))
    return out


def render(name):
    d = json.load(open(os.path.join(BASE, "map-data", name + ".json")))
    w, h = SIZE.get(name, (1280, 720))
    s = w / d["W"]                         # output px per world unit
    f = s / 3.6                            # 1 at game zoom 1 on a 1280 px canvas
    x0, y0 = d["x0"], d["y0"]
    seed = abs(hash(name.split("-")[0])) % 9973
    baltic = bool(d["winter"])
    night = name in NIGHT

    # --- land mask from the game's coast polygons (2x supersampled)
    m = Image.new("L", (w * 2, h * 2), 0)
    dr = ImageDraw.Draw(m)
    for poly in d["polys"]:
        dr.polygon([((px - x0) * s * 2, (py - y0) * s * 2) for px, py in poly], fill=255)
    land = np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    solid = land > 0.5
    d_sea = ndimage.distance_transform_edt(~solid).astype(np.float32)
    d_land = ndimage.distance_transform_edt(solid).astype(np.float32)

    elev = np.maximum(grid(d, "elev", w, h), 0)
    biome = grid(d, "biome", w, h, nearest=True)
    depth = grid(d, "depth", w, h) / 1792.0
    n_low = fbm(w, h, 260 * f, seed + 1)
    n_mid = fbm(w, h, 70 * f, seed + 2)
    n_fine = fbm(w, h, 18 * f, seed + 3, 3)
    tile = int(430 * f ** 0.6)
    ox, oy = x0 * s, y0 * s

    # --- land
    if baltic:
        col = tiled("land-north", w, h, tile, ox, oy)
        col = col * (0.80 + 0.14 * n_low[..., None]) * np.array([0.97, 0.96, 0.93], np.float32)
    else:
        med = tiled("land-med", w, h, tile, ox, oy)
        med = med * np.array([0.95, 0.97, 0.92], np.float32)
        green = tiled("land-green", w, h, tile, ox + 211, oy + 97) * 1.12
        rock = tiled("rock", w, h, tile, ox + 83, oy + 301)
        wood = ndimage.gaussian_filter((biome == 2).astype(np.float32), 22 * f)
        wg = sstep(n_low * 0.7 + n_mid * 0.3 + wood * 0.35 + np.minimum(elev, 1.6) * 0.14, 0.50, 0.72)
        wr = sstep(elev + (n_mid - 0.5) * 1.3 + (n_fine - 0.5) * 0.7, 1.5, 2.3)
        col = med * (1 - wg[..., None]) + green * wg[..., None]
        col = col * (1 - wr[..., None]) + rock * wr[..., None]
    ridge = 1 - np.abs(n_mid - 0.5) * 2
    relief = elev * 1.25 + (n_mid - 0.5) * (0.5 + elev) * 0.6 + ridge * np.minimum(elev, 2.5) * 0.45 + (n_fine - 0.5) * (0.25 + elev * 0.5) * 0.3
    gy, gx = np.gradient(ndimage.gaussian_filter(relief, 1.2 * f))
    shade = np.clip(1 + (gx + gy) * 0.7 * 30 * f, 0.50, 1.42)
    col = col * shade[..., None]
    if baltic:
        col = col * 0.5 + col * shade[..., None] * 0.5
    sand = np.array([226, 205, 160], np.float32) if not baltic else np.array([232, 236, 240], np.float32)
    rim = sstep(4.5 * f - d_land, 0, 4.5 * f) * 0.62
    col = col * (1 - rim[..., None]) + sand * rim[..., None]

    # --- sea
    sea = tiled("sea", w, h, int(520 * f ** 0.6), ox, oy)
    sea = sea * (1.08 - 0.26 * sstep(depth, 0.35, 1.0))[..., None] * np.array([0.88, 0.97, 1.08], np.float32)
    shallow = np.exp(-d_sea / (30 * f))[..., None]
    turq = np.array([62, 138, 140], np.float32) if not baltic else np.array([70, 110, 122], np.float32)
    sea = sea * (1 - 0.62 * shallow) + (turq * (0.75 + 0.5 * lum(sea)[..., None] / 90)) * 0.62 * shallow
    surf = sstep(3.0 * f - d_sea, 0, 2.2 * f) * sstep(n_fine, 0.38, 0.62) * (0.3 if night else 0.85)
    sea = sea * (1 - surf[..., None]) + np.array([240, 240, 228], np.float32) * surf[..., None]

    # --- Baltic ice from the game's getVisualSeaIce
    if baltic:
        ice = grid(d, "ice", w, h)
        itex = tiled("ice", w, h, int(360 * f ** 0.6), ox + 57, oy + 19)
        il = lum(itex) / 255
        itex = itex * np.array([0.90, 0.97, 1.06], np.float32)
        a = sstep(ice + (il - 0.60) * 0.95 + (n_mid - 0.5) * 0.10, 0.44, 0.50)
        a = ndimage.gaussian_filter(a, 0.5)
        edge = np.clip(ndimage.gaussian_filter(a, 2.5 * f) - a, 0, 1)
        sea = sea * (1 - 0.35 * edge[..., None])
        sea = sea * (1 - a[..., None]) + itex * a[..., None]

    img = sea * (1 - land[..., None]) + col * land[..., None]
    # soft dark line just inside the coast keeps the shore readable at any zoom
    line = np.exp(-((d_land - 0.6) ** 2) / (2 * (0.9 * max(1, f)) ** 2)) * solid * (0.62 if baltic else 0.30)
    img = img * (1 - line[..., None]) + np.array([58, 40, 26], np.float32) * line[..., None]

    if night:
        g = img * np.array([0.30, 0.38, 0.60], np.float32) * 1.08 + np.array([4, 7, 16], np.float32)
        glint = sstep(lum(sea) / 255, 0.30, 0.55) * sstep(n_mid, 0.5, 0.7) * (1 - land)
        g = g + glint[..., None] * np.array([34, 44, 62], np.float32)
        img = g

    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert("RGBA")

    # --- towns (placeholder marker cut from the first painted sample) and labels, at the game's positions
    mk = town_marker()
    size = int(52 * s / 3.6)
    for p in d["ports"]:
        tx, ty = ((p["townX"] or p["x"]) - x0) * s, ((p["townY"] or p["y"]) - y0) * s
        t = mk.resize((size, int(size * mk.height / mk.width)), Image.LANCZOS)
        if night:
            arr = np.asarray(t).astype(np.float32)
            arr[..., :3] = arr[..., :3] * np.array([0.34, 0.40, 0.58], np.float32)
            t = Image.fromarray(arr.astype(np.uint8), "RGBA")
        elif baltic:
            arr = np.asarray(t).astype(np.float32)
            grey = lum(arr)[..., None]
            arr[..., :3] = arr[..., :3] * 0.55 + grey * 0.45 + 10
            t = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
        out.alpha_composite(t, (int(tx - t.width / 2), int(ty - t.height / 2)))
        if night:
            glow = Image.new("RGBA", out.size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            rng = np.random.default_rng(len(p["id"]) * 7 + 3)
            for _ in range(9):
                lx, ly = tx + rng.normal(0, size * 0.16), ty + rng.normal(0, size * 0.13)
                r = max(1.2, size * 0.022)
                gd.ellipse((lx - r, ly - r, lx + r, ly + r), fill=(255, 196, 96, 255))
            halo = glow.filter(ImageFilter.GaussianBlur(size * 0.10))
            out.alpha_composite(halo)
            out.alpha_composite(halo)
            out.alpha_composite(glow)
        if name not in LABELS_OFF:
            fs = int(20 * w / 1280)
            font = ImageFont.truetype(FONT_IT, fs)
            try:
                font.set_variation_by_axes([500])
            except Exception:
                pass
            dd = ImageDraw.Draw(out)
            tw = dd.textlength(p["name"], font=font)
            bx, by = tx - tw / 2 - 9, ty - size * 0.62 - fs * 1.5
            bx = min(max(6, bx), w - tw - 24)
            by = max(6, by)
            paper = (232, 220, 194, 255) if not night else (150, 150, 158, 255)
            dd.rectangle((bx, by, bx + tw + 18, by + fs * 1.42), fill=paper, outline=(60, 40, 24, 255), width=1)
            dd.text((bx + 9, by + fs * 0.71), p["name"], font=font, fill=(52, 30, 18, 255), anchor="lm")

    out.convert("RGB").save(os.path.join(OUT, name + ".jpg"), quality=92)
    print(name, out.size, "px/world unit %.2f" % s, "land %.0f%%" % (100 * solid.mean()),
          ("ice %.0f%% of sea" % (100 * (a * ~solid).sum() / max(1, (~solid).sum()))) if baltic else "", "night" if night else "")


names = sys.argv[1:] or [n[:-5] for n in sorted(os.listdir(os.path.join(BASE, "map-data"))) if n.endswith(".json")]
for n in names:
    render(n)
