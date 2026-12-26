# Graphics overhaul: pixel art, Fine 720p + Retro 640x360

AGENTS: never read the FONTS, MAP DATA or TERRAIN DATA blocks. PALETTE stays exactly 256.
One file, offline, no libraries, no image files: everything is drawn by code. Commit first, one
session per part (G0 ... G10), screenshots in BOTH modes for every part.

## 1. Core rules (apply to every part)

### Two graphics modes
- `CONFIG.GFX_MODES = { fine: 1, retro: 0.5 }`. `settings.gfxMode` saved with the settings
  (not in the save game). Options menu: "Graphics: Fine / Retro" (el: "Γραφικά: Λεπτομερή / Ρετρό").
  Switching is instant, no reload.
- The world, battle, duel, port and UI art is drawn into an offscreen canvas of
  `1280*s x 720*s` (s = render scale), then copied to the 1280x720 screen with
  `imageSmoothingEnabled = false` (nearest neighbour). Retro = 640x360 scaled x2.
- Text (calligraphy fonts) is drawn AFTER the copy, at full 1280x720, in both modes. Text never
  goes through the pixel canvas.
- Debug: `#debug` Shift+R toggles the mode (check the key is free first).

### Pixel-art drawing rules
- Every sprite is drawn by code at the current scale and cached: `getSprite(kind, params, s)`
  draws once into a small offscreen canvas, then runs `pixelizeSprite()`:
  alpha < 0.5 -> transparent, otherwise opaque; every colour snapped to the nearest PALETTE entry.
  No soft edges, no half-transparent pixels anywhere (except the sea fog/night overlay layer).
- Coordinates rounded to whole pixels before drawing. Sprites rotate by picking one of 32
  pre-drawn headings (11.25 deg steps), never by rotating a cached image.
- 1 px dark outline (selective: darker shade of the local colour, not pure black) on ships,
  buildings and characters. Light comes from the north-west on everything.
- Shading with 2-4 step colour ramps from PALETTE; gradients only with ordered 4x4 Bayer
  dithering. No canvas gradients, no blur, no shadowBlur.
- **Step J6 rule (Fine smooth large areas):** Large areas (sea, land tint, sky, water,
  backgrounds, panel paper) may use in-between colours mixed from two phase-remapped PALETTE
  colours in Fine (`gfxSmoothEnabled()`); sprites, ships, buildings, portraits, glyphs, icons
  and text still use PALETTE only; `PALETTE.length` stays 256; Retro does not change at all.
- Detail levels: `s >= 1` draws the extra detail (individual oars, gunports, rigging lines, flag
  emblems, crew dots). `s < 1` skips it. One drawing function, two levels; no second sprite set.
- Performance: sprite caches built lazily; whole frame under 8 ms JS average, no frame over
  16 ms, in both modes. Cache cleared on mode switch.

### Map camera
- Map zoom levels 1x (today), 1.5x and 2x, key Z cycles (check it is free), default 1.5x,
  saved in settings. World size and sailing times do not change.

## 2. Palette (256, unchanged count)
Re-assign entries if needed but keep exactly 256. Required ramps: deep-to-shallow sea (8),
foam (3), sand (3), Aegean dry land (5), green land (5), rock/snow (4), wood (5: dark hull to
light deck), sail cloth (4), skin (4), red/gold/blue/green/orange/black flag colours (2-3 each),
parchment/sepia ink (6), UI frame (5).

## 3. Ships around 1600 and who used them

Visual types (each gets its own sprite generator). Map them onto the existing SHIPS ids; add a
`look` field. Shipyards of a nation sell only types marked for it; prizes can be anything.

