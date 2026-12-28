# PLAN-HD: HD graphics for the whole game

Goal: replace the pixel-art look with smooth HD vector art drawn in code (see
`docs/hd-sample/hd-sample.html` + `hd-sample.png`: Candia harbour, galleon + galley, open sea,
Venetian governor portrait). Gameplay, data, STRINGS, saves and sounds stay EXACTLY the same,
EXCEPT the approved gameplay change GP1 (bow guns for oared ships) at the end of this file.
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
gameplay, data or text change (diff check: only drawing functions touched). Step GP1 below is the
one exception and has its own done-criteria.

## GP1 Gameplay change: bow guns for oared ships (approved 2026-12-28)

This step overrides "gameplay stays the same". It is the only gameplay change in PLAN-HD.
Plan only for now; `index.html` is not changed until the step is run in Code mode.

### Rule

- Oared ships that carry their guns in the bow fire **forward only**. `Q` and `E` both fire the
  same bow volley and share one reload timer.
- Sailing ships stay as they are: `Q` = port broadside, `E` = starboard broadside.
- Enemy oared ships must turn their bow onto the player before they can fire.
- Fort assault uses the same rule (an oared ship points its bow at the fort to fire).

### Which ships (proposal, to be confirmed)

The rule is keyed on the ship's **look**, with one data flag `bowGuns: true` in `OARED_SHIP_LOOKS`,
so it is edited in data, not in logic.

| Ship type (`SHIPS`) | Look | Guns per side today | GP1 |
|---|---|---|---|
| `galley` | galley | 7 | bow only |
| `galley_start` | galley | 5 | bow only |
| `galiot` | galliot | 4 | bow only |
| `fusta` | galliot | 3 | bow only |
| `galliot_light` (Uskok) | bracera | 3 | bow only |
| `chaika` (and any oared Cossack ship, which is drawn as chaika) | chaika | 3 | bow only |
| `brigantine` | brigantine (sail look, `hasOars: true`) | 5 | **stays broadside** (open question 1) |
| all other types (nave/carrack, galleon_small, pinnace, fluyt, hulk, bertone, polacca, karamursel, sayka, buss) | sail looks | 2-5 | unchanged |

- The `galleass` look exists in `OARED_SHIP_LOOKS` but no ship type uses it today. If it is ever
  added it should keep broadsides (that was the point of a galleass); not part of GP1.

### How it works today (read from the code, for reference)

- `fireBroadside(isPlayer, side)`: balls per volley = `clamp(round(cannonsPerSide * 0.6), 2, 4)`;
  hull damage per ball = `round(3 + 0.6 * cannonsPerSide)`; crew damage 1 per ball.
- Arc: target within about 75 degrees of the beam on that side (`isTargetOnBroadside`, dot >= 0.25),
  so the two broadsides together cover about 300 of 360 degrees. Gun carriages traverse up to
  0.42 rad toward the target.
- Range: player check 130, enemy check 115, ball travel 120 (fort: 165 / 145).
- Reload: player 2.0 s, enemy 2.4 s; one timer per ship, already shared by both sides.
- Result today: galley 4 balls x 7 = 28 per volley (14.0 damage/s), galleon 2 x 5 = 10 per volley
  (5.0 damage/s). Both have hull 135. The galley is by far the stronger gun ship today.

### Proposed numbers (new `CONFIG.BOW_GUNS`, all tunable)

| Setting | Broadside (unchanged) | Bow volley (new) |
|---|---|---|
| Firing arc | about 75 deg either way from the beam | `ARC_DEG: 20` either way from the bow (40 total) |
| Carriage traverse | 0.42 rad | `TRAVERSE: 0.18` rad (aim with the helm) |
| Range check, player / enemy | 130 / 115 | `RANGE_MULT: 1.15` -> 150 / 132 |
| Ball travel | 120 | 138 |
| Balls per volley | `clamp(round(cps * 0.6), 2, 4)` | `clamp(round(cps * 0.45), 2, 3)` |
| Hull damage per ball | `round(3 + 0.6 * cps)` | `round((3 + 0.6 * cps) * DAMAGE_MULT)`, `DAMAGE_MULT: 1.25` |
| Volley spread | 0.055 rad between balls | `SPREAD: 0.035` (tight group) |
| Reload, player / enemy | 2.0 / 2.4 s | `RELOAD_MULT: 1.5` -> 3.0 / 3.6 s |
| Fort assault range | 165 / 145 | unchanged |

(`cps` = `cannonsPerSide`, kept as the measure of how heavily a ship is armed.)

Resulting volleys for the player (enemy: same volley, reload 3.6 s):

| Ship | Today: volley, damage/s | GP1: balls x damage = volley | GP1 damage/s, bow on target |
|---|---|---|---|
| galley | 28, 14.0 | 3 x 9 = 27 | 9.0 |
| galley_start | 18, 9.0 | 2 x 8 = 16 | 5.3 |
| galiot | 10, 5.0 | 2 x 7 = 14 | 4.7 |
| fusta, galliot_light, chaika | 10, 5.0 | 2 x 6 = 12 | 4.0 |
| galleon_small (unchanged) | 10, 5.0 | - | 5.0 |

Why the galley should not come out weak against the galleon:

- One bow volley (27) is worth 2.7 galleon broadsides (10), and it outranges the galleon by 15%.
- If the galley keeps its bow on target about 55% of the time, its average is about 5 damage/s,
  the same as a galleon firing every broadside. Hull is equal (135).
