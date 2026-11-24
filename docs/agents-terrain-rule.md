
## Embedded data blocks (never read them)
- index.html contains big generated blocks: FONTS, MAP DATA and TERRAIN DATA, each between
  `<!-- === NAME ... === -->` and `<!-- === END NAME === -->`. Never read, grep the inside of,
  or edit these blocks. Use window.MAP_DATA / window.TERRAIN_DATA and the helper functions.
- They are replaced only by the scripts in docs/ (insert-fonts.py, insert-map*.py, insert-terrain.py).