| Type | Look | Used by (shipyards) | Notes / source |
|---|---|---|---|
| Galley (galea) | long, low, ~25 oars a side, 2 lateen sails, ram, stern awning | Venice, Spain, Genoa, Malta, Tuscany, France (Med), Ottoman, Barbary | standard Med warship c.1600 |
| Galleass | big galley, raised castles, guns all round | Venice | Venetian speciality (Lepanto 1571) |
| Galliot / fusta | small fast galley, 1-2 lateens, ~15 oars a side | Barbary, Ottoman, Maniots, Malta | corsair favourite |
| Bracera (Uskok boat) | light open galley, ~8 oars, crew 24-36 | Uskoks | [balkanhistory.org](https://www.balkanhistory.org/uskoks-of-senj1.html) |
| Chaika | long open boat, 20-30 oars, one sail, 3-4 small guns | Cossacks (AI) | [Edgepedia](https://www.edgepedia.org/cossack-raids) |
| Karamursel | high-pooped Ottoman transport, lateen or square rig (the name covered several types) | Ottoman | [Wikipedia](https://en.wikipedia.org/wiki/Caramoussal), [paper](https://pdfs.semanticscholar.org/aa36/44d22a050cfbf1f25d848c4b22ea147ac000.pdf) |
| Sayka | Ottoman coastal merchant | Ottoman | named with karamursel by Evliya Celebi ([Istanbul Tarihi](https://istanbultarihi.ist/565-seaport-of-the-empire-istanbul-and-shipping-trade-network)) |
| Polacca / tartane | Med 2-3 masted merchant, mixed rig | Venice, Genoa, France (Med), Ragusa, Tuscany | general knowledge |
| Bertone | northern-style 3-mast square-rigged round ship | England, Dutch (in the Med), Venice from ~1600 (50 by 1619) | [WarHistory](https://warhistory.org/article/conflict-in-the-late-sixteenth-century-mediterranean-ii) |
| Galleon | high castles, 3-4 masts, many guns | Spain (heavy), England (low "race-built"), Venice, Malta, Hansa (rare) | general knowledge |
| Carrack (nau) | very high castles, round hull, old-fashioned | Spain/Portugal, declining | general knowledge |
| Pinnace | small fast square-rigger | England, Dutch, France (Atlantic), Denmark, Sweden | general knowledge |
| Fluyt | long pear-shaped hull, round stern, few guns, small crew | Dutch (first built at Hoorn 1595), later others | [Edgepedia](https://www.edgepedia.org/fluyt) |
| Hulk (holk) | big broad Baltic cargo ship | Hansa, Poland, Denmark, Sweden | [hanseaticleague.xyz](https://www.hanseaticleague.xyz/trade/shipping/) |
| Herring buss | broad fishing/cargo boat | Dutch | general knowledge |
| River boats | burchio (Po), nasad (Danube), Rhine barge | river ports only | general knowledge |
| Xebec | 3 lateens + oars | NOT in 1600: Barbary only, appears later (17th-18th c.) | [Wikipedia](https://en.wikipedia.org/wiki/Xebec) |

Barbary corsairs began using northern sailing ships in the early 1600s, brought by renegades
such as Simon Dansa (Algiers, about 1606) ([Revue Africaine](https://archive.org/stream/history-algiers/Revue%20Africaine%2023%20-%20Simon%20Dansa%201608-28%20(Grammont,%201879)_djvu.txt)):
Barbary shipyards may sell a bertone from 1606.

## 4. Flags (mast flag on the map, ensign in battle, emblem in UI)

Sprite at Fine: 12x8 px on the map, 48x32 in UI. Retro: simplified automatically.

| Nation | Flag c.1600 | Check |
|---|---|---|
| Venice | red, gold winged lion of St Mark (Retro: gold square) | general knowledge |
| Spain | white, red ragged saltire (Cross of Burgundy) | general knowledge |
| France | merchant: blue with white cross (16th c.); galleys: red. Plain white navy flag only from 1627 | [Wikipedia](https://en.wikipedia.org/wiki/Flag_of_the_Kingdom_of_France) |
| England | white, red cross of St George | general knowledge |
| Dutch Republic | orange-white-blue (Prince's flag) | general knowledge |
| Ottoman | red or green, swallow-tailed, white/gold crescent near the hoist; NO star (star only from the 18th c.); command ships: Zulfiqar sword | [Wikipedia](https://en.wikipedia.org/wiki/Flags_of_the_Ottoman_Empire) |
| Barbary (Algiers) | green, strewn with stars and crescents | [Revue Africaine](https://archive.org/stream/history-algiers/Revue%20Africaine%2023%20-%20Simon%20Dansa%201608-28%20(Grammont,%201879)_djvu.txt), [Wikiwand](https://www.wikiwand.com/en/articles/Ottoman_Algeria) |
| Genoa | white, red cross of St George | general knowledge |
| Knights of Malta | red, white cross | general knowledge |
| Tuscany | white, red eight-pointed cross of St Stephen (galleys: red with yellow border, cross in a white disc) | [CRW Flags](https://www.crwflags.com/fotw/flags/rel-stph.html), [Wikipedia](https://en.wikipedia.org/wiki/Flag_of_Tuscany) |
| Denmark-Norway | red, white Nordic cross (Dannebrog) | general knowledge |
| Sweden | blue, yellow Nordic cross | general knowledge |
| Hanseatic League | red over white (Lubeck colours) | general knowledge |
| Poland-Lithuania | red, white eagle (Retro: red over white) | general knowledge |
| Maniots | INVENTED for the game: no national flag is known for 1600. The famous white flag with a blue cross and "ΝΙΚΗ Ή ΘΑΝΑΤΟΣ" is from 1821 ([Wikipedia](https://en.wikipedia.org/wiki/Mani_Peninsula)). Use a clan banner: dark red, black Byzantine cross. | invented |
| Uskoks | INVENTED: black and red banner (Senj tradition says their boats were painted black and red: [Sea Help](https://www.sea-help.eu/en/this-that/croatia-vacation-senj-neha-fortress/), a tourist source) | partly invented |
| Corsairs / hideouts | no flag, or a black pennant | invented |

## 5. Parts (one session each; G0 by DeepSeek, G1-G10 by Gemini 4 Carbon, low variant)

- **G0 Foundation (DeepSeek):** render scale, offscreen pixel canvas, text layer, Options
  entry, Shift+R, `getSprite`/`pixelizeSprite` cache helpers, map zoom Z. No art changes yet.
  Done when both modes show the current game unchanged, text crisp, frame time unchanged.
- **G1 Sea and coast:** depth ramps with dither, coast foam line, wave crests following the wind,
  sand rim, cliffs on shaded coasts, hills from terrain, scrub, rocky high ground, snow on high
  mountains. Rivers as pixel ribbons. (See the Milos sample.)
- **G2 Ships:** sprite generators for the table in section 3, 32 headings, sail states (furled,
  half, full, bellied to leeward), oars that move on galleys, wake and bow wave, shadow. Data:
  `look` per ship id, shipyard lists per nation.
- **G3 Flags:** section 4 at 12x8 / 48x32; flag waves 2 frames; HUD, new-game screen, ships.
- **G4 Map life:** town icons by culture (Venetian, Ottoman, Northern, Iberian, Barbary),
  castles for capitals, lighthouses, windmills (Cyclades), hideout coves, fishing boats, gulls,
  day/night tint and storms (dithered overlay).
- **G5 Sea battle:** bigger ships side by side, gun smoke puffs, splashes, fire, broken masts,
  crew on deck.
- **G6 Port scenes:** one scene per culture plus hideout cove; time of day.
- **G7 Characters:** governor, tavern keeper, shady map seller, merchant, shipwright; one per
  culture where cheap (turban, ruff, Nordic hat).
  Done as G7a (portrait generator + Shift+J gallery) and G7b (portraits in screens). G7b also
  adds, for Step 9: female player portraits for every culture and specialty (c.1600 dress,
  sea clothes allowed), spouse portraits (woman and man, governor / merchant families), and
  a female variant of the duel fencer later in G8.
- **G8 Duel:** convert the cartoon duel to pixel art with the same rules (keep the poses and
  animation code, redraw figures and stage through `getSprite`).
  Also for Step 7F/7G: a fortress on the shore inside the battle arena (by culture, reusing
  the G6 fortress designs, damage states 0-3, guns flashing from embrasures), a town wall and
  gate backdrop for the assault duel (by culture), and small escort ship sprites trailing the
  flagship on the map at close zoom.
  Also for Step 7H (sneaking into a town): a top-down night town by culture (streets, roofs,
  walls, squares, doors of tavern / smuggler / governor marked with small signs), the cloaked
  captain (4 directions, walk / creep, 2-3 frames), guards with lanterns (4 directions,
  culture uniforms), light pools and dithered sight cones, a detection meter in the HUD, and a
  night street backdrop for the guard duel. Likely its own part (G8c).
- **G9 Treasure maps, chart, minimap:** parchment with stipple-hatched land, shore shading strokes,
  portolan rhumb lines from a 16-point compass rose (fleur-de-lis north), small mountains, trees,
  a tiny ship, sometimes a sea monster; torn notches, burnt corner, water stain, fold creases;
  smoothed coastline; the hint in calligraphy on the sheet; scale bar in leagues; red-ink X.
- **G10 UI:** parchment panels with ornate pixel frames, goods icons, HUD icons, title screen.

Each part done when: screenshots `/tmp/kilo/gfx-<part>-fine.png` and `-retro.png`, no console
errors, PALETTE.length 256, frame time within section 1, nothing else changed.
Final: Debug report-only `docs/GFX-DEBUG.md`, one fix task.

## Final check: leftovers to fix (with GFX-DEBUG)
- Malta flag: red field with a white eight-pointed Maltese cross (flags 12x8 and larger).
  Small flags (below 12x8): plain white cross reaching the edges, centred (not Nordic offset).
  Never the centred floating cross (it reads as Switzerland).
- Maltese galleys: sails with white and blue stripes bearing a red Maltese cross.
- Maniots flag: red field with a gold double-headed eagle in the centre (after the banner of
  Krokodeilos Kladas in Mani, 1464). Small flags: simplified gold two-headed shape on red.
  Not the 1821 white flag with the blue cross (revolutionary, later).
- Unused string TREASURE_FOUND_PLAIN: use it or remove it.
- Check stats of the newer ship ids: bertone, polacca, karamursel, sayka, buss.
