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


def find_pole(a, x_from=0.55, x_to=0.97, y_from=0.10, y_to=0.60):
    """Bare flagpole of a port scene: the tallest thin dark vertical line against the sky. Returns (x, top y) in px."""
    import numpy as np
    from scipy import ndimage
    g = a[..., :3].astype(np.float32).mean(axis=2)
    h, w = g.shape
    local = ndimage.uniform_filter1d(g, 25, axis=1)
    dark = (local - g) > 22
    best = (0, 0, 0)
    for x in range(int(w * x_from), int(w * x_to)):
        col = dark[int(h * y_from):int(h * y_to), x - 1:x + 2].any(axis=1)
        run, top = 0, 0
        for i, v in enumerate(col):
            if v:
                if run == 0:
                    top = i
                run += 1
                if run > best[0]:
                    best = (run, x, top + int(h * y_from))
            else:
                run = 0
    return best[1], best[2]


PORT_SCENES = ["northern-small", "northern-large", "venetian-small", "venetian-large", "ottoman-small", "ottoman-large",
               "iberian-small", "iberian-large", "barbary-small", "barbary-large", "greek-small", "greek-large",
               "river-north", "river-med", "river-east", "hideout-a", "hideout-b"]


def port_scenes():
    """Step O4: harbour panoramas for the port screen banner (264 x 52 units = 5.08:1)."""
    import numpy as np
    from PIL import Image
    for name in PORT_SCENES:
        src = os.path.join(BASE, "ports", "port-" + name + ".png")
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGB")
        a = np.asarray(im)
        px, py = find_pole(a)
        bh = round(im.width * 52 / 264)
        y0 = int(min(max(0, py - bh * 0.07), im.height - bh))
        if name.startswith("hideout"):                   # no flag there: centre the band on the beach
            y0 = int(min(max(0, im.height * 0.60 - bh / 2), im.height - bh))
        band = im.crop((0, y0, im.width, y0 + bh)).resize((1584, 312), Image.LANCZOS)
        add_image("ports", "ports/" + name, band, {"w": 1584, "h": 312, "pole": [round(px / im.width, 4), round((py - y0) / bh, 4)]}, quality=84)


PORTRAIT_SHEETS = {            # sheet name suffix -> the four roles/variants: top-left, top-right, bottom-left, bottom-right
    "keepers": ["keeper_m-{c}-a", "keeper_m-{c}-b", "keeper_f-{c}-a", "keeper_f-{c}-b"],
    "govmer": ["governor-{c}-a", "governor-{c}-b", "merchant-{c}-a", "merchant-{c}-b"],
    "yardfence": ["shipwright-{c}-a", "shipwright-{c}-b", "fence-{c}-a", "fence-{c}-b"],
    "chiefcap": ["pirate_chief-{c}-a", "pirate_chief-{c}-b", "captain-{c}-a", "captain-{c}-b"],
    "spouses": ["spouse_f-{c}-a", "spouse_f-{c}-b", "spouse_m-{c}-a", "spouse_m-{c}-b"],
    "players": ["player_m-{c}-a", "player_m-{c}-b", "player_f-{c}-a", "player_f-{c}-b"],
}
CULTURES = ["venetian", "ottoman", "barbary", "greek", "iberian", "northern", "maltese", "uskok", "cossack"]


