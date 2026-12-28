# PLAN-HD: third display mode "Ελαιογραφία" (Oil painting)

Status (2026-12-28): **plan only, waiting for approval. No step below may change `index.html`
before it is approved.** This file replaces the earlier PLAN-HD (HD vector art drawn in code,
steps HD0-HD11, and the gameplay step GP1); see "History" at the end.

## Decisions already taken

1. A third choice **"Ελαιογραφία" / "Oil painting"** in the display setting, next to Fine and Retro.
   Fine and Retro are not removed and their look does not change in any way.
2. Switching to or from Oil **reloads the page**; the setting is stored where the display mode is
   stored today, and saved games are the same for all three modes.
3. The pictures are made with an image model (GPT Image 2.6 Sunburst), not drawn in code: detailed
   oil painting of about 1600, dramatic light, the same in all pictures. Style reference:
   `docs/hd-sample/oil/candia-harbour.png`.
4. The pictures live in a folder next to `index.html`.
5. Ships: oblique view on the map and in battle, 16 views, plain sails (the nation shows only on
   the flag), three sail states (set, half, furled), thin soft outline. Flag, oars and bow guns are
   drawn by code on top of the painted hull.
6. The new rules for oared ships and brave crews (**R1-1**) and the tavern wedding (**R2-1**) were
   written in the main repository and merged here. They are not to be written again.

## What is in the code today (read 2026-12-28, after the merge)

- `CONFIG.GFX_MODES: { fine: 1, retro: 0.5 }`; `settings.gfxMode` is `"fine"` or `"retro"`, saved
  under `SETTINGS_KEY` and the legacy key `mn1600_gfx`. `setGfxMode` switches in place
  (`applyGfxMode`, no reload). Options entry `display` and `Shift+R` toggle the two.
- The game autosaves (`autosaveNow`, `autosaveOnHide`).
- Ships: 17 types, 15 looks (galley, galliot, bracera, chaika, brigantine, carrack, galleon,
  pinnace, fluyt, hulk, bertone, polacca, karamursel, sayka, buss). 29 factions with a flag.
- Ports: 413, of six cultures (northern 129, venetian 92, ottoman 72, iberian 52, barbary 39,
  greek 29); 90 are river ports.
- Portraits come from the G7 generator: 9 cultures (venetian, ottoman, barbary, greek, iberian,
  northern, maltese, uskok, cossack) x 8 roles (tavern keeper, merchant, governor, shipwright,
  fence, pirate chief, captain, player), plus spouse and 8 famous captains; 40 x 48 logical units
  on screen. Every port has its own generated face.
- Tavern keeper: a woman in the 20 ports of `CONFIG.TAVERN_KEEPER_WOMEN`, a man elsewhere
  (`getTavernKeeperGender`). Since R2-1 the keeper can be married, and then the spouse is shown
  with the keeper's portrait.

## How the Oil mode works

- `settings.gfxMode` gets a third value `"oil"`. The Options entry cycles Fine -> Retro -> Oil.
  `Shift+R` keeps toggling Fine / Retro only (it switches in place; Oil needs the reload).
- Choosing Oil, or leaving it: save the settings, autosave the running game, reload the page; the
  game comes back in the same place from the autosave. In a screen that cannot be autosaved the
  new mode starts with the next launch, and the Options screen says so.
- **Oil = the Fine renderer plus painted pictures where a picture exists.** Anything without a
  picture yet is drawn exactly as in Fine. So the game is complete and playable after every step,
  and the art can arrive in parts.
- Folder `oil/` next to `index.html`, plain `.webp` files, loaded on demand (only what the current
  screen needs) and released when not needed. If the folder or a file is missing, that element
  falls back to Fine; with no folder at all the Oil choice is shown as unavailable.
