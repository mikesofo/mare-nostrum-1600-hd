#!/usr/bin/env python3
"""Write the game's oil/ folder (painted pictures of the Oil display mode) and oil/manifest.js.

Run after tools/build_ships.py. Ships: copies the atlases and adds the code-drawn parts (oars, bow guns)
to the manifest. Other groups (ports, portraits, map, ...) are added by their own sections below.
Prints the size of every group and the total.
"""
import json
import os
import shutil

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # docs/hd-sample/oil
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(BASE)))               # repository root
OUT = os.path.join(ROOT, "oil")
SRC_SHIPS = os.path.join(BASE, "ship-test-assets")

# === DATA (edit here) ===
# Oars and guns are fractions of the hull length; they are drawn by code in the game (oilDrawShipOars / Guns).
OARS = {
    "galley": {"n": 12, "from": -0.23, "to": 0.27, "beam": 0.070, "z0": 0.030, "reach": 0.165, "swing": 0.42,
               "lift": 0.055, "dy": 0.02, "power": 0.42},
    "brigantine": {"n": 10, "from": -0.27, "to": 0.22, "beam": 0.088, "z0": 0.040, "reach": 0.21, "swing": 0.44,
                   "lift": 0.07, "dy": 0.035, "power": 0.42},
    "galliot": {"n": 9, "from": -0.22, "to": 0.26, "beam": 0.075, "z0": 0.030, "reach": 0.18, "swing": 0.42,
                "lift": 0.06, "dy": 0.02, "power": 0.42},
    "bracera": {"n": 6, "from": -0.25, "to": 0.25, "beam": 0.095, "z0": 0.035, "reach": 0.21, "swing": 0.44,
                "lift": 0.07, "dy": 0.03, "power": 0.42},
    "chaika": {"n": 8, "from": -0.28, "to": 0.28, "beam": 0.085, "z0": 0.030, "reach": 0.20, "swing": 0.44,
               "lift": 0.07, "dy": 0.03, "power": 0.42},
}
GUNS = {
    # galley: one heavy piece on the centre line and two light ones (R1-1)
    "galley": {"dy": 0.02, "list": [
        {"at": 0.315, "lat": 0.0, "len": 0.105, "w": 0.020, "z": 0.050},
        {"at": 0.325, "lat": -0.030, "len": 0.065, "w": 0.012, "z": 0.050},
        {"at": 0.325, "lat": 0.030, "len": 0.065, "w": 0.012, "z": 0.050}]},
    "brigantine": {"dy": 0.035, "list": [
        {"at": 0.335, "lat": -0.015, "len": 0.085, "w": 0.017, "z": 0.058},
        {"at": 0.335, "lat": 0.015, "len": 0.085, "w": 0.017, "z": 0.058}]},
    "galliot": {"dy": 0.02, "list": [
        {"at": 0.30, "lat": 0.0, "len": 0.10, "w": 0.020, "z": 0.050},
        {"at": 0.31, "lat": -0.030, "len": 0.065, "w": 0.012, "z": 0.050},
        {"at": 0.31, "lat": 0.030, "len": 0.065, "w": 0.012, "z": 0.050}]},
    "bracera": {"dy": 0.03, "list": [
        {"at": 0.33, "lat": -0.018, "len": 0.085, "w": 0.018, "z": 0.060},
        {"at": 0.33, "lat": 0.018, "len": 0.085, "w": 0.018, "z": 0.060}]},
    "chaika": {"dy": 0.03, "list": [
        {"at": 0.34, "lat": -0.016, "len": 0.080, "w": 0.017, "z": 0.055},
        {"at": 0.34, "lat": 0.016, "len": 0.080, "w": 0.017, "z": 0.055}]},
}
# game look id -> atlas name
SHIP_LOOKS = {n: n for n in ("galleon", "galley", "brigantine", "carrack", "hulk", "fluyt", "bertone", "pinnace", "polacca",
                             "galliot", "bracera", "chaika", "karamursel", "sayka", "buss")}

files = {}
sizes = {}


def add(group, name, src, meta):
    dst = os.path.join(OUT, name + ".webp")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    files[name] = meta
    sizes[group] = sizes.get(group, 0) + os.path.getsize(dst)


def ships():
    raw = open(os.path.join(SRC_SHIPS, "ships-meta.js"), encoding="utf-8").read()
    meta = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
    for look, atlas in SHIP_LOOKS.items():
        if atlas not in meta:
            continue
        m = meta[atlas]
        entry = {"len": m["len"], "cell": m["cell"], "anchors": m["anchors"], "axis": m["axis"], "sailC": m["sailC"],
                 "kGround": meta["kGround"]}
        if look in OARS:
            entry["oars"] = OARS[look]
        if look in GUNS:
            entry["guns"] = GUNS[look]
        add("ships", "ships/" + look, os.path.join(SRC_SHIPS, atlas + ".webp"), entry)


