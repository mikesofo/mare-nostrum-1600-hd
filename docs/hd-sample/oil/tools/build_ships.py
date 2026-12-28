#!/usr/bin/env python3
"""Build the ship atlases for the test pages (ship-test.html, battle-test.html). Not part of the game.

Per ship: 16 headings x 5 layers in one WebP atlas
  row 0 full sail, row 1 half sail, row 2 furled, row 3 sails only (full), row 4 sails only (half).
Rows 3-4 are redrawn slightly enlarged on top of rows 0-1 at run time to make the canvas swell.
Oars, flag, outline, shadow and wake are drawn by code at run time, so they cost no bytes.

All views of a ship share one pivot rule, one hull length model and one brightness, so the ship does
not jump when the heading changes. Writes ship-test-assets/{galleon,galley,brigantine}.webp, flags.webp, sea.jpg,
ships-meta.js and prints the file sizes used in the size report.
"""
import io
import json
import math
import os

import numpy as np
from PIL import Image
from scipy import ndimage

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "sheets2")
OUT = os.path.join(BASE, "ship-test-assets")
os.makedirs(OUT, exist_ok=True)

K_GROUND = 0.78          # screen foreshortening of the sea plane (camera about 55 deg above the horizon)
SHIPS = {
    # atlasLen: hull length in atlas px; mapLen / battleLen: hull length in logical px on a 1280x720 canvas
    "galleon": {"atlasLen": 250, "mapLen": 64, "battleLen": 124,
                "sheets": {"full": "galleon-full", "half": "galleon-half", "furled": "galleon-furled"}},
    "galley": {"atlasLen": 194, "mapLen": 56, "battleLen": 97,
               "sheets": {"full": "galley-nc-full", "half": "galley-nc-half2", "furled": "galley-nc-furled"}},
    # Mediterranean brigantine: clearly smaller than the galley (about three quarters of its length)
    "brigantine": {"atlasLen": 150, "mapLen": 42, "battleLen": 72,
                   "sheets": {"full": "brigantine-full", "half": "brigantine-half", "furled": "brigantine-furled"}},
}
# Step O2: the other looks. atlasLen is about 4.4 px per unit of the game's own look length
# (hullLen + ramLen / beakLen + bowspritLen, in G2A_REF_PX units); sheets are <look>-{full,half,furled}-{a,c}.png
for _name, _len in (("carrack", 213), ("hulk", 193), ("fluyt", 194), ("bertone", 190), ("pinnace", 165), ("polacca", 177),
                    ("galliot", 151), ("bracera", 106), ("chaika", 127), ("karamursel", 156), ("sayka", 132), ("buss", 128),
                    # R3-1: galleass (54.3 units), great galleon (the galleon x 1.18, capped for size), lateen caravel (32.6 units)
                    ("galleass", 238), ("galleon_great", 270), ("caravel", 143)):
    if os.path.exists(os.path.join(SRC, _name + "-furled-c.png")):
        SHIPS[_name] = {"atlasLen": _len, "mapLen": round(_len * 0.28), "battleLen": round(_len * 0.5),
                        "sheets": {st: _name + "-" + st for st in ("full", "half", "furled")}}
STATES = ["full", "half", "furled"]


def load(path):
    a = np.array(Image.open(path).convert("RGBA"))
    a[a[..., 3] < 24] = 0
    return a


def slots(arr):
    """Label the eight ships of a 3x3 sheet. Returns {slot 0..7 (clockwise from east): label mask}."""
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
    assert len(out) == 8
    return out


