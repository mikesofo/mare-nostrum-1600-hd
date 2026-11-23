# Inserts docs/map-data.html into index.html just before </head>. Replaces an older copy if present.
import pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
html = (root / "index.html").read_text(encoding="utf-8")
block = (root / "docs" / "map-data.html").read_text(encoding="utf-8")
html = re.sub(r'<!-- === MAP DATA.*?<!-- === END MAP DATA === -->\n?', '', html, flags=re.S)
if "</head>" not in html:
    raise SystemExit("No </head> found in index.html")
(root / "index.html").write_text(html.replace("</head>", block + "</head>", 1), encoding="utf-8")
print("Map data embedded into index.html")