- It keeps its other advantages: oars (moves in a calm and against the wind) and turn rate 1.75
  against 1.25, which is what brings the bow round.
- Its real new weakness is intended: no fire to the sides or astern, and none while fleeing.
- These numbers are worked out on paper from the formulas above; they have not been simulated.
  They must be tuned with `window.debugBattleSim` (see Done when).

### Enemy AI

- Sailing enemies: unchanged (PURSUIT / APPROACH / BROADSIDE / FLEE).
- Oared enemies replace BROADSIDE with `BOW_ATTACK`:
  - beyond `BATTLE_AI_PURSUIT_DIST`: PURSUIT as today (already steers at the player's lead point);
  - inside it: keep steering the bow at the lead point, sails 2, and fire when the player is inside
    the bow arc and range (`isTargetOnBow`);
  - closer than `BOW_GUNS.AI_WHEEL_DIST: 45`: wheel away about 100 degrees under oars until the
    distance is above `AI_REATTACK_DIST: 80`, then turn back in for the next volley;
  - FLEE unchanged; a fleeing galley cannot shoot back.
- `getBattleShipStrength` and the stronger/weaker decision are not touched.

### Text changes (STRINGS.el / STRINGS.en and KEY_TABLE)

| Key | Greek | English |
|---|---|---|
| `BATTLE_HINT_BOW` (new) | `A/D: ΤΙΜΟΝΙ, W/S: ΠΑΝΙΑ, Q/E: ΠΛΩΡΙΑ ΚΑΝΟΝΙΑ, ΔΙΑΦΥΓΗ: ΜΑΚΡΙΑ 5δ` | `A/D: STEER, W/S: SAILS, Q/E: BOW GUNS, ESCAPE: DISTANCE 5s` |
| `BATTLE_HINT_ASSAULT_BOW` (new) | `A/D: ΤΙΜΟΝΙ, W/S: ΠΑΝΙΑ, Q/E: ΠΛΩΡΙΑ ΚΑΝΟΝΙΑ, ΔΙΑΦΥΓΗ: ΑΚΡΗ, ΕΚΤΟΣ ΒΟΛΗΣ 5δ` | `A/D: STEER, W/S: SAILS, Q/E: BOW GUNS, ESCAPE: EDGE, OUT OF RANGE 5s` |
| `BOW_WARN` (new) | `Ο ΕΧΘΡΟΣ ΔΕΝ ΕΙΝΑΙ ΜΠΡΟΣΤΑ ΣΤΗΝ ΠΛΩΡΗ!` | `ENEMY NOT AHEAD OF THE BOW!` |
| `BATTLE_HINT`, `BATTLE_HINT_ASSAULT`, `SIDE_WARN` | unchanged, used for sailing ships | unchanged |

Help screen, group `BATTLE` in `KEY_TABLE`:

| Keys | Greek | English |
|---|---|---|
| `Q (;)` | `Αριστερή ομοβροντία (ιστιοφόρα)` | `Left broadside (sailing ships)` |
| `E (ε)` | `Δεξιά ομοβροντία (ιστιοφόρα)` | `Right broadside (sailing ships)` |
| `Q / E` (new row) | `Πλωριά ομοβροντία (πλοία με κουπιά)` | `Bow volley (oared ships)` |

The battle HUD picks the hint and the warning by the player's ship (`isBowGunShip`).

### Code touch list (for Code mode, one small step)

- Data: `CONFIG.BOW_GUNS`; `bowGuns: true` on the five oared looks; strings and KEY_TABLE rows above.
- `isBowGunShip(typeId, factionId, famousId)` and `isTargetOnBow(shooter, target, range)` next to
  `isTargetOnBroadside`.
- `fireBroadside`: when the shooter is a bow-gun ship, ignore `side`, use the bow arc, ranges,
  volley, damage, spread and reload above; muzzle points and smoke at the bow.
- Battle keys: `Q` and `E` unchanged in code (both already call `fireBroadside`); the bow branch
  makes them equivalent.
- Enemy AI: `BOW_ATTACK` mode and the firing check; `window.debugBattleSim` uses the same check.
- Reload duration set when the battle starts; a battle saved before GP1 keeps its stored
  `reloadDuration` until that battle ends (no save format change).
- HD art: the galley sprites show one gun at the bow, and muzzle smoke comes from the bow.

### Done when

- Player in a galley: `Q` and `E` both fire forward, share the reload, and show `BOW_WARN` when the
  enemy is outside the arc; in a galleon `Q`/`E` behave exactly as before.
- Enemy galley turns its bow on the player to fire and never fires sideways or astern.
- `window.debugBattleSim` (200 battles each way): galley against galleon_small wins between 45% and
  55%; if not, tune only `CONFIG.BOW_GUNS` and record the final numbers here.
- Help screen and battle hint correct in Greek and English; no clipped text at 1280x720.
- Old saves load; sailing-ship battles give the same results as before (same seed, same outcome).

### Open questions

1. `brigantine` has oars in the data but a sailing look and 5 guns per side: keep it broadside
   (proposed) or make it a bow-gun ship?
2. Small craft (`fusta`, `galliot_light`, `chaika`): bow only as proposed, or leave them with
   broadsides because they carry only light pieces?
3. Optional aid: a faint firing fan ahead of the bow of the player's oared ship. Not in GP1 unless asked.
