# PLAN-HD: third display mode "Ελαιογραφία" (Oil painting)

Status (2026-12-28): **all steps O0-O11 done, including the optional O10, one commit per
step; the three R3-1 ships (galleass, great galleon, caravel) painted afterwards; check report in `docs/OIL-DEBUG.md`.** Progress is written in the "Progress" table at the end. This file replaces the earlier PLAN-HD (HD vector art drawn in code,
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
6. Faces: **two variants** per culture, role and sex. Neighbouring ports must not show the same
   face. The spouse has the same face everywhere (tavern, wedding, log).
7. Ships move: oars row and sails change and swell; galleys carry bow guns.
8. Fine and Retro stay exactly as they are and open by double-click as before.
9. The new rules for oared ships and brave crews (**R1-1**) and the tavern wedding (**R2-1**) were
   written in the main repository and merged here. They are not to be written again.

## What is in the code today (read 2026-12-28, after the merge)

- `CONFIG.GFX_MODES: { fine: 1, retro: 0.5 }`; `settings.gfxMode` is `"fine"` or `"retro"`, saved
  under `SETTINGS_KEY` and the legacy key `mn1600_gfx`. `setGfxMode` switches in place
  (`applyGfxMode`, no reload). Options entry `display` and `Shift+R` toggle the two.
- The game autosaves (`autosaveNow`, `autosaveOnHide`).
- Ships: 15 looks at plan time (galley, galliot, bracera, chaika, brigantine, carrack, galleon,
  pinnace, fluyt, hulk, bertone, polacca, karamursel, sayka, buss); 18 after the R3-1 pull
  (plus galleass, galleon_great, caravel). 29 factions with a flag.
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
| Portraits: tavern | **tavern keeper, man (9 cultures) and woman (8 cultures; no Cossack port has one)**, two variants each | 34 | 0.025 | 0.9 |
| Portraits: governor | two per culture | 18 | 0.025 | 0.5 |
| Portraits: others | merchant, shipwright, fence, pirate chief, enemy captain (9 cultures x 2 variants each = 90); player, man and woman (36); spouse, man and woman (36); famous captains (8, one each) | 170 | 0.025 | 4.3 |
| Battle | fortress on the shore by culture; damage, smoke and fire by code | 6 | 0.07 | 0.4 |
| Duel and assault | backdrops: ship deck, town wall and gate by culture, night street | 8 | 0.20 | 1.6 |
| **Fencers** | painted pose frames (guard, hit, and warning / attack / parry at three heights, about 12 frames) for 6 costume groups (western man, western woman, Ottoman and Barbary, Greek / Maniot / Uskok, Cossack, town guard); the timing and rules of the duel stay | 72 | 0.025 | 1.8 |
| **Hideouts** | hideout coves, southern and northern (one cove is already counted in the port scenes); the map mark is in the map group | 1 more | 0.30 | 0.3 |
| **Rivers** | river texture and banks on the map (counted in the map group, about 0.15); river port scenes (the 3 counted in the port scenes, 0.9) | - | - | 0 more |
| **Effects** | gun smoke, fire and splash as small painted frame strips; sinking is done by code on the painted ship (heel, settle, foam), no pictures | 3 strips | - | 0.2 |
| **Title screen** | one painting, 1920 x 1080 (measured 0.37 on the Candia sample); lettering by code | 1 | 0.37 | 0.4 |
| UI | parchment and panel textures, frame pieces, goods icons | - | - | 0.5 |
| Optional | six landmark harbours (Candia with the Koules, Venice, Constantinople, Malta, Algiers, Amsterdam) 1.8; wedding and tavern interior 0.5 | 8 | - | 2.3 |
| **Total** | **31.0 MB** (optional O10 included) | | | |

- `index.html` is 5.2 MB today, so the whole game would be about **36 MB**. Fine and Retro
  players need only the 5.2 MB file.
- Portrait size: 320 x 384 px, twice the size shown at 720p (measured 22 KB at 288 x 384, 35 KB
  at 384 x 512).
- Two faces per culture, role and sex (decided). A port takes the variant its nearest port of
  the same culture does not have, so neighbours differ. With two faces a third nearby port
  can repeat one of them.
- The spouse's face is fixed when the couple marry and is the same in the tavern, at the wedding
  and in the log.
- The talking mouth of the generated portraits has no painted second frame in this plan.
- Ship atlases at lower quality (WebP 80 instead of 90) would be about 8.4 MB instead of 10.7;
  to be judged by eye in step O1.
- Kept as in Fine (no pictures planned): the night town of the sneak, treasure maps, the chart,
  the minimap, text and HUD.

## Steps

One session each. After each: game playable in all three modes, Fine and Retro pixel-identical,
no console errors, old saves load, commit. Each art step starts with samples shown at 720p;
pictures enter `oil/` only after they are approved.

| Step | What | MB this step | MB so far |
|---|---|---|---|
| **O0** | The mode itself, no pictures: third choice in Options (EL / EN), storage, autosave + reload, loader for `oil/` with fallback to Fine, check of the 9 pixel read-backs, `AGENTS.md` / `DESIGN.md` rules. Oil looks like Fine. | 0 (code about +0.02) | 0 |
| **O1** | Ships: galleon, galley, brigantine on the map and in battle (views, sail states that change and swell, rowing oars, bow guns on the galleys by code, wake, shadow), flags of the 29 factions. Other ship types stay Fine. | 2.2 | 2.2 |
| **O2a** | Ships: carrack, hulk, fluyt, bertone, pinnace, polacca. | 5.8 | 8.0 |
| **O2b** | Ships: galliot, bracera, chaika, karamursel, sayka, buss. | 2.8 | 10.8 |
| **O3** | Map: painted sea and land from the game's own map data, coast, rivers and banks, ice, night; town icons, hideout marks and landmarks. | 2.2 | 13.0 |
| **O4** | Port scenes: 16 pictures chosen by culture, size, river (3) and hideout (1); flag and time of day by code. | 4.8 | 17.8 |
| **O5** | Portraits A: tavern keeper (man and woman) and governor, two variants; neighbour rule; spouse face. | 1.3 | 19.1 |
| **O6** | Portraits B: merchant, shipwright, fence, pirate chief, enemy captain, player, spouse, famous captains. | 4.3 | 23.4 |
| **O7** | Battle: fortress on the shore by culture; effects (smoke, fire, splash strips; sinking by code). | 0.6 | 24.0 |
| **O8** | Duel and assault backdrops; fencers (pose frames, 6 costume groups). | 3.4 | 27.4 |
| **O9** | UI textures and goods icons; title screen painting. | 0.9 | 28.3 |
| **O10** | Landmark harbours, wedding and tavern interior, second hideout cove. | 2.6 | 30.9 |
| **O11** | Sharper Oil canvas on large screens (draw at the window's resolution instead of 1280 x 720); Debug report `docs/OIL-DEBUG.md`. | 0 | 30.9 |

Done-check for every step, besides the line above the table: the MB actually added are measured
and written into this table next to the estimate.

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

## Progress

| Step | State | MB added (measured) | Commit |
|---|---|---|---|
| O0 | done: third choice in Options (EL / EN), reload with autosave, loader with fallback, rules in AGENTS.md. Fine and Retro screenshots (title, map) byte-identical before and after. | 0 (index.html +5 KB) | this commit |
| O1 | done: galleon, galley and brigantine painted on the map and in battle (16 views, three sail states with cross-fade, swelling canvas, rowing / resting / shipped oars and bow guns drawn by code, soft outline, shadow, night tint, sinking). The game's own flag sits on the painted mast top (no painted flags, 0 MB). Galley sheets repainted without cannon. Fine and Retro screenshots byte-identical. Tested in Chromium only. | 2.18 (index.html +17 KB) | this commit |
| O2a | done: carrack, hulk, fluyt, bertone, pinnace, polacca (36 sheets painted, 6 atlases). The view is now chosen by the heading measured on each picture, because the painted in-between views are not exactly 22.5 degrees apart (known fault: on the round ships several in-between views are turned only 0-10 degrees, so turning shows about 8-10 distinct views instead of 16). Fine and Retro byte-identical. | 4.44 (total 6.63) | this commit |
| O2b | done: galliot, bracera, chaika (oars and bow guns by code), karamursel, sayka, buss. All 15 looks of the game are now painted. `sheet_check.py` checks every sheet for a transparent background; one hulk sheet from O2a was repainted. Same known fault as O2a on the in-between views. | 2.05 (total 8.68) | this commit |
| O3 | done: painted sea (wave texture over the game's own sea colours, so depth, ice, storm and night stay), painted land tiles built in the game from the coast polygons and terrain grids (Mediterranean, green, rock and northern textures, hill shading, shallows, surf, sand rim), night / dusk / dawn tint, painted town icons (6 cultures x village / town / city) and hideout camps. Rivers are the game's own ribbons. Left as in Fine: landmarks (lighthouses, windmills), toll castles, clouds, gulls, fishing boats, wind waves, wakes; no separate ice texture. | 1.00 (total 9.69) | this commit |
| O4 | done: 16 painted harbour panoramas in the port screen banner (6 cultures x small / large, 3 river towns, 1 hideout cove), the owner's flag flies from the painted bare pole, night / dusk tint by code. The banner is a 5:1 strip, so the pictures are stored as 1584 x 312 strips and weigh less than planned. The map behind a modal page is now painted too. Known faults: the bastion carries a carved lion relief in every culture; no moving ships, gulls or chimney smoke in the painted banner. | 2.16 (total 11.85) | this commit |
| O5 | done: 72 painted portraits (tavern keeper man / woman, governor, merchant; 9 cultures; two faces each), gilt frame by code. Neighbour rule: a port never has the same face as its nearest port (checked on all 413 ports: 0 cases); with only two faces about half of the second-nearest ports still share one. Spouse: the same picture in the tavern, at the wedding and in the captain's log (tested by marrying the keeper of Candia). No talking animation in Oil. | 1.63 (total 13.49) | this commit |
| O6 | done: 152 more portraits: shipwright, fence, pirate chief, enemy captain, spouse (woman / man), player (man / woman), two faces each for 9 cultures, and the 8 famous captains. Seen working: new-game pages, story page, hideout chief, fence, encounter, famous captain, wedding. The player's face no longer changes with specialty or age (two faces per culture and gender, chosen by the captain's name). | 3.57 (total 17.06) | this commit |
| O7 | done: sea battle. Painted wave texture over the battle sea, 14 painted fortresses (7 cultures, one picture for a fort on the top shore and one for the right shore) set on the game's own coast shape, soot on battered walls, painted flames, painted smoke puffs, splashes, muzzle flashes and hit bursts (one 4 x 3 atlas). Night / dusk follow the game. Still by code: the gun pixels in the embrasures, the fort's own rising smoke column, the surf dashes, the sinking debris and the flag. Tested in Chromium: open-sea fight, 6 fort cases, three damage levels, day / dusk / night. Fine and Retro byte-identical. | 1.77 (total 18.84) | this commit |
| O8 | done: duel. 8 painted stages (deck with an enemy galley or a galleon alongside; fortress yard and street, each in a Latin, an eastern and a northern version) and 9 painted fencer sheets of 8 poses each (guard, wind-up, lunge, parry, struck, kneeling, lying, victory): Venetian, Iberian, northern, Maltese, Uskok / Cossack, Greek, corsair, Ottoman, and a woman captain. Soft shadow, breathing in guard, hit flash, tumble over the rail with a painted splash, dusk / night tint. If both would wear the same clothes the enemy takes a neighbouring sheet. The assault pages are text panels and need no picture. Known limits: one pose per action, so the height (high / mid / low) shows only in the word label, the sparks and the blade trails, not in the arm; no cheering crew, no moving sea behind the rail, no torn cloth; the painted fencers stand 1.45 times further apart than in Fine because the painted blades are longer. Tested in Chromium: three stages, rail fall, kneel, fall on land, night, 8 costume cases. Fine and Retro byte-identical. | 3.39 (total 22.23) | this commit |
| O9 | done: painted title picture (Candia at dusk with the Koules and a galley, the standard of St Mark on the painted pole), also used behind the menu pages (new voyage, options, keys, about, hall of fame, exit); fine paper grain over the game's own parchment panels (the frames, buttons and text stay as they are); 22 painted goods icons (the 21 goods and the provisions), drawn a little larger than in Fine (20 px instead of 16). Not painted: the small HUD icons (coin, crew, hull ...), buttons, the illuminated M, the dark HUD theme; no moving ships or gulls on the title. Tested in Chromium: title, new-game page, port page, market. Fine and Retro byte-identical. | 0.25 (total 22.48) | this commit |
| O10 | done: six landmark harbours with their own picture (Candia with the Koules and the arsenal sheds, Venice, Constantinople, Malta, Algiers, Amsterdam), chosen by port id; second hideout cove (about half of the hideouts use it); painted tavern interior behind the tavern page (Latin tavern, eastern coffee house, northern alehouse, pirates' cave) and a painted wedding feast behind the wedding charter. Known limits: the page covers most of the interior picture, so only its edges show; every landmark keeps the same lion bastion at the right as the flag stand, also in Constantinople, Algiers and Amsterdam; no interior for the other pages (governor, shipyard, market). Tested in Chromium: the six ports, two hideouts, four taverns, wedding. Fine and Retro byte-identical. | 1.84 (total 24.32) | this commit |
| O11 | done: on a window larger than 1280 x 720 the Oil screen canvas is doubled (2560 x 1440) and scaled down smoothly by the browser, so painted pictures, text and frames are sharp instead of blocky; all drawing code still works in 1280 x 720 units (only the screen context's transform calls are wrapped, and only in Oil). A frame counter goes back to the plain canvas if the game stays under 30 frames per second. Memory cap for decoded pictures (about 260 MB). Debug report in `docs/OIL-DEBUG.md` (10 faults and limits, with line numbers). Tested in Chromium and, for the first time, in Firefox: 59-stop tour with 0 errors. Not measured: speed of the doubled canvas on a real graphics card. Fine and Retro byte-identical. | 0 (total 24.32) | this commit |
| R3-1 ships | done: after pulling R3-1 from the main repo (merge, rules untouched), the three new looks are painted in the same way as the others (16 views, three sail states): galleass (ten oars a side and three bow guns drawn by code; its broadside ports are part of the painting), great galleon and caravel. No change to `index.html` was needed. Tested in Chromium: map (16 headings, half and furled sails), battle (8 headings, three sail states), firing (galleass: bow volley at a target ahead, broadside at a target abeam; the other two: broadside only), shipyard lists in Venice, Constantinople and a Spanish port (text lists, no ship pictures, as in Fine). Same known fault on the in-between views (measured error up to 16, 25 and 18 degrees); the galleass is painted with two or three masts depending on the view. Fine and Retro byte-identical, also to the main repo. | 2.64 (total 26.97) | this commit |
| R3-1 ships, fix | done: (1) galleass repainted with three masts and three lateen sails in all 16 views, same hull, colours and flag place; (2) every view of the three R3-1 ships is now within 10 degrees of its heading (worst before: galleass 16, great galleon 25, caravel 18; worst now: 9, 9, 9). At most two paintings per view (`tools/view_fix.py`: one-ship pictures with a pose guide and the two neighbouring views as references). Where two paintings did not give the heading, the view is the mirror image of its painted twin on the other side: galleass 3, 7, 15 and great galleon 7. Found on the way: the caravel was painted the wrong way round (bow where the stern belongs) in its east-facing views, so views 0, 1, 2, 3, 13, 14, 15 are now mirror images of the west-facing paintings 8, 7, 6, 5, 11, 10, 9. In mirrored views the light falls from the other side. Tested in Chromium and Firefox: map 16 headings, battle 16 headings and three sail states, galleass bow volley and broadside; 0 errors. Fine and Retro byte-identical. No change to `index.html`. | 0.16 (total 27.13) | this commit |
| R4 | done: playtest fixes R4-1 .. R4-6 (foreign symbols off the generic harbours, duel arm lines, sea drift, land tiles, painted rivers and clouds, lion on the duel galley only for a Venetian enemy); see `docs/OIL-DEBUG.md`. | 0.00 | several commits |
| R6 | done: monuments on the harbour banners, approved list in `docs/OIL-MONUMENTS.md` (72 ports, each checked for its state in 1600). 66 monuments are separate small pictures drawn on top of the unchanged generic harbour painting (`ports/mon-<id>`), 6 are whole scenes (`ports/landmark-<id>`: Monemvasia, Sarakiniko hideout, Oitylo, Porto Kagio, Kardamyli, Karpathos). Tools: `tools/monuments.json` (descriptions), `tools/monuments.py` (windows, check sheet), `build_oil.py` `port_monuments`. Check sheet: `docs/hd-sample/oil/tests/monuments-sheet-A.jpg`, `-B.jpg`, `-C.jpg`. Tested in headless Firefox: 8 port pages. Fine and Retro byte-identical. Bologna left out (not a port in the game). | 1.71 (total 28.84) | three commits (groups A, B, C) |

Final size: `oil/` 27.13 MB in 311 pictures (plan estimate 31.0 MB; 24.32 MB in 308 pictures at O11, +2.81 MB for the three R3-1 ships); `index.html` 5.29 MB (5.21 MB before O0).