def add_image(group, name, im, meta, quality=82):
    dst = os.path.join(OUT, name + ".webp")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.save(dst, "WEBP", quality=quality, method=6)
    files[name] = meta
    sizes[group] = sizes.get(group, 0) + os.path.getsize(dst)


def map_textures():
    """Step O3: seamless 768 px surface textures of the painted map."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    sys.path.insert(0, os.path.join(BASE, "tools"))
    from seamless import seamless
    grade = {"land-med": (0.95, 0.97, 0.92), "land-green": (1.12, 1.12, 1.12), "land-north": (0.86, 0.85, 0.82),
             "rock": (1.0, 1.0, 1.0)}
    for name, g in grade.items():
        t = seamless(Image.open(os.path.join(BASE, "tex", name + ".png"))) * np.array(g, np.float32)
        im = Image.fromarray(np.clip(t, 0, 255).astype(np.uint8)).resize((768, 768), Image.LANCZOS)
        add_image("map", "map/" + name, im, {"w": 768, "h": 768})
    # the sea is used as an overlay on the game's own sea colours: keep only the painted wave relief
    t = seamless(Image.open(os.path.join(BASE, "tex", "sea.png")))
    t = np.asarray(Image.fromarray(np.clip(t, 0, 255).astype(np.uint8)).resize((768, 768), Image.LANCZOS)).astype(np.float32)
    low = np.stack([ndimage.gaussian_filter(t[..., k], 48, mode="wrap") for k in range(3)], axis=-1)
    d = 128 + (t - low) * 1.9
    add_image("map", "map/sea", Image.fromarray(np.clip(d, 0, 255).astype(np.uint8)), {"w": 768, "h": 768})


def map_towns():
    """Step O3: town icons (6 cultures x village / town / city) and two hideout camps in one atlas."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    rows = ["northern", "venetian", "ottoman", "iberian", "barbary", "greek", "hideout"]
    cw, ch = 144, 120
    atlas = Image.new("RGBA", (cw * 3, ch * len(rows)), (0, 0, 0, 0))
    boxes = []
    for r, name in enumerate(rows):
        im = Image.open(os.path.join(BASE, "map", "town-" + name + ".png")).convert("RGBA")
        a = np.array(im)
        a[a[..., 3] < 20] = 0
        alpha = a[..., 3] > 60
        lab, n = ndimage.label(ndimage.binary_dilation(alpha, iterations=6))
        sizes = ndimage.sum(alpha, lab, range(1, n + 1))
        want = 2 if name == "hideout" else 3
        keep = sorted([int(i) + 1 for i in np.argsort(sizes)[::-1][:want]], key=lambda k: ndimage.center_of_mass(lab == k)[1])
        row = []
        for c, k in enumerate(keep):
            ys, xs = np.where(lab == k)
            crop = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
            crop[lab[ys.min():ys.max() + 1, xs.min():xs.max() + 1] != k] = 0
            ci = Image.fromarray(crop, "RGBA")
            sc = min((cw - 8) / ci.width, (ch - 8) / ci.height)
            w, h = max(1, round(ci.width * sc)), max(1, round(ci.height * sc))
            ci = ci.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")
            atlas.alpha_composite(ci, (c * cw + (cw - w) // 2, r * ch + ch - 4 - h))
            row.append([w, h])
        boxes.append(row)
    add_image("map", "map/towns", atlas, {"cw": cw, "ch": ch, "rows": rows, "boxes": boxes}, quality=88)


import sys
ships()
map_textures()
map_towns()
with open(os.path.join(OUT, "manifest.js"), "w", encoding="utf-8") as fh:
    fh.write("// Mare Nostrum 1600: list of the painted pictures in this folder (Oil display mode).\n"
             "// Written by docs/hd-sample/oil/tools/build_oil.py. name -> meta; the file is oil/<name>.webp\n"
             "window.OIL_MANIFEST = " + json.dumps({"version": 1, "files": files}, separators=(",", ":")) + ";\n")
total = sum(sizes.values()) + os.path.getsize(os.path.join(OUT, "manifest.js"))
for g, b in sizes.items():
    print(f"{g}: {b / 1e6:.2f} MB")
print(f"total oil/: {total / 1e6:.2f} MB ({len(files)} pictures)")
