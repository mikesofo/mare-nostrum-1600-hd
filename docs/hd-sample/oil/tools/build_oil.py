#!/usr/bin/env python3
"""Write the game's oil/ folder (painted pictures of the Oil display mode) and oil/manifest.js.

Run after tools/build_ships.py. Ships: copies the atlases and adds the code-drawn parts (oars, bow guns)
to the manifest. Other groups (ports, portraits, map, ...) are added by their own sections below.
Prints the size of every group and the total.

usage: build_oil.py                    everything
       build_oil.py --only ports       one group only (ships, duel, ui, battle, portraits, map, ports)
       build_oil.py --mon-groups A,B   only these groups of tools/monuments.json (Step R6)
"""
import json
import os
import shutil
import sys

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
    # R3-1 galleass: ten heavy oars a side, in the waist only (between the round forecastle and the sterncastle)
    "galleass": {"n": 10, "from": -0.16, "to": 0.20, "beam": 0.085, "z0": 0.040, "reach": 0.16, "swing": 0.38,
                 "lift": 0.05, "dy": 0.03, "power": 0.42},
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
    # R3-1 galleass: three bow chasers on the round forecastle (bowVolley 8, 5, 5); the broadside guns are painted ports
    "galleass": {"dy": 0.03, "list": [
        {"at": 0.335, "lat": 0.0, "len": 0.095, "w": 0.020, "z": 0.085},
        {"at": 0.325, "lat": -0.034, "len": 0.065, "w": 0.013, "z": 0.085},
        {"at": 0.325, "lat": 0.034, "len": 0.065, "w": 0.013, "z": 0.085}]},
}
# game look id -> atlas name
SHIP_LOOKS = {n: n for n in ("galleon", "galley", "brigantine", "carrack", "hulk", "fluyt", "bertone", "pinnace", "polacca",
                             "galliot", "bracera", "chaika", "karamursel", "sayka", "buss",
                             "galleass", "galleon_great", "caravel")}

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
               "river-north", "river-med", "river-east", "hideout-a", "hideout-b",
               # Step O10: famous harbours, named by the port id of the game
               "landmark-candia", "landmark-venezia", "landmark-constantinople", "landmark-malta", "landmark-algeri",
               "landmark-amsterdam",
               # Step R6: whole-scene monuments (the generic painting does not fit the place)
               "landmark-malvasia", "landmark-sarakiniko", "landmark-vitylo", "landmark-porto_kagio",
               "landmark-kardamyli", "landmark-scarpanto",
               "landmark-porto_leone"]   # Piraeus: the generic Ottoman city showed a Hagia Sophia look-alike
# Step R6: the R6 scenes are 16:9 paintings; the banner is the strip that starts at this fraction of the height
# (the older 3:1 paintings are placed by their flagpole instead). Set after looking at each picture.
SCENE_BAND_TOP = {"landmark-malvasia": 0.312, "landmark-sarakiniko": 0.365, "landmark-vitylo": 0.36,
                  "landmark-porto_kagio": 0.395, "landmark-kardamyli": 0.375, "landmark-scarpanto": 0.36}
SCENE_NO_POLE = {"landmark-sarakiniko"}   # hideout: no flag flies there
INTERIORS = ["tavern-latin", "tavern-east", "tavern-north", "tavern-hideout", "wedding"]   # Step O10, full-screen backdrops


_BANDS = {}


def port_band(name, im):
    """The banner strip of a harbour painting: (y0, height, pole x, pole top y) in picture pixels."""
    if name not in _BANDS:
        _BANDS[name] = port_band_find(name, im)
    return _BANDS[name]


def port_band_find(name, im):
    import numpy as np
    a = np.asarray(im)
    px, py = find_pole(a)
    bh = round(im.width * 52 / 264)
    y0 = int(min(max(0, py - bh * 0.07), im.height - bh))
    if name.startswith("hideout"):                   # no flag there: centre the band on the beach
        y0 = int(min(max(0, im.height * 0.60 - bh / 2), im.height - bh))
    if name in SCENE_BAND_TOP:
        y0 = int(min(max(0, im.height * SCENE_BAND_TOP[name]), im.height - bh))
    return y0, bh, px, py


