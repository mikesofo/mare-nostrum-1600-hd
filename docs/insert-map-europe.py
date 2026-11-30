# Replaces the MAP DATA block in index.html with docs/map-data-europe.html (Europe, 405 ports incl. 11 pirate hideouts and 8 pirate havens, 36 rivers).
import pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
html = (root / "index.html").read_text(encoding="utf-8")
block = (root / "docs" / "map-data-europe.html").read_text(encoding="utf-8")
html, n = re.subn(r'<!-- === MAP DATA.*?<!-- === END MAP DATA === -->\n?', lambda m: block, html, flags=re.S)
if n == 0:
    html = html.replace("</head>", block + "</head>", 1)
(root / "index.html").write_text(html, encoding="utf-8")
print("Europe map data embedded into index.html")