- `index.html` alone must still start and play (Fine and Retro), offline, by double-click.
- Tested on this machine (Chromium 159, Firefox 162): a picture loaded from a folder with
  `file://` can be drawn, but the canvas it was drawn on can no longer be read back
  (`getImageData` throws). The game reads pixels back in 9 places, all on sprite caches
  (`pixelizeSprite` and similar). Rule for Oil: painted pictures are drawn only onto the screen or
  onto caches that are never read back. Step O0 checks the 9 places. Fallback if one cannot be
  avoided: wrap the pictures as text inside `.js` files (tested, readable), which costs +33% MB.
- Fine and Retro: no drawing function of theirs is edited; Oil branches sit behind
  `settings.gfxMode === "oil"`. Check in every step: Fine and Retro screenshots of the touched
  screens are pixel-identical before and after.

Rules to change in `AGENTS.md` / `docs/DESIGN.md` when step O0 is approved:

| Rule today | New wording |
|---|---|
| One file `index.html`, no external images | One file, **except** the optional folder `oil/` (painted pictures for the Oil mode only). The game runs without it. |
| Two modes, Fine and Retro | Three modes: Fine, Retro, Oil. Fine and Retro rules unchanged. |
| All drawing uses PALETTE | Unchanged for Fine and Retro. Oil pictures are free colour; code-drawn parts in Oil (flags, oars, guns, smoke, text) may use in-between colours. |

## Picture list and sizes

Sizes marked "measured" come from the samples in `docs/hd-sample/oil/`, saved as the game would
use them. The others are estimates from those. Nothing else is in the game folder: the big source
sheets stay in `docs/`.

| Group | What | Count | Each | MB |
|---|---|---|---|---|
| Ships, done as samples | galleon 1.15, galley 0.56, brigantine 0.41 (measured; 16 views, 3 sail states, sail layers) | 3 | - | 2.1 |
| Ships, to do | carrack, hulk, fluyt, bertone (about 1.1 each); pinnace, polacca, karamursel (about 0.7); galliot, bracera, chaika, sayka, buss (about 0.42) | 12 | - | 8.6 |
| Flags | one small flag per faction (measured 3.5 KB) | 29 | 0.004 | 0.1 |
| Map | sea, three kinds of land, rock, ice (measured 1.0 MB together); sand, forest, snow, river (about 0.7); town icons by culture and size, castles, lighthouses, windmills (about 0.5) | about 30 | - | 2.2 |
| Port scenes | per culture a small town and a large city (12), hideout cove (1), river port for three groups of cultures (3); time of day by code | 16 | 0.30 (measured, 1600 x 900) | 4.8 |
| Portraits: tavern | **tavern keeper, man (9 cultures) and woman (8 cultures; no Cossack port has one)** | 17 | 0.025 | 0.4 |
| Portraits: governor | one per culture | 9 | 0.025 | 0.2 |
| Portraits: others | merchant, shipwright, fence, pirate chief, enemy captain (9 each = 45); player, man and woman (18); spouse, man and woman (18); famous captains (8) | 89 | 0.025 | 2.2 |
| Battle | fortress on the shore by culture; damage, smoke and fire by code | 6 | 0.07 | 0.4 |
| Duel and assault | backdrops: ship deck, town wall and gate by culture, night street | 8 | 0.20 | 1.6 |
| UI | parchment and panel textures, frame pieces, goods icons | - | - | 0.5 |
| Optional | six landmark harbours (Candia with the Koules, Venice, Constantinople, Malta, Algiers, Amsterdam) 1.8; wedding and tavern interior 0.5 | 8 | - | 2.3 |
| **Total** | without optional **23.1 MB**, with optional **25.4 MB** | | | |

- `index.html` is 5.2 MB today, so the whole game would be about **28 to 31 MB**. Fine and Retro
  players need only the 5.2 MB file.
- Portrait size: 320 x 384 px, twice the size shown at 720p (measured 22 KB at 288 x 384, 35 KB
  at 384 x 512).
- One face per culture, role and sex. Today every port has its own generated face; in Oil all
  taverns of one culture show the same keeper. Two variants each would add 0.4 MB for the tavern
  keepers and 2.9 MB for all portraits.