def port_scenes():
    """Step O4: harbour panoramas for the port screen banner (264 x 52 units = 5.08:1)."""
    from PIL import Image
    for name in PORT_SCENES:
        src = os.path.join(BASE, "ports", "port-" + name + ".png")
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGB")
        y0, bh, px, py = port_band(name, im)
        band = im.crop((0, y0, im.width, y0 + bh)).resize((1584, 312), Image.LANCZOS)
        meta = {"w": 1584, "h": 312}
        if name not in SCENE_NO_POLE:
            meta["pole"] = [round(px / im.width, 4), round((py - y0) / bh, 4)]
        add_image("ports", "ports/" + name, band, meta, quality=84)


def port_monuments():
    """Step R6: one painted monument per port, as a separate picture drawn on top of the generic harbour painting.

    ports/monuments/<id>.png is the 16:9 window of the generic painting (monuments.py windows) with the monument
    painted in by the image model; everything else in it is unchanged. What differs from the generic painting is cut
    out with a soft edge and stored at banner scale as ports/mon-<id> with its place: {w, h, x, y, on}."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    spec = json.load(open(os.path.join(BASE, "tools", "monuments.json"), encoding="utf-8"))
    # "--mon-groups A,B" leaves the other groups of monuments.json out (used to commit one group at a time)
    groups = sys.argv[sys.argv.index("--mon-groups") + 1].split(",") if "--mon-groups" in sys.argv else None
    for m in spec["add"]:
        gen = os.path.join(BASE, "ports", "monuments", m["id"] + ".png")
        if not os.path.exists(gen) or (groups and m["group"] not in groups):
            continue
        im = Image.open(os.path.join(BASE, "ports", "port-" + m["on"] + ".png")).convert("RGB")
        W, H = im.size
        ww = round(H * 16 / 9)
        x0 = max(0, min(m.get("x0", 0), W - ww))
        g = Image.open(gen).convert("RGB").resize((ww, H), Image.LANCZOS)
        a = np.asarray(im.crop((x0, 0, x0 + ww, H))).astype(np.float32)
        b = np.asarray(g).astype(np.float32)
        d = np.abs(ndimage.gaussian_filter(a, (3, 3, 0)) - ndimage.gaussian_filter(b, (3, 3, 0))).sum(axis=-1)
        # the model repaints some pictures very slightly all over: the threshold rides above that floor
        mask = ndimage.binary_opening(d > m.get("thr", max(38.0, 4 * float(np.median(d)) + 10)), iterations=3)
        if "box" in m:                                   # hand-set limit [x0, y0, x1, y1] in window pixels
            lim = np.zeros_like(mask)
            lim[m["box"][1]:m["box"][3], m["box"][0]:m["box"][2]] = True
            mask &= lim
        lab, n = ndimage.label(ndimage.binary_dilation(mask, iterations=12))
        if n == 0:
            print("  monument", m["id"], ": nothing changed in the picture")
            continue
        sizes_ = ndimage.sum(mask, lab, range(1, n + 1))
        keep = np.isin(lab, [i + 1 for i, v in enumerate(sizes_) if v >= max(500, m.get("keep", 0.06) * sizes_.max())])
        mask = ndimage.binary_fill_holes(ndimage.binary_closing(mask & keep, iterations=6))
        alpha = np.clip(ndimage.gaussian_filter(ndimage.binary_dilation(mask, iterations=5).astype(np.float32), 2.5) * 1.25, 0, 1)
        y0, bh, _, _ = port_band(m["on"], im)
        fa = np.zeros((H, W), np.float32)
        fa[:, x0:x0 + ww] = alpha
        full = im.copy()
        full.paste(g, (x0, 0))
        cut = fa[:y0].sum() + fa[y0 + bh:].sum()
        band = np.asarray(full.crop((0, y0, W, y0 + bh)).resize((1584, 312), Image.LANCZOS))
        ba = np.asarray(Image.fromarray((fa[y0:y0 + bh] * 255).astype(np.uint8)).resize((1584, 312), Image.LANCZOS))
        ys, xs = np.nonzero(ba > 4)
        bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        patch = np.dstack([band[by0:by1, bx0:bx1], ba[by0:by1, bx0:bx1]])
        add_image("ports", "ports/mon-" + m["id"], Image.fromarray(patch, "RGBA"),
                  {"w": int(bx1 - bx0), "h": int(by1 - by0), "x": int(bx0), "y": int(by0), "on": "ports/" + m["on"]}, quality=84)
        if cut > 0.03 * fa.sum():
            print("  monument", m["id"], ": %.0f%% of it lies outside the banner strip" % (100 * cut / fa.sum()))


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


# Step O8. Duel stages: fl = where the floor meets the wall (deck: the foot of the rail), as a fraction of the
# picture height; rail = top of the deck rail (a man who falls overboard is hidden below it); ax = crop to the left (0) .. right (1).
DUEL_STAGES = {
    "deck-galley": {"fl": 0.71, "rail": 0.566, "ax": 0.0},
    "deck-ship": {"fl": 0.70, "rail": 0.556, "ax": 0.0},
    "wall-latin": {"fl": 0.84}, "wall-east": {"fl": 0.82}, "wall-north": {"fl": 0.85},
    "street-latin": {"fl": 0.72}, "street-east": {"fl": 0.76}, "street-north": {"fl": 0.765},
}
DUEL_FLOOR_AT = 0.70          # the floor line on the 320 x 200 duel stage (view y 140)
# Step R4-6. Small pictures drawn on top of a stage in some duels only: stage -> (suffix, painting that still
# has the detail, [x0, y0, x1, y1] around it in that painting). duel_fix.py took the winged lion of St Mark off
# the galley's stern (duel/deck-galley.png); the game puts it back for a Venetian enemy.
DUEL_OVERLAYS = {"deck-galley": ("lion", os.path.join("orig", "deck-galley.png"), [1436, 374, 1570, 460])}
# Fencer sheets: height in view units of the guard pose (pose 1), hat included. The Fine fencer is about 74.
DUEL_FENCERS = {"venetian": 76, "iberian": 78, "northern": 78, "maltese": 70, "steppe": 75, "greek": 72, "corsair": 70,
                "ottoman": 76, "female": 73}


def arms_of(sheet, cells, group):
    import tempfile
    from PIL import Image
    from duel_arms import arms
    with tempfile.NamedTemporaryFile(suffix=".png") as t:
        Image.fromarray(sheet, "RGBA").save(t.name)
        return arms(t.name, cells, group)


def duel():
    """Step O8: painted duel stages (deck, fortress yard, street) and fencer pose sheets (8 poses each)."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    ow, oh = 1280, 800
    th = round(oh * DUEL_FLOOR_AT)

    def stage_picture(im, d):
        W, H = im.size
        fy = round(d["fl"] * H)
        hc = min(W / 1.6, fy / DUEL_FLOOR_AT)                 # height of the stage in picture pixels
        wc = round(hc * 1.6)
        x0 = round((W - wc) * d.get("ax", 0.5))
        top_h = round(hc * DUEL_FLOOR_AT)
        out = Image.new("RGB", (ow, oh))
        out.paste(im.crop((x0, fy - top_h, x0 + wc, fy)).resize((ow, th), Image.LANCZOS), (0, 0))
        out.paste(im.crop((x0, fy, x0 + wc, H)).resize((ow, oh - th), Image.LANCZOS), (0, th))   # the floor is stretched to fill
        return out, (x0, fy - top_h, wc, top_h, hc)

    for name, d in DUEL_STAGES.items():
        src = os.path.join(BASE, "duel", name + ".png")
        if not os.path.exists(src):
            continue
        im = Image.open(src).convert("RGB")
        H = im.size[1]
        out, (x0, y0, wc, top_h, hc) = stage_picture(im, d)
        meta = {"w": ow, "h": oh}
        if "rail" in d:
            meta["rail"] = round((d["rail"] * H - y0) / hc, 4)
        add_image("duel", "duel/" + name, out, meta, quality=74)
        ov = DUEL_OVERLAYS.get(name)
        if ov and os.path.exists(os.path.join(BASE, "duel", ov[1])):
            # the detail as it sits on the finished stage (above the floor line), soft-edged where it differs from the stage
            full, _ = stage_picture(Image.open(os.path.join(BASE, "duel", ov[1])).convert("RGB"), d)
            bx0 = int((ov[2][0] - x0) * ow / wc)
            by0 = int((ov[2][1] - y0) * th / top_h)
            bx1 = int(np.ceil((ov[2][2] - x0) * ow / wc))
            by1 = int(np.ceil((ov[2][3] - y0) * th / top_h))
            a = np.asarray(full.crop((bx0, by0, bx1, by1))).astype(np.int32)
            b = np.asarray(out.crop((bx0, by0, bx1, by1))).astype(np.int32)
            diff = np.abs(a - b).sum(axis=-1) > 10
            alpha = ndimage.gaussian_filter(ndimage.binary_dilation(diff, iterations=3).astype(np.float32), 1.2)
            edge = np.zeros_like(alpha)
            edge[3:-3, 3:-3] = 1
            alpha = np.clip(alpha * 1.6, 0, 1) * ndimage.gaussian_filter(edge, 1.0)
            patch = np.dstack([a, np.round(alpha * 255)]).astype(np.uint8)
            add_image("duel", "duel/" + name + "-" + ov[0], Image.fromarray(patch, "RGBA"),
                      {"w": bx1 - bx0, "h": by1 - by0, "x": bx0, "y": by0}, quality=82)
    for g, hu in DUEL_FENCERS.items():
        src = os.path.join(BASE, "duel", f"fencer-{g}.png")
        if not os.path.exists(src):
            continue
        a = np.array(Image.open(src).convert("RGBA"))
        a[a[..., 3] < 24] = 0
        solid = a[..., 3] > 60
        lab, n = ndimage.label(ndimage.binary_dilation(solid, iterations=3))
        areas = ndimage.sum(solid, lab, range(1, n + 1))
        big = [i + 1 for i in np.argsort(areas)[::-1][:8]]
        if len(big) != 8 or areas[big[-1] - 1] < 4000:
            raise SystemExit(f"fencer-{g}: expected 8 figures, found {sorted(int(x) for x in areas)[-10:]}")
        owner = {i: i for i in big}                         # component -> figure
        boxes = {}
        for i in big:
            ys, xs = np.where((lab == i) & solid)
            boxes[i] = [xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]
        for i in range(1, n + 1):                             # a dropped sword joins the nearest figure, dust is erased
            if i in big:
                continue
            ys, xs = np.where((lab == i) & solid)
            if len(xs) < 150:
                continue
            cx, cy = xs.mean(), ys.mean()
            j = min(big, key=lambda b: max(boxes[b][0] - cx, cx - boxes[b][2], 0) + max(boxes[b][1] - cy, cy - boxes[b][3], 0))
            owner[i] = j
        for i, j in owner.items():
            if i != j:
                ys, xs = np.where((lab == i) & solid)
                boxes[j] = [min(boxes[j][0], xs.min()), min(boxes[j][1], ys.min()), max(boxes[j][2], xs.max() + 1), max(boxes[j][3], ys.max() + 1)]
        order = sorted(big, key=lambda b: (boxes[b][1] + boxes[b][3]) / 2)
        rows = [sorted(order[:4], key=lambda b: boxes[b][0]), sorted(order[4:], key=lambda b: boxes[b][0])]
        # every figure is cut out with its own pixels only (bounding boxes overlap) and packed into a fresh sheet
        pad = 6
        parts = []
        for b in rows[0] + rows[1]:
            x0, y0, x1, y1 = (int(v) for v in boxes[b])
            mine = np.isin(lab[y0:y1, x0:x1], [i for i, j in owner.items() if j == b])
            part = a[y0:y1, x0:x1].copy()
            part[~mine] = 0
            parts.append(part)
        row_w = [sum(p_.shape[1] + pad for p_ in parts[r * 4:r * 4 + 4]) + pad for r in range(2)]
        row_h = [max(p_.shape[0] for p_ in parts[r * 4:r * 4 + 4]) + 2 * pad for r in range(2)]
        sheet = np.zeros((sum(row_h), max(row_w), 4), np.uint8)
        cells = []
        half = None
        for k, part in enumerate(parts):
            r = k // 4
            x = pad + sum(p_.shape[1] + pad for p_ in parts[r * 4:k])
            y = (row_h[0] if r else 0) + pad
            h, w = part.shape[:2]
            sheet[y:y + h, x:x + w] = part
            sub = part[..., 3] > 60
            feet = np.where(sub[int(h * 0.93):].any(axis=0))[0]
            if k == 0:
                half = (feet.max() - feet.min()) / 2          # half the stance of the guard pose
            ax = w / 2 if k == 6 else feet.min() + half       # lying: centre; else the rear foot stays in place
            cells.append([x, y, w, h, round(float(ax), 1), h])
        im = Image.fromarray(sheet, "RGBA")
        add_image("duel", "duel/fencer-" + g, im, {"cells": cells, "h0": cells[0][3], "hu": hu,
                                                   "arms": arms_of(sheet, cells, g)}, quality=80)   # R4-2: sword arms


