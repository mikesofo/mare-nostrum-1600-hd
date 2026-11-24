# Inserts docs/terrain-data.html into index.html just before </head>. Replaces an older copy if present.
import pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
html = (root / "index.html").read_text(encoding="utf-8")
block = (root / "docs" / "terrain-data.html").read_text(encoding="utf-8")
html = re.sub(r'<!-- === TERRAIN DATA.*?<!-- === END TERRAIN DATA === -->\n?', '', html, flags=re.S)
if "</head>" not in html:
    raise SystemExit("No </head> found in index.html")
(root / "index.html").write_text(html.replace("</head>", block + "</head>", 1), encoding="utf-8")
print("Terrain data embedded into index.html")
