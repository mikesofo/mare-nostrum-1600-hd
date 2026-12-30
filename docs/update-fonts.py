#!/usr/bin/env python3
"""Step LG1: rebuilds the embedded EB Garamond (docs/fonts-embed.html) and replaces the FONTS block in index.html.

usage: python3 docs/update-fonts.py <dir with EBGaramond[wght].ttf and EBGaramond-Italic[wght].ttf>

Keeps every character the current embedded font has and adds Latin Extended-A (U+0100-U+017F: Polish, Turkish and
the rest of Central Europe). The fonts come from https://github.com/google/fonts/tree/main/ofl/ebgaramond
(SIL Open Font License 1.1). Needs fontTools.
"""
import base64
import io
import pathlib
import re
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
EMBED = ROOT / "docs" / "fonts-embed.html"
SRC = pathlib.Path(sys.argv[1])
FILES = {"normal": "EBGaramond[wght].ttf", "italic": "EBGaramond-Italic[wght].ttf"}
ADD = set(range(0x0100, 0x0180)) | set(range(0x0400, 0x0460))  # Step LG9: + Cyrillic (Russian)
ADD |= set(range(0x2190, 0x2194)) | {0x25B2, 0x25B6, 0x25BC, 0x25C0}  # Step LG13: arrows used in the key hints
ALIAS = {0x25C4: 0x25C0, 0x25BA: 0x25B6}  # Step LG13: the font has no ◄ ►, so they reuse ◀ ▶
START = "<!-- === FONTS"
END = "<!-- === END FONTS === -->"

old = EMBED.read_text(encoding="utf-8")
keep = set()
for b64 in re.findall(r"base64,([A-Za-z0-9+/=]+)", old):
    keep |= set(TTFont(io.BytesIO(base64.b64decode(b64))).getBestCmap())
wanted = keep | ADD

faces = []
for style, name in FILES.items():
    font = TTFont(SRC / name)
    have = set(font.getBestCmap())
    opts = subset.Options()
    opts.flavor = "woff"
    opts.notdef_outline = True
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=sorted(wanted & have))
    sub.subset(font)
    for table in font["cmap"].tables:
        if table.isUnicode():
            for new, src in ALIAS.items():
                if src in table.cmap:
                    table.cmap[new] = table.cmap[src]
    buf = io.BytesIO()
    font.flavor = "woff"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode("ascii")
    missing = sorted(c for c in ADD if c not in have)
    print(style, len(font.getBestCmap()), "chars,", len(buf.getvalue()) // 1024, "KB; not in source:",
          " ".join("U+%04X" % c for c in missing) or "none")
    faces.append('@font-face{font-family:"EBG";font-style:%s;font-weight:400 800;src:url(data:font/woff;base64,%s) '
                 'format("woff");}' % (style, data))

block = (START + " (embedded EB Garamond, SIL Open Font License; Latin + Latin Extended-A + Greek). "
         "AGENTS: do not read or edit this block. === -->\n<style id=\"embedded-fonts\">\n"
         + "\n".join(faces) + "\n</style>\n" + END)
EMBED.write_text(block + "\n", encoding="utf-8")

html_path = ROOT / "index.html"
html = html_path.read_text(encoding="utf-8")
a = html.index(START)
z = html.index(END, a) + len(END)
html_path.write_text(html[:a] + block + html[z:], encoding="utf-8")
print("FONTS block replaced in index.html")