def cut_quarters(path, names, group, w=320, h=384, margin=9):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    qw, qh = im.width // 2, im.height // 2
    for i, name in enumerate(names):
        if not name:
            continue
        q = im.crop(((i % 2) * qw + margin, (i // 2) * qh + margin, (i % 2 + 1) * qw - margin, (i // 2 + 1) * qh - margin))
        cw = round(q.height * w / h)
        q = q.crop(((q.width - cw) // 2, 0, (q.width - cw) // 2 + cw, q.height)).resize((w, h), Image.LANCZOS)
        add_image(group, "portraits/" + name, q, {"w": w, "h": h}, quality=84)


def portraits():
    """Steps O5 / O6: bust portraits, two variants (a, b) per role and culture, cut from 2x2 sheets."""
    for c in CULTURES:
        for suffix, names in PORTRAIT_SHEETS.items():
            src = os.path.join(BASE, "portraits", c + "-" + suffix + ".png")
            if os.path.exists(src):
                cut_quarters(src, [n.format(c=c) for n in names], "portraits")
    for sheet, names in FAMOUS_SHEETS.items():
        src = os.path.join(BASE, "portraits", sheet + ".png")
        if os.path.exists(src):
            cut_quarters(src, ["famous-" + n if n else None for n in names], "portraits")


FAMOUS_SHEETS = {"famous-1": ["rhodes_reis", "tunis_renegade", "malta_knight", "uskok_senj"],
                 "famous-2": ["mani_chief", "algiers_reis", "dunkirk_privateer", "ligurian_wolf"]}

def battle():
    """Step O7: fortresses by culture (coast on top / on the right) and one atlas of effects."""
    import numpy as np
    from PIL import Image
    for c in ["venetian", "ottoman", "barbary", "northern", "iberian", "greek", "maltese"]:
        for side, size in (("top", (1086, 362)), ("right", (362, 724))):
            src = os.path.join(BASE, "battle", f"fort-{c}-{side}.png")
            if not os.path.exists(src):
                continue
            im = Image.open(src).convert("RGBA")
            a = np.array(im)
            a[a[..., 3] < 20] = 0
            ys, xs = np.where(a[..., 3] > 40)
            im = Image.fromarray(a, "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
            sc = min(size[0] / im.width, size[1] / im.height)
            im = im.convert("RGBa").resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS).convert("RGBA")
            add_image("battle", f"battle/fort-{c}-{side}", im, {"w": im.width, "h": im.height}, quality=84)
    cell = 192
    atlas = Image.new("RGBA", (cell * 4, cell * 3), (0, 0, 0, 0))
    for row, name in enumerate(["fx-smoke", "fx-splash", "fx-fire"]):
        src = os.path.join(BASE, "battle", name + ".png")
        if not os.path.exists(src):
            return
        a = np.array(Image.open(src).convert("RGBA")).astype(np.float32)
        h, w = a.shape[:2]
        for q in range(4):
            part = a[(q // 2) * h // 2:(q // 2 + 1) * h // 2, (q % 2) * w // 2:(q % 2 + 1) * w // 2].copy()
            lum = part[..., 0] * 0.299 + part[..., 1] * 0.587 + part[..., 2] * 0.114
            if name == "fx-splash":                       # keep the white water, drop the painted patch of sea
                t = np.clip((lum - 120) / 70, 0, 1)
                part[..., 3] *= t * t * (3 - 2 * t)
            if name == "fx-fire" and q == 3:              # flames only, without the burning roof
                yy = np.arange(part.shape[0])[:, None] / part.shape[0]
                part[..., 3] *= np.clip((0.74 - yy) / 0.08, 0, 1)
            part[part[..., 3] < 6] = 0
            ys, xs = np.where(part[..., 3] > 24)
            if not len(xs):
                continue
            im = Image.fromarray(part.astype(np.uint8), "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
            sc = min((cell - 8) / im.width, (cell - 8) / im.height)
            im = im.convert("RGBa").resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.LANCZOS).convert("RGBA")
            left = name == "fx-fire" and q < 2            # muzzle flashes start at the left edge of the cell
            bottom = name == "fx-splash" or (name == "fx-fire" and q == 3)
            x = q * cell + (4 if left else (cell - im.width) // 2)
            y = row * cell + ((cell - 4 - im.height) if bottom else (cell - im.height) // 2)
            atlas.alpha_composite(im, (x, y))
    add_image("battle", "battle/fx", atlas, {"cell": cell}, quality=86)


import sys
ships()
battle()
portraits()
map_textures()
map_towns()
port_scenes()
with open(os.path.join(OUT, "manifest.js"), "w", encoding="utf-8") as fh:
    fh.write("// Mare Nostrum 1600: list of the painted pictures in this folder (Oil display mode).\n"
             "// Written by docs/hd-sample/oil/tools/build_oil.py. name -> meta; the file is oil/<name>.webp\n"
             "window.OIL_MANIFEST = " + json.dumps({"version": 1, "files": files}, separators=(",", ":")) + ";\n")
total = sum(sizes.values()) + os.path.getsize(os.path.join(OUT, "manifest.js"))
for g, b in sizes.items():
    print(f"{g}: {b / 1e6:.2f} MB")
print(f"total oil/: {total / 1e6:.2f} MB ({len(files)} pictures)")