- The spouse married in a tavern (R2-1) uses the tavern keeper's portrait, as in the code today.
- The talking mouth of the generated portraits has no painted second frame in this plan.
- Ship atlases at lower quality (WebP 80 instead of 90) would be about 8.4 MB instead of 10.7;
  to be judged by eye in step O1.
- Kept as in Fine (no pictures planned): duel fencers and their animation, the night town of the
  sneak, treasure maps, the chart, the minimap, text and HUD.

## Steps

One session each. After each: game playable in all three modes, Fine and Retro pixel-identical,
no console errors, old saves load, commit. Each art step starts with samples shown at 720p;
pictures enter `oil/` only after they are approved.

| Step | What | MB this step | MB so far |
|---|---|---|---|
| **O0** | The mode itself, no pictures: third choice in Options (EL / EN), storage, autosave + reload, loader for `oil/` with fallback to Fine, check of the 9 pixel read-backs, `AGENTS.md` / `DESIGN.md` rules. Oil looks like Fine. | 0 (code about +0.02) | 0 |
| **O1** | Ships: galleon, galley, brigantine on the map and in battle (views, sail states, cross-fade, code-drawn oars, guns, wake, shadow), flags of the 29 factions. Other ship types stay Fine. Needs the three ships approved first. | 2.2 | 2.2 |
| **O2a** | Ships: carrack, hulk, fluyt, bertone, pinnace, polacca. | 5.8 | 8.0 |
| **O2b** | Ships: galliot, bracera, chaika, karamursel, sayka, buss. | 2.8 | 10.8 |
| **O3** | Map: painted sea and land from the game's own map data, coast, rivers, ice, night; town icons and landmarks. | 2.2 | 13.0 |
| **O4** | Port scenes: 16 pictures chosen by culture, size, river and hideout; flag and time of day by code. | 4.8 | 17.8 |
| **O5** | Portraits A: tavern keeper (man and woman) and governor. | 0.6 | 18.4 |
| **O6** | Portraits B: merchant, shipwright, fence, pirate chief, enemy captain, player, spouse, famous captains. | 2.2 | 20.6 |
| **O7** | Battle: fortress on the shore by culture. | 0.4 | 21.0 |
| **O8** | Duel and assault backdrops. | 1.6 | 22.6 |
| **O9** | UI textures and goods icons. | 0.5 | 23.1 |
| **O10** | Optional: landmark harbours, wedding and tavern interior. | 2.3 | 25.4 |
| **O11** | Sharper Oil canvas on large screens (draw at the window's resolution instead of 1280 x 720); Debug report `docs/OIL-DEBUG.md`. | 0 | 25.4 |

Done-check for every step, besides the line above the table: the MB actually added are measured
and written into this table next to the estimate.

## Open choices

1. Faces: one per culture, role and sex (in the table), or two variants (+2.9 MB)?
2. Ship quality: WebP 90 (10.7 MB) or WebP 80 (about 8.4 MB), after a side-by-side in O1.
3. The optional step O10: in or out.

## Samples and tools (not part of the game)

- `docs/hd-sample/oil/`: style reference, ship sheets (`sheets2/`), map textures (`tex/`), painted
  maps from the game's data (`map-out/`), test pages `ship-test.html`, `battle-test.html`,
  `brigantine-test.html` with `ship-test-assets/`, tools in `tools/`.
- State of the samples: galleon, galley and brigantine are **not yet approved**. Known faults: the
  galley's painted cannon sits beside the stern awning in the three views heading up; the galley's
  half sail is not on the same mast in every view; map mountains read as grey blotches; towns are
  a placeholder mark; rivers untested.

## History

- The first PLAN-HD (HD vector art in code replacing Fine and Retro, steps HD0-HD11) is dropped.
- Its gameplay step GP1 (oared ships fire from the bow, rowers, brigantine, brave crew) was
  implemented in the main repository as **R1-1** and merged here together with **R2-1** (marry
  the tavern keeper) on 2026-12-28. The code is the reference for those rules; the GP1 text is in
  the git history of this file (last version in commit `cc63904`).
