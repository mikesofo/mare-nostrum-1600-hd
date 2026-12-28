# PLAN-HD: HD graphics for the whole game

Goal: replace the pixel-art look with smooth HD vector art drawn in code (see
`docs/hd-sample/hd-sample.html` + `hd-sample.png`: Candia harbour, galleon + galley, open sea,
Venetian governor portrait). Gameplay, data, STRINGS, saves and sounds stay EXACTLY the same,
EXCEPT the approved gameplay change GP1 (oared ships: bow guns, rowers) at the end of this file.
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

## GP1 Gameplay change: oared ships (bow guns, rowers) (rev. 2, 2026-12-28)

This step overrides "gameplay stays the same" and replaces the first GP1 draft (which tried to keep
the galley as strong as the galleon; that goal is dropped). It is the only gameplay change in PLAN-HD.
Plan only for now; `index.html` is not changed until the step is run in Code mode.

### Rules

**Guns**

- Oared ships that carry their guns in the bow fire **forward only**. `Q` and `E` both fire the same
  bow volley and share one reload timer.
- Sailing ships stay as they are: `Q` = port broadside, `E` = starboard broadside.
- Enemy galleys must turn their bow onto the player before they can fire. Same rule against forts.

**Balance (historical)**

- A galley has clearly less firepower than a galleon: a few guns in the bow, one heavy piece on the
  centre line.
- Its advantages are the oars (moves against the wind and in light airs, turns fast) and the large
  crew when boarding.

**Rowers**

- All difficulty levels: crew morale changes speed and turning **under oars** only:
  80 and above +10%, below 40 -15%, below 25 -25%. Nothing changes under sail.
- Hard and Hardest only: fatigue. Rowing without pause in a sea battle wears the rowers out; they
  recover while the ship sails or lies stopped. This also applies to enemy galleys.
- A small fatigue gauge in the battle HUD; the oars move more slowly when the rowers are tired.

### Which ships

Guns are keyed on the ship's **look** (`bowGuns` data on the oared looks); rower rules are keyed on
`hasOars`. Both are data, not logic.

| Ship type (`SHIPS`) | Look | Guns | Rower rules |
|---|---|---|---|
| `galley` | galley | bow only | yes |
| `galley_start` | galley | bow only | yes |
| `galiot` | galliot | bow only | yes |
| `fusta` | galliot | bow only | yes |
| `galliot_light` (Uskok) | bracera | bow only | yes |
| `chaika` (and any oared Cossack ship, which is drawn as chaika) | chaika | bow only | yes |
| `brigantine` | brigantine (sail look, `hasOars: true`, 5 guns per side) | **broadsides** (open question 1) | yes |
| nave/carrack, galleon_small, pinnace, fluyt, hulk, bertone, polacca, karamursel, sayka, buss | sail looks | broadsides, unchanged | no |

The `galleass` look exists but no ship type uses it today; not part of GP1.

### How it works today (read from the code)

- Broadside (`fireBroadside`): balls = `clamp(round(cannonsPerSide * 0.6), 2, 4)`; hull damage per
  ball = `round(3 + 0.6 * cannonsPerSide)`; crew damage 1 per ball (55% chance against the enemy).
- Arc about 75 degrees either way from the beam, so both sides together cover about 300 of 360
  degrees; carriages traverse 0.42 rad. Range check 130 player / 115 enemy, ball travel 120.
- Reload 2.0 s player / 2.4 s enemy, one timer per ship. Morale already changes reload
  (x0.92 at 80+, x1.10 below 40).
- Oars in battle: a floor on the drive, 0.26 (player, only with sails set) / 0.28 (enemy) of top
  speed, **multiplied by wind strength** (0.36 to 1.0), so oars are slowest in light airs. Oared
  ships keep full turn rate with sails furled; others drop to 0.65.
- Oars on the map (player): floor 0.24.
- Boarding: touching hulls starts the captain's duel; a crew share above 60% lowers the enemy
  captain's stamina (down to 65% at a full advantage).

### Guns: proposed numbers (new `CONFIG.BOW_GUNS` + `bowGuns` per ship type)