def lum(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def sail_mask(a):
    rgb = a[..., :3].astype(np.float32)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    m = (a[..., 3] > 120) & (lum(rgb) > 150) & ((mx - mn) / np.maximum(mx, 1) < 0.38)
    m = ndimage.binary_opening(m, iterations=1)
    lab, n = ndimage.label(m)
    if n:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        keep = [i + 1 for i, s in enumerate(sizes) if s > 0.004 * (a[..., 3] > 120).sum()]
        m = np.isin(lab, keep)
    return m


def register(ref, img):
    """Shift (dx, dy) that best lays img on ref, judged on the hull (lower half, non-sail pixels)."""
    h = ref.shape[0]
    lo = np.zeros(ref.shape[:2], bool)
    lo[int(h * 0.45):] = True
    best, bd = (0, 0), 1e18
    r = ref[..., :3].astype(np.float32)
    rm = (ref[..., 3] > 150) & lo & ~sail_mask(ref)
    im_ok = (img[..., 3] > 150) & ~sail_mask(img)
    for dy in range(-10, 11, 2):
        for dx in range(-10, 11, 2):
            sh = np.roll(img, (dy, dx), axis=(0, 1))
            ok = rm & np.roll(im_ok, (dy, dx), axis=(0, 1))
            if ok.sum() < 500:
                continue
            dif = np.abs(r[ok] - sh[..., :3][ok].astype(np.float32)).mean() + 40 * (1 - ok.sum() / max(1, rm.sum()))
            if dif < bd:
                bd, best = dif, (dx, dy)
    return best


def premult_resize(arr, scale):
    im = Image.fromarray(arr, "RGBA").convert("RGBa")
    w, h = max(1, round(arr.shape[1] * scale)), max(1, round(arr.shape[0] * scale))
    return np.array(im.resize((w, h), Image.LANCZOS).convert("RGBA")), w / arr.shape[1], h / arr.shape[0]


def place(arr, px, py, cell):
    """Put arr into a cell x cell tile with source point (px, py) exactly at the tile centre."""
    im = Image.fromarray(arr, "RGBA").convert("RGBa")
    out = im.transform((cell, cell), Image.AFFINE, (1, 0, px - cell / 2, 0, 1, py - cell / 2), resample=Image.BICUBIC)
    return out.convert("RGBA")


def build(name, cfg):
    views = {}                                           # idx -> {state: crop}
    for v, odd in (("a", 0), ("c", 1)):
        arrs = {st: load(os.path.join(SRC, f"{cfg['sheets'][st]}-{v}.png")) for st in STATES}
        labs = {st: slots(arrs[st]) for st in STATES}
        for k in range(8):
            boxes = []
            for st in STATES:
                ys, xs = np.where(labs[st][k] & (arrs[st][..., 3] > 60))
                boxes.append((xs.min(), ys.min(), xs.max(), ys.max()))
            x0 = max(0, min(b[0] for b in boxes) - 14)
            y0 = max(0, min(b[1] for b in boxes) - 14)
            x1 = min(arrs["full"].shape[1], max(b[2] for b in boxes) + 15)
            y1 = min(arrs["full"].shape[0], max(b[3] for b in boxes) + 15)
            crops = {}
            for st in STATES:
                a = arrs[st].copy()
                a[~labs[st][k]] = 0
                crops[st] = a[y0:y1, x0:x1]
            views[k * 2 + odd] = crops

    # register full / half onto furled (the reference for all geometry)
    shifts = []
    for idx, crops in views.items():
        for st in ("full", "half"):
            dx, dy = register(crops["furled"], crops[st])
            if dx or dy:
                crops[st] = np.roll(crops[st], (dy, dx), axis=(0, 1))
            shifts.append(max(abs(dx), abs(dy)))

    # geometry from the furled sprite
    geo = {}
    for idx, crops in views.items():
        a = crops["furled"]
        ys, xs = np.where(a[..., 3] > 100)
        cx, cy = xs.mean(), ys.mean()
        w, vec = np.linalg.eigh(np.cov(np.vstack([xs - cx, ys - cy])))
        u = vec[:, 1]
        th = idx * math.pi / 8
        ideal = np.array([math.cos(th), K_GROUND * math.sin(th)])
        if u @ ideal < 0:
            u = -u
        geo[idx] = {"cx": cx, "cy": cy, "u": u, "rod": math.sqrt(w[1]), "lum": lum(a[ys, xs, :3].astype(np.float32)).mean(),
                    "bw": xs.max() - xs.min() + 1}
    # hull length model: smooth 2-theta fit of the PCA length keeps neighbouring views the same size
    th = np.array([i * math.pi / 8 for i in range(16)])
    rod = np.array([geo[i]["rod"] for i in range(16)])
    A = np.vstack([np.ones(16), np.cos(2 * th), np.sin(2 * th)]).T
    fit = A @ np.linalg.lstsq(A, rod, rcond=None)[0]
    corr = np.clip(fit / rod, 0.93, 1.07)
    rod_to_len = np.mean([geo[0]["bw"] / geo[0]["rod"], geo[8]["bw"] / geo[8]["rod"]])
    base = cfg["atlasLen"] / np.mean([geo[0]["bw"] * corr[0], geo[8]["bw"] * corr[8]])
    mean_l = np.mean([geo[i]["lum"] for i in range(16)])

    layers = {}                                          # (row, idx) -> (array at atlas scale, pivot x, pivot y)
    meta = {"len": cfg["atlasLen"], "mapLen": cfg["mapLen"], "battleLen": cfg["battleLen"], "anchors": [], "axis": [],
            "sailC": {"full": [], "half": []}}
    ext = 0
    for idx in range(16):
        g = geo[idx]
        sc = base * corr[idx]
        gain = float(np.clip(mean_l / g["lum"], 0.93, 1.08))
        for row, st in enumerate(STATES):
            a = views[idx][st].copy()
            a[..., :3] = np.clip(a[..., :3].astype(np.float32) * gain, 0, 255).astype(np.uint8)
            r, fx, fy = premult_resize(a, sc)
            layers[(row, idx)] = (r, g["cx"] * fx, g["cy"] * fy)
            ys, xs = np.where(r[..., 3] > 40)
            ext = max(ext, xs.max() - g["cx"] * fx, g["cx"] * fx - xs.min(), ys.max() - g["cy"] * fy, g["cy"] * fy - ys.min())
            if st != "furled":
                m = sail_mask(a)
                soft = ndimage.gaussian_filter(ndimage.binary_dilation(m, iterations=1).astype(np.float32), 0.9)
                s = a.copy()
                s[..., 3] = (s[..., 3].astype(np.float32) * np.clip(soft * 1.3, 0, 1)).astype(np.uint8)
                rs, _, _ = premult_resize(s, sc)
                layers[(3 + row, idx)] = (rs, g["cx"] * fx, g["cy"] * fy)
                sy, sx = np.where(m)
                if len(sx):
                    meta["sailC"][st].append([round(float((sx.mean() - g["cx"]) * fx), 1), round(float((sy.mean() - g["cy"]) * fy), 1)])
                else:
                    meta["sailC"][st].append([0, 0])
        # flag anchor: top of the mast nearest the ship centre, on the furled sprite
        r, px, py = layers[(2, idx)]
        ys, xs = np.mgrid[0:r.shape[0], 0:r.shape[1]]
        solid = (r[..., 3] > 120) & (np.abs(xs - px) <= 0.13 * cfg["atlasLen"])
        top = np.where(solid.any(axis=1))[0].min()
        meta["anchors"].append([round(float(xs[top][solid[top]].mean() - px), 1), round(float(top - py), 1)])
        meta["axis"].append([round(float(g["u"][0]), 4), round(float(g["u"][1]), 4), round(float(g["rod"] * rod_to_len * sc / 2), 1)])
    cell = int(math.ceil((ext * 2 + 10) / 8) * 8)
    meta["cell"] = cell
    atlas = Image.new("RGBA", (cell * 16, cell * 5), (0, 0, 0, 0))
    for (row, idx), (r, px, py) in layers.items():
        atlas.alpha_composite(place(r, px, py, cell), (idx * cell, row * cell))
    atlas.save(os.path.join(OUT, name + ".webp"), "WEBP", quality=90, method=6)

    def size_of(img, fmt, **kw):
        b = io.BytesIO()
        img.save(b, fmt, **kw)
        return b.tell()
    static = atlas.crop((0, 0, cell * 16, cell))
    meta["bytes"] = {"webpAll": os.path.getsize(os.path.join(OUT, name + ".webp")),
                     "webpStatic": size_of(static, "WEBP", quality=90, method=6)}
    print(name, "cell", cell, "atlas", atlas.size, "max register shift", max(shifts), "px; size corr %.3f..%.3f" % (corr.min(), corr.max()),
          "axis error deg:", [round(math.degrees(math.atan2(geo[i]["u"][1] / K_GROUND, geo[i]["u"][0])) - i * 22.5 + 540) % 360 - 180 for i in range(16)])
    print("   bytes", meta["bytes"])
    return meta


def build_flags():
    a = load(os.path.join(SRC, "flags.png"))
    lab, n = ndimage.label(a[..., 3] > 80)
    sizes = ndimage.sum(a[..., 3] > 80, lab, range(1, n + 1))
    keep = sorted([int(i) + 1 for i in np.argsort(sizes)[::-1][:4]], key=lambda k: ndimage.center_of_mass(lab == k)[1])
    fw, fh = 96, 64
    atlas = Image.new("RGBA", (fw * 4, fh), (0, 0, 0, 0))
    for i, k in enumerate(keep):
        ys, xs = np.where(lab == k)
        c = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        c[lab[ys.min():ys.max() + 1, xs.min():xs.max() + 1] != k] = 0
        im = Image.fromarray(c, "RGBA").convert("RGBa").resize((fw - 4, fh - 4), Image.LANCZOS).convert("RGBA")
        atlas.alpha_composite(im, (i * fw + 2, 2))
    atlas.save(os.path.join(OUT, "flags.webp"), "WEBP", quality=92, method=6)
    return {"w": fw, "h": fh, "names": ["venice", "spain", "ottoman", "england"], "bytes": os.path.getsize(os.path.join(OUT, "flags.webp"))}


def build_sea():
    import importlib.util
    spec = importlib.util.spec_from_file_location("rm_seamless", os.path.join(BASE, "tools", "seamless.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    t = mod.seamless(Image.open(os.path.join(BASE, "tex", "sea.png")))
    t = t * np.array([0.88, 0.97, 1.08], np.float32)
    Image.fromarray(np.clip(t, 0, 255).astype(np.uint8)).resize((768, 768), Image.LANCZOS).save(os.path.join(OUT, "sea.jpg"), quality=90)
    return os.path.getsize(os.path.join(OUT, "sea.jpg"))


# usage: build_ships.py [look ...]   (no names: every look; other looks keep their stored meta-<look>.json)
import sys
want = sys.argv[1:] or list(SHIPS)
meta = {}
for name, cfg in SHIPS.items():
    mfile = os.path.join(OUT, "meta-" + name + ".json")
    if name in want or not os.path.exists(mfile):
        m = build(name, cfg)
        with open(mfile, "w") as fh:
            json.dump(m, fh)
    with open(mfile) as fh:
        meta[name] = json.load(fh)
if not sys.argv[1:]:
    meta["flags"] = build_flags()
    meta["seaBytes"] = build_sea()
else:
    meta["flags"] = {"bytes": 0}
    meta["seaBytes"] = 0
meta["kGround"] = K_GROUND
with open(os.path.join(OUT, "ships-meta.js"), "w") as fh:
    fh.write("// Generated by tools/build_ships.py\nwindow.SHIPS_META = " + json.dumps(meta) + ";\n")
print("flags", meta["flags"]["bytes"], "sea", meta["seaBytes"])
