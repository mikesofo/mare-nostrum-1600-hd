#!/usr/bin/env python3
"""Step R6: monuments on the harbour paintings (build / test tool, not part of the game).

usage: monuments.py windows     writes ports/monuments/win/<id>.png: the 16:9 window of the generic harbour painting
                                that the image model is asked to paint the monument into (see monuments.json)
       monuments.py sheet OUT   writes a contact sheet of every finished banner (generic painting + monument, and
                                the whole-scene banners), from the pictures in oil/ports/, for checking by eye

The edited windows come back as ports/monuments/<id>.png and the whole scenes as ports/port-landmark-<id>.png;
build_oil.py (port_monuments, port_scenes) turns them into oil/ports/mon-<id>.webp and oil/ports/landmark-<id>.webp.
"""
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "ports")
OIL = os.path.join(HERE, "..", "..", "..", "..", "oil", "ports")
SPEC = json.load(open(os.path.join(HERE, "monuments.json"), encoding="utf-8"))


def window_box(im, x0):
    w = round(im.height * 16 / 9)
    x0 = max(0, min(x0, im.width - w))
    return (x0, 0, x0 + w, im.height)


def windows():
    out = os.path.join(BASE, "monuments", "win")
    os.makedirs(out, exist_ok=True)
    for m in SPEC["add"]:
        im = Image.open(os.path.join(BASE, "port-" + m["on"] + ".png")).convert("RGB")
        im.crop(window_box(im, m.get("x0", 0))).save(os.path.join(out, m["id"] + ".png"))
    for name in sorted(set(s["style"] for s in SPEC["scene"])):
        im = Image.open(os.path.join(BASE, "port-" + name + ".png")).convert("RGB")
        im.crop(window_box(im, im.width)).save(os.path.join(out, "style-" + name + ".png"))
    print("windows:", len(SPEC["add"]))


def sheet(dst, cols=3):
    """Every banner as the game shows it: generic painting with its monument on top, or the whole-scene banner."""
    items = []
    for m in SPEC["scene"]:
        p = os.path.join(OIL, "landmark-" + m["id"] + ".webp")
        if os.path.exists(p):
            items.append((m["group"], m["id"], Image.open(p).convert("RGB")))
    for m in SPEC["add"]:
        p = os.path.join(OIL, "mon-" + m["id"] + ".webp")
        if not os.path.exists(p):
            continue
        man = json.loads(open(os.path.join(OIL, "..", "manifest.js"), encoding="utf-8").read().split("=", 1)[1].rstrip().rstrip(";"))
        meta = man["files"]["ports/mon-" + m["id"]]
        base = Image.open(os.path.join(OIL, m["on"] + ".webp")).convert("RGBA")
        base.alpha_composite(Image.open(p).convert("RGBA"), (meta["x"], meta["y"]))
        items.append((m["group"], m["id"], base.convert("RGB")))
    items.sort(key=lambda t: t[0])
    cw, ch, lab = 792, 156, 20
    rows = (len(items) + cols - 1) // cols
    out = Image.new("RGB", (cols * (cw + 6) + 6, rows * (ch + lab + 6) + 6), (24, 24, 28))
    d = ImageDraw.Draw(out)
    try:
        font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 14)
    except OSError:
        font = ImageFont.load_default()
    for i, (g, pid, im) in enumerate(items):
        x, y = 6 + (i % cols) * (cw + 6), 6 + (i // cols) * (ch + lab + 6)
        d.text((x + 2, y + 2), g + "  " + pid, fill=(240, 230, 200), font=font)
        out.paste(im.resize((cw, ch), Image.LANCZOS), (x, y + lab))
    out.save(dst)
    print("sheet:", len(items), "banners ->", dst)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "windows":
        windows()
    elif len(sys.argv) > 2 and sys.argv[1] == "sheet":
        sheet(sys.argv[2])
    else:
        print(__doc__)