| Setting | Broadside (unchanged) | Bow volley (new) |
|---|---|---|
| Firing arc | about 75 deg either way from the beam | `ARC_DEG: 20` either way from the bow |
| Carriage traverse | 0.42 rad | `TRAVERSE: 0.18` rad (aim with the helm) |
| Range check, player / enemy | 130 / 115 | `RANGE_MULT: 1.15` -> 150 / 132 |
| Ball travel | 120 | 138 |
| Hull damage per ball | `round(3 + 0.6 * cps)` | by piece: `HEAVY: 8`, `MEDIUM: 6`, `LIGHT: 3` |
| Crew damage per ball | 1 | heavy / medium 1, light 2 (swivels sweep the deck) |
| Reload, player / enemy | 2.0 / 2.4 s | `RELOAD_MULT: 2.0` -> 4.0 / 4.8 s |
| Fort assault range | 165 / 145 | unchanged |

### All ships: today and proposed

Player figures; "damage/s" is with every volley on target (broadside reload 2.0 s, bow 4.0 s).
Hull, crew, top speed and turn rate are not changed by GP1 for any ship.

| Ship | Hull | Crew | Speed | Turn | Oars | Guns/side | Today: volley, dmg/s | GP1: battery, volley, dmg/s |
|---|---|---|---|---|---|---|---|---|
| galley | 135 | 90 | 65 | 1.75 | yes | 7 | 28, 14.0 | bow: 1 heavy + 2 light, 14, 3.5 |
| galley_start | 110 | 75 | 61 | 1.80 | yes | 5 | 18, 9.0 | bow: 1 heavy + 2 light, 14, 3.5 |
| galiot | 80 | 55 | 71 | 2.15 | yes | 4 | 10, 5.0 | bow: 1 medium + 2 light, 12, 3.0 |
| fusta | 65 | 45 | 75 | 2.35 | yes | 3 | 10, 5.0 | bow: 1 medium + 1 light, 9, 2.25 |
| galliot_light | 60 | 40 | 77 | 2.45 | yes | 3 | 10, 5.0 | bow: 1 medium + 1 light, 9, 2.25 |
| chaika | 65 | 45 | 73 | 2.35 | yes | 3 | 10, 5.0 | bow: 1 medium + 1 light, 9, 2.25 |
| brigantine | 100 | 60 | 68 | 2.00 | yes | 5 | 18, 9.0 | unchanged (broadsides) |
| galleon_small | 135 | 65 | 53 | 1.25 | no | 4 | 10, 5.0 | unchanged |
| bertone | 125 | 60 | 55 | 1.35 | no | 5 | 18, 9.0 | unchanged |
| nave (carrack) | 120 | 50 | 47 | 1.35 | no | 4 | 10, 5.0 | unchanged |
| pinnace | 85 | 55 | 75 | 2.15 | no | 4 | 10, 5.0 | unchanged |
| fluyt | 115 | 55 | 50 | 1.15 | no | 3 | 10, 5.0 | unchanged |
| hulk | 130 | 65 | 43 | 1.05 | no | 3 | 10, 5.0 | unchanged |
| polacca | 95 | 45 | 61 | 1.65 | no | 3 | 10, 5.0 | unchanged |
| karamursel | 105 | 50 | 50 | 1.45 | no | 3 | 10, 5.0 | unchanged |
| sayka | 72 | 36 | 55 | 1.85 | no | 2 | 8, 4.0 | unchanged |
| buss | 75 | 32 | 47 | 1.75 | no | 2 | 8, 4.0 | unchanged |

- Galley against galleon: at best 3.5 against 5.0 damage/s, and only with the bow held on target;
  the galleon can fire on either side almost all the time. Against a bertone it is 3.5 against 9.0.
- These figures come from the formulas above. They have not been simulated or play-tested.

### Rowers: proposed numbers (new `CONFIG.ROWERS`)

Applies to every ship with `hasOars`. "Under oars" means the oar floor is what is driving the ship
(sail drive below the oar floor); a ship sailing on a good wind is not rowing.