# Step O9. Goods in the order of the two painted sheets (4 x 3 and 3 x 3) and the single provisions picture.
GOODS_A = ["grain", "wine", "oil", "cheese", "honey", "pitch", "timber", "cotton", "silk", "spices", "cloth", "weapons"]
GOODS_B = ["herring", "furs", "amber", "tin", "wool", "caviar", "silver", "books", "coffee"]
TITLE_POLE = (0.142, 0.238)   # top of the bare flagpole on the title painting (fractions of width, height)


def figures(path, count, row_counts, min_area=3000):
    """Cut `count` separate figures out of a transparent sheet; returns RGBA arrays in reading order."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    a = np.array(Image.open(path).convert("RGBA"))
    a[a[..., 3] < 24] = 0
    solid = a[..., 3] > 60
    lab, n = ndimage.label(ndimage.binary_dilation(solid, iterations=6))
    areas = ndimage.sum(solid, lab, range(1, n + 1))
    big = [i + 1 for i in np.argsort(areas)[::-1][:count]]
    if len(big) != count or areas[big[-1] - 1] < min_area:
        raise SystemExit(f"{path}: expected {count} figures, found {sorted(int(x) for x in areas)[-count - 2:]}")
    boxes = {}
    for i in big:
        ys, xs = np.where((lab == i) & solid)
        boxes[i] = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    order = sorted(big, key=lambda b: (boxes[b][1] + boxes[b][3]) / 2)
    out = []
    at = 0
    for rc in row_counts:
        for b in sorted(order[at:at + rc], key=lambda b: boxes[b][0]):
            x0, y0, x1, y1 = boxes[b]
            part = a[y0:y1, x0:x1].copy()
            part[lab[y0:y1, x0:x1] != b] = 0
            out.append(part)
        at += rc
    return out


def ui():
    """Step O9: title painting, parchment grain for the panels, goods icons."""
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    sys.path.insert(0, os.path.join(BASE, "tools"))
    from seamless import seamless
    src = os.path.join(BASE, "ui", "title.png")
    if os.path.exists(src):
        im = Image.open(src).convert("RGB").resize((1600, 900), Image.LANCZOS)
        add_image("ui", "ui/title", im, {"w": 1600, "h": 900, "pole": list(TITLE_POLE)}, quality=80)
    src = os.path.join(BASE, "ui", "parchment.png")
    if os.path.exists(src):
        im = Image.open(src).convert("RGB")
        side = min(im.size)
        t = seamless(im.crop((0, 0, side, side)).resize((512, 512), Image.LANCZOS))
        # used with "multiply" over the game's own panel paper: keep the grain and the mottling, centre it near white
        low = np.stack([ndimage.gaussian_filter(t[..., k], 90, mode="wrap") for k in range(3)], axis=-1)
        d = np.array([246, 243, 236], np.float32) + (t - low) * 1.25
        add_image("ui", "ui/parchment", Image.fromarray(np.clip(d, 0, 255).astype(np.uint8)), {"w": 512, "h": 512}, quality=80)
    for name in INTERIORS:
        src = os.path.join(BASE, "ui", name + ".png")
        if os.path.exists(src):
            im = Image.open(src).convert("RGB").resize((1440, 810), Image.LANCZOS)
            add_image("interiors", "ui/" + name, im, {"w": 1440, "h": 810}, quality=76)
    pa, pb, pc = (os.path.join(BASE, "ui", f"goods-{k}.png") for k in "abc")
    if os.path.exists(pa) and os.path.exists(pb):
        ids = GOODS_A + GOODS_B
        parts = figures(pa, 12, [4, 4, 4]) + figures(pb, 9, [3, 3, 3])
        if os.path.exists(pc):
            ids = ids + ["provisions"]
            parts += figures(pc, 1, [1])
        cell, cols = 64, 6
        atlas = Image.new("RGBA", (cell * cols, cell * ((len(ids) + cols - 1) // cols)), (0, 0, 0, 0))
        for k, part in enumerate(parts):
            im = Image.fromarray(part, "RGBA")
            sc = (cell - 4) / max(im.size)
            im = im.convert("RGBa").resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.LANCZOS).convert("RGBA")
            atlas.alpha_composite(im, ((k % cols) * cell + (cell - im.width) // 2, (k // cols) * cell + (cell - im.height) // 2))
        add_image("ui", "ui/goods", atlas, {"cell": cell, "cols": cols, "ids": ids}, quality=90)


# "--only ports" rebuilds one group and keeps the manifest entries of the others (quick loop while working on one group)
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
if ONLY:
    raw = open(os.path.join(OUT, "manifest.js"), encoding="utf-8").read()
    files.update(json.loads(raw[raw.index("{"):raw.rindex("}") + 1])["files"])
    for k in [k for k in files if k.startswith(ONLY + "/")]:
        del files[k]
for group, step in (("ships", ships), ("duel", duel), ("ui", ui), ("battle", battle), ("portraits", portraits),
                    ("map", map_textures), ("map", map_towns), ("ports", port_scenes), ("ports", port_monuments)):
    if not ONLY or ONLY == group:
        step()
with open(os.path.join(OUT, "manifest.js"), "w", encoding="utf-8") as fh:
    fh.write("// Mare Nostrum 1600: list of the painted pictures in this folder (Oil display mode).\n"
             "// Written by docs/hd-sample/oil/tools/build_oil.py. name -> meta; the file is oil/<name>.webp\n"
             "window.OIL_MANIFEST = " + json.dumps({"version": 1, "files": files}, separators=(",", ":")) + ";\n")
total = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs)
for g, b in sizes.items():
    print(f"{g}: {b / 1e6:.2f} MB")
print(f"total oil/: {total / 1e6:.2f} MB ({len(files)} pictures)")
