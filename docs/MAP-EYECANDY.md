# Map eye-candy: depth-coloured sea, mountains, hills, vegetation

Goal: the sailing map gets coloured sea depth (light shallows, dark deep water) and drawn
terrain on land (mountains, hills, forests, scrub, dunes, marsh, farmland) in the same
cartoon / old-book style. Not precise, just pretty. No per-frame cost: everything is drawn
into cached canvases.

Data: `docs/terrain-data.html` = `window.TERRAIN_DATA`, a 0.05 degree grid (about 5 km)
covering the WHOLE future Europe map (lon -12 to 42.5, lat 29.5 to 66.5), from the real
ETOPO 2022 elevation and sea-depth model. It works for the Aegean map now and for the
Europe map in Step 6 with no changes. Preview: `docs/terrain-preview.png`.

## Setup (in a terminal, once)

```bash
cd ~/Projects/mare-nostrum-1600
unzip -o ~/Downloads/map-eyecandy.zip        # puts the files into docs/
python3 docs/insert-terrain.py               # embeds the block before </head>
cat docs/agents-terrain-rule.md >> AGENTS.md # adds the "never read data blocks" rule
git add -A && git commit -m "Add terrain data block"
```

The block is about 140 KB. Like FONTS and MAP DATA, agents must never read it.

## Rules for every part

- New Kilo session per part. Code mode (DeepSeek Flash). Small edits, never rewrite the file.
- Never read the FONTS, MAP DATA or TERRAIN DATA blocks. Use `window.TERRAIN_DATA` only through
  the helper functions from part A.
- Use the existing projection functions (world x/y <-> lon/lat). If only lon/lat -> x/y exists,
  add the inverse next to it, in the same section.
- The game's own coastline (MAP_DATA) is the truth for land/sea. The grid is only for colour
  and decoration: if the grid says land but the game says sea, use the shallow-water colour;
  if the grid says sea but the game says land, treat it as lowland of the nearest biome
  (or Med scrub).
- Everything goes into cached canvases (the land tiles / map cache). Nothing new per frame.
- Commit after each part, check with `git log --oneline`.

---

## Part A: decode the grid + depth-coloured sea

Prompt for Kilo (Code mode):

```
Read AGENTS.md and docs/MAP-EYECANDY.md (parts "Rules" and "Part A" only).
Do part A, small edits only. Do NOT read the TERRAIN DATA block.

1. In the map section add a TERRAIN helper:
   - At startup decode window.TERRAIN_DATA.gz (base64 -> gzip) with
     new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
     into a Uint8Array TERRAIN.cells (w*h bytes, row 0 = north). The game must still start if this
     fails or is still loading: then the sea is drawn as now.
   - TERRAIN.at(lon,lat) -> byte, using row = round((north-lat)/step), col = round((lon-west)/step),
     clamped. TERRAIN.height(b) = b & 15, TERRAIN.biome(b) = b >> 4.
2. Depth colours. Height classes 0..5 = deep..shallow. Soft old-book palette, add to the palette:
   0 #1d3f5e  1 #23496a  2 #2b5878  3 #3a6e8c  4 #5a8fa3  5 #86b4b4
   (shallow is a soft greenish turquoise, deep a muted ink blue; not saturated).
3. Build ONE small offscreen canvas SEA (w x h pixels, one pixel per grid cell) coloured by depth
   class (land cells: use colour 5). Build it once after decoding.
4. When the sea background is drawn (or cached), draw SEA scaled into the visible world area with
   imageSmoothingEnabled = true, so the bands blend smoothly. If the projection is Mercator, draw
   row strips (each grid row is 1 px high in SEA and maps to its own y span) so it lines up.
   Draw only the part under the camera (source rect), not the whole world.
5. The existing wave animation stays on top, unchanged. Keep the current sea colour as fallback.
6. CONFIG.SEA_DEPTH_COLOURS = true (false = old look).
Then commit: "Sea coloured by depth".
```

## Part B: land tint, mountains and hills

Prompt for Kilo (Code mode):

