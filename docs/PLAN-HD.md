# PLAN-HD: HD graphics for the whole game

Goal: replace the pixel-art look with smooth HD vector art drawn in code (see
`docs/hd-sample/hd-sample.html` + `hd-sample.png`: Candia harbour, galleon + galley, open sea,
Venetian governor portrait). Gameplay, data, STRINGS, saves and sounds stay EXACTLY the same.
Still one `index.html`, offline, no libraries, no image files.

## Rules that change (replace the old ones in AGENTS.md, DESIGN.md, GRAPHICS.md)

| Old rule | New HD rule |
|---|---|
| One fixed 256-colour PALETTE, everything snapped to it (`pixelizeSprite`) | Free 24-bit colour. PALETTE stays only as a named colour table (`HD_COLORS`) for consistency, not a limit. No snapping. |
| 1280x720 logical canvas | Logical canvas 1920x1080; backing store = window size x devicePixelRatio (capped 2). Crisp at 1080p, 1440p, 4K. All game coordinates keep their 1280x720 meaning via one `UI_SCALE = 1.5` transform, so no gameplay maths changes. |
| Pixel art: alpha cut at 0.5, no soft edges, whole-pixel coordinates, 1 px outlines | Anti-aliased paths, soft alpha, sub-pixel positions, outlines 1.5-3 px scaled, `imageSmoothingEnabled = true`. |
| Bayer 4x4 dithering only, no canvas gradients, no blur/shadowBlur | Linear/radial gradients, shadows, glow, `globalCompositeOperation` (screen/overlay) allowed. Bayer dithering removed. |
| 32 pre-drawn headings, never rotate a cached image | Ships drawn by path at any angle (or cached at 64 headings at HD size); smooth rotation. |
| Fine / Retro modes (`GFX_MODES`, Shift+R) | Replaced by `settings.gfxQuality = "high" | "low"` (low = fewer waves/particles, no shadows, for weak PCs). Retro pixel mode removed (or kept frozen as legacy, never updated). |
| Step J6 "in-between colours only for large areas" | Obsolete. |
| "256-colour feel, early-90s VGA" | "Painted cartoon / storybook HD": bright saturated colours, chunky rounded shapes, clear dark outlines, oil-painting portraits. |

Rules that stay: one file, offline, double-click, data at top, localStorage, bilingual text,
font "EBG", never read FONTS / MAP DATA / TERRAIN DATA blocks, commit per step, keep playable.

## Steps (one session each, game playable after each)

- **HD0 Foundation:** 1920x1080 logical canvas with DPR backing store; `UI_SCALE` transform so all
  current drawing still lands in the right place; turn off `pixelizeSprite` snapping and Bayer
  (behind `settings.gfxQuality`); `getSprite` cache keyed by DPR; text drawn at full resolution.
  Done: game looks the same but sharper, no layout shift, frame < 16 ms. Screenshots 1080p + 1440p.
- **HD1 Sea and coast (map):** gradient depth from TERRAIN_DATA, smooth anti-aliased coastline
  (already Chaikin-smoothed), soft foam band, animated wave strokes following the wind, sparkles,
  shaded hills/mountains with snow, rivers as smooth ribbons, day/night as colour grading.
- **HD2 Ships:** vector generators for every `look` (galley, galleass, galliot, bracera, chaika,
  karamursel, sayka, polacca, bertone, galleon, carrack, pinnace, fluyt, hulk, buss, river boats);
  smooth rotation, bellying sails, moving oars, wake, shadow. Map size + battle size.
- **HD3 Flags and emblems:** vector flags with cloth wave (winged lion, Burgundy cross, crescent,
  Maltese cross, Maniot double eagle...), map / ensign / UI sizes.
- **HD4 Map life:** town icons by culture, castles, lighthouses, windmills, coves, fishing boats,
  gulls, clouds with shadows, storms and rain, ice in the Baltic.
- **HD5 Sea battle:** larger ships, gun smoke clouds, splashes, fire, falling masts, crew, fortress
  on shore with damage states.
- **HD6 Port scenes:** painted panorama per culture (Venetian like the Candia sample, Ottoman,
  Iberian, Northern, Barbary, hideout cove) with time of day and the port's flag.
- **HD7 Characters:** oil-painting portrait generator (governor, tavern keeper, merchant,
  shipwright, map seller, spouse, female and male captains), all cultures; Shift+J gallery kept.
- **HD8 Duel, sneak, assault:** fencers redrawn smooth with same poses/animation code; night town,
  guards, light pools, wall/gate backdrops.
- **HD9 Treasure maps, chart, minimap:** parchment texture, ink hatching, compass rose, smooth coast.
- **HD10 UI:** parchment panels with gilt frames, goods and HUD icons, title screen, menus.
- **HD11 Cleanup + debug:** remove dead pixel code (Bayer, palette snapping, Retro), update the
  table of contents, AGENTS.md, DESIGN.md, GRAPHICS.md; Debug report in `docs/HD-DEBUG.md`.

Each step done when: screenshots `/tmp/kilo/hd-<step>.png` at 1080p, no console errors, frame time
under 16 ms (average under 8 ms) on the map and in battle, saves from before still load, and no
gameplay, data or text change (diff check: only drawing functions touched).