| Setting | Today | GP1 |
|---|---|---|
| Oar drive in battle, player / enemy | 0.26 / 0.28 of top speed, x wind strength | same floors, `OAR_WIND_INDEPENDENT: true` (no longer x wind strength) |
| Oar drive on the map (player) | floor 0.24 | unchanged, plus the morale factor |
| Morale 80+ | no effect | oar speed and oar turn x1.10 |
| Morale 40-79 | no effect | x1.00 |
| Morale 25-39 | no effect | x0.85 |
| Morale below 25 | no effect | x0.75 |
| Under sail | - | no change at any morale |
| Enemy ships | - | no morale value exists; factor x1.00 |

Fatigue, sea battles only (`state.battle`, player and enemy):

| Setting | Easy, Normal | Hard | Hardest |
|---|---|---|---|
| Fresh to exhausted, rowing without pause | no fatigue | 90 s | 60 s |
| Exhausted to fresh while sailing | - | 60 s | 80 s |
| Exhausted to fresh while stopped (sails furled) | - | 40 s | 55 s |
| Effect on oar speed and oar turn | - | none until half tired, then falling evenly to x0.60 when exhausted | same |
| Start of each battle | - | fresh | fresh |

- Morale and fatigue multiply (worst case x0.75 x 0.60 = x0.45 of the oar floor).
- HUD: a small gauge next to the reload and sail bars (`ROWERS`), three states by colour:
  fresh / tired (half) / spent. Hidden on ships without oars and on Easy / Normal.
- Oar animation: stroke rate follows the oar factor; oars lie still when the ship sails or stops.
- A battle saved mid-fight stores the two fatigue values; older saves load as fresh.

### Enemy AI

- Sailing enemies: unchanged (PURSUIT / APPROACH / BROADSIDE / FLEE).
- Enemy ships with bow guns replace BROADSIDE with `BOW_ATTACK`: steer the bow at the player's lead
  point and fire when the player is inside the bow arc and range (`isTargetOnBow`); closer than
  `AI_WHEEL_DIST: 45` wheel away about 100 degrees, and turn back in beyond `AI_REATTACK_DIST: 80`.
- Stronger galleys close to board, since that is where their crew counts (the existing strength
  test `getBattleShipStrength` is not changed).
- Hard / Hardest: an enemy galley with spent rowers (fatigue above 85%) stops rowing and sails or
  drifts until it is below 40%, then rows again.
- FLEE unchanged; a fleeing galley cannot shoot back.

### Text changes (STRINGS.el / STRINGS.en)

| Key | Greek | English |
|---|---|---|
| `BATTLE_HINT_BOW` (new) | `A/D: ΤΙΜΟΝΙ, W/S: ΠΑΝΙΑ, Q/E: ΠΛΩΡΙΑ ΚΑΝΟΝΙΑ, ΔΙΑΦΥΓΗ: ΜΑΚΡΙΑ 5δ` | `A/D: STEER, W/S: SAILS, Q/E: BOW GUNS, ESCAPE: DISTANCE 5s` |
| `BATTLE_HINT_ASSAULT_BOW` (new) | `A/D: ΤΙΜΟΝΙ, W/S: ΠΑΝΙΑ, Q/E: ΠΛΩΡΙΑ ΚΑΝΟΝΙΑ, ΔΙΑΦΥΓΗ: ΑΚΡΗ, ΕΚΤΟΣ ΒΟΛΗΣ 5δ` | `A/D: STEER, W/S: SAILS, Q/E: BOW GUNS, ESCAPE: EDGE, OUT OF RANGE 5s` |
| `BOW_WARN` (new) | `Ο ΕΧΘΡΟΣ ΔΕΝ ΕΙΝΑΙ ΜΠΡΟΣΤΑ ΣΤΗΝ ΠΛΩΡΗ!` | `ENEMY NOT AHEAD OF THE BOW!` |
| `BATTLE_ROWERS` (new, gauge label) | `ΚΩΠΗΛΑΤΕΣ` | `ROWERS` |
| `ROWERS_STATE` (new) | `ΞΕΚΟΥΡΑΣΤΟΙ` / `ΚΟΥΡΑΣΜΕΝΟΙ` / `ΕΞΑΝΤΛΗΜΕΝΟΙ` | `FRESH` / `TIRED` / `SPENT` |
| `HELP_GROUP_OARS` (new) | `ΚΟΥΠΙΑ & ΚΩΠΗΛΑΤΕΣ` | `OARS & ROWERS` |
| `BATTLE_HINT`, `BATTLE_HINT_ASSAULT`, `SIDE_WARN` | unchanged, used for sailing ships | unchanged |

