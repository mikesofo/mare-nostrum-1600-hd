# Inserts docs/fonts-embed.html into index.html just before </head> (once).
import pathlib
root = pathlib.Path(__file__).resolve().parent.parent
html = (root / "index.html").read_text(encoding="utf-8")
if 'id="embedded-fonts"' in html:
    print("Fonts already embedded."); raise SystemExit
block = (root / "docs" / "fonts-embed.html").read_text(encoding="utf-8")
if "</head>" not in html:
    raise SystemExit("No </head> found in index.html")
(root / "index.html").write_text(html.replace("</head>", block + "</head>", 1), encoding="utf-8")
print("Fonts embedded into index.html")