```
Read AGENTS.md and docs/MAP-EYECANDY.md (parts "Rules" and "Part B" only).
Do part B, small edits only. Do NOT read the TERRAIN DATA block. Use the TERRAIN helper from part A.

1. Biome tint. Make a second small canvas LANDTINT (w x h, one pixel per cell) with these
   soft colours per biome (high nibble):
   1 Med scrub #b9ad74  2 Med woodland #96a062  3 deciduous #6f9a5a  4 mixed #63905e
   5 boreal conifer #4f7a58  6 steppe #c8bb84  7 desert #dcc590  8 alpine #8f8a74
   9 rock/snow #e6e2d6  10 marsh #7f9c82  11 tundra/bare #a39f86  12 farmland #b5b36c
   Darken slightly with height (class 9+ about 10-25% darker).
   When a land tile/cache is built: draw the land fill as now, then with the land shape as clip,
   draw LANDTINT scaled (smoothing on) at alpha 0.55, so the old-book land colour still shows.
   Keep the coastline outline on top.
2. Mountains and hills as drawn glyphs, into the same land tile cache:
   - Loop over grid cells inside the tile. Use a deterministic hash(row,col) (no Math.random) so the
     map is the same every time.
   - Only where the game's own land mask says land, and not within 28 px of a port or its label.
   - Height 13: big peak with white snow cap. 11-12: mountain (triangle-ish ridge, light side
     #cfc3a0 / shadow side #8a7d62, thick dark outline #4a3f30). 10: smaller mountain.
     8-9: hills (two or three soft bumps, outline). 6-7: nothing (vegetation goes there in part C).
   - Density: about 1 glyph per cell for 11-13, 1 per 2 cells for 9-10, 1 per 4 cells for 8.
     Jitter the position inside the cell with the hash; size scaled by SHIP_SCALE-like constant
     CONFIG.TERRAIN_GLYPH_SCALE (start 1.0; mountains about 16-22 px wide at MAP_SCALE 360).
   - Draw back to front (north rows first) so glyphs overlap nicely.
3. CONFIG.TERRAIN_GLYPHS = true. Key G toggles glyphs on/off (rebuild the tile cache);
   check first that G is not used. Add the key to the help text in STRINGS.el / STRINGS.en.
Then commit: "Mountains, hills and land tint".
```

## Part C: vegetation

Prompt for Kilo (Code mode):

```
Read AGENTS.md and docs/MAP-EYECANDY.md (parts "Rules" and "Part C" only).
Do part C, small edits only. Do NOT read the TERRAIN DATA block.

In the same tile/glyph pass as part B, on cells with height 6-9 that got no mountain/hill glyph,
draw small vegetation by biome (deterministic hash, skip near ports/labels, thin dark outline):
 1 Med scrub: 1-2 tiny round bushes (#8d8f4f), sometimes an olive tree (grey-green round crown).
 2 Med woodland: olive trees and tall thin dark cypresses (#3f5a3a), sometimes an umbrella pine.
 3 deciduous: 2-4 round tree crowns (#5b8a44, light top-left highlight) in small groups.
 4 mixed: mix of round crowns and small conifers.
 5 boreal: dense small dark conifers (triangles, #3b5e44), groups of 3-5.
 6 steppe: a few short grass tufts (#a49a5c), very sparse.
 7 desert: low dune curves (#c9ad74) and, rarely and only near the coast, a palm.
 8 alpine: small conifers between the mountains.
 10 marsh: reeds (short vertical strokes) and small water dots (#7fa5a0).
 11 tundra: sparse stones and moss dots.
 12 farmland: a few soft field patches (two shades of #b5b36c / #c4b874, low alpha) and rarely
    a tiny windmill or farmhouse.
Density: about 1 group per 2 cells for forests, 1 per 5 for scrub/steppe/desert.
Keep it light: the map must stay readable; port names and the ship are always on top.
CONFIG.VEGETATION = true. Key G (from part B) toggles glyphs and vegetation together.
Then commit: "Vegetation on the map".
```

## Part D: check (Debug mode)

```
Read AGENTS.md. Check parts A-C of docs/MAP-EYECANDY.md. Do NOT read the data blocks and do not
start a server. Report bugs only (max 10, with line numbers): sea bands misaligned with the coast,
glyphs on water or on ports/labels, Math.random used for glyphs, per-frame redraw of tiles,
startup failing when DecompressionStream is missing, G key conflicts, missing STRINGS.
```

Then open index.html yourself and look: Aegean shallows around the Cyclades and Gulf of
Thessaloniki should be light, the deep Cretan and Ionian seas dark; Crete, Pindus, Olympus and
the Taurus should have mountains, Thessaly farmland, the Nile delta marsh, Libya desert.

## Step 6 note

The grid already covers the whole Europe map. In Step 6 the tiles are built lazily; build the
glyphs per tile exactly the same way, and draw the SEA canvas with Mercator row strips.
Nothing else changes.