Help screen (`KEY_TABLE`), group `BATTLE`:

| Keys | Greek | English |
|---|---|---|
| `Q (;)` | `Αριστερή ομοβροντία (ιστιοφόρα)` | `Left broadside (sailing ships)` |
| `E (ε)` | `Δεξιά ομοβροντία (ιστιοφόρα)` | `Right broadside (sailing ships)` |
| `Q / E` (new row) | `Πλωριά ομοβροντία (πλοία με κουπιά): μόνο προς τα εμπρός` | `Bow volley (oared ships): forward only` |

Help screen, new group `OARS` (text rows, like the `ICE` and `PLUNDER` groups):

| Greek | English |
|---|---|
| `Τα κουπιά δουλεύουν μόνα τους όταν ο άνεμος δεν φτάνει.` | `The oars work by themselves when the wind is not enough.` |
| `Ηθικό 80+: κουπί +10%. Κάτω από 40: −15%. Κάτω από 25: −25%.` | `Morale 80+: oars +10%. Below 40: −15%. Below 25: −25%.` |
| `Στα πανιά το ηθικό δεν αλλάζει την ταχύτητα.` | `Under sail, morale does not change speed.` |
| `Δύσκολο / Πολύ δύσκολο: το συνεχές κουπί στη ναυμαχία κουράζει τους κωπηλάτες.` | `Hard / Hardest: rowing without pause in battle tires the rowers.` |
| `Ξεκουράζονται όταν πλέεις με πανιά ή σταματάς.` | `They recover while you sail or lie stopped.` |

The battle HUD picks the hint, the warning and the gauge by the player's ship.

### Code touch list (for Code mode; split in three small steps)

1. **GP1-a guns:** `CONFIG.BOW_GUNS`, `bowGuns` data, `isBowGunShip`, `isTargetOnBow`, bow branch in
   `fireBroadside` (arc, range, pieces, reload, muzzle at the bow), enemy `BOW_ATTACK`, the same
   check in `window.debugBattleSim`, hint / warning / help strings.
2. **GP1-b morale under oars:** `CONFIG.ROWERS`, `getOarFactor(morale)`, applied to the oar floor and
   to turning while under oars, in battle and on the map; `OARS` help group.
3. **GP1-c fatigue:** fatigue values on `b.player` / `b.enemy`, Hard / Hardest only, enemy rest rule,
   HUD gauge, oar stroke rate, battle save / restore.

### Done when

- Player in a galley: `Q` and `E` both fire forward, share the reload, and show `BOW_WARN` when the
  enemy is outside the arc; in a galleon `Q` / `E` behave exactly as before.
- Enemy galleys turn their bow on the player to fire and never fire sideways or astern.
- `window.debugBattleSim` (200 battles each way) run for galley against galleon_small and the win
  rates written here. No target rate: the galley is meant to lose a pure gun duel.
- Under oars the measured speed and turn rate match the morale table at morale 90, 60, 30 and 20;
  under sail they are identical at all four.
- Hard and Hardest: time to exhaustion and to recovery match the fatigue table within 5%; Easy and
  Normal show no gauge and no fatigue; an enemy galley visibly rests.
- Help screen and battle hint correct in Greek and English; no clipped text at 1280x720.
- Old saves load; sailing-ship battles give the same results as before (same seed, same outcome).

### Open questions

1. `brigantine` has oars in the data but a sailing look and 5 guns per side: keep its broadsides
   (proposed) or make it a bow-gun ship?
2. Boarding: at full crews a galley (90) against a galleon (65) has a 58% crew share, just under the
   60% where the advantage starts, so the "large crew" edge is small today. Raise galley crews
   (for example `galley` 90 -> 110, `galley_start` 75 -> 90), lower `DUEL_CREW_EDGE`, or leave it?
   More crew also means more wages and food.
3. Oar drive no longer scaled by wind strength (so oars are worth more in light airs): accept, or
   keep today's behaviour?
4. Should the morale factor under oars also apply on the map (proposed), or only in battle?
