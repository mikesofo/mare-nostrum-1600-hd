# PLAN-HD: HD graphics for the whole game

Goal: replace the pixel-art look with smooth HD vector art drawn in code (see
`docs/hd-sample/hd-sample.html` + `hd-sample.png`: Candia harbour, galleon + galley, open sea,
Venetian governor portrait). Gameplay, data, STRINGS, saves and sounds stay EXACTLY the same,
EXCEPT the approved gameplay change GP1 (oared ships: bow guns, rowers, brave crew) at the end of this file.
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

## GP1 Gameplay change: oared ships (bow guns, rowers, brave crew) (rev. 4, 2026-12-28)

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
- The brigantine is an oared ship too: it fires forward only, a weak volley from a few small guns
  (2 balls of 4 damage). In return it has a clear lead in speed and turning under oars, so that it
  can get away from stronger ships.

**Brave crew** (Greek `Γενναίο πλήρωμα`)

- In a boarding each man of a brave crew counts as 1.3 men.
- Brave: Maniots, Uskoks, Cossacks, pirates, Barbary corsairs, Knights of Malta, and the crew of
  every brigantine. Merchant ships and state fleets count 1.
- It does not stack (a Maniot crew in a brigantine counts 1.3, not 1.69). Player and enemies alike.
- Shown with a short explanation on the nation screen (for the nations that have it, next to their
  present perk) and in the brigantine's details, in Greek and English.

**Rowers**

- All difficulty levels: crew morale changes speed and turning **under oars** only:
  80 and above +10%, below 40 -15%, below 25 -25%. Nothing changes under sail.
- Hard and Hardest only: fatigue. Rowing without pause in a sea battle wears the rowers out; they
  recover while the ship sails or lies stopped. This also applies to enemy galleys.
- A small fatigue gauge in the battle HUD; the oars move more slowly when the rowers are tired.

### Which ships

Guns are keyed on the ship **type** (`bowGuns` data in `SHIPS`); rower rules are keyed on `hasOars`.
Both are data, not logic. Every ship with oars now fires from the bow only.

| Ship type (`SHIPS`) | Look | Guns | Rower rules |
|---|---|---|---|
| `galley` | galley | bow only | yes |
| `galley_start` | galley | bow only | yes |
| `galiot` | galliot | bow only | yes |
| `fusta` | galliot | bow only | yes |
| `galliot_light` (Uskok) | bracera | bow only | yes |
| `chaika` (and any oared Cossack ship, which is drawn as chaika) | chaika | bow only | yes |
| `brigantine` | brigantine (today a sail look with 5 guns per side; becomes an oared look, see "Brigantine look") | **bow only** (decided, rev. 4) | yes, with its own oar bonus |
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
| Hull damage per ball | `round(3 + 0.6 * cps)` | by piece: `HEAVY: 8`, `MEDIUM: 6`, `SMALL: 4`, `LIGHT: 3` |
| Crew damage per ball | 1 | heavy / medium / small 1, light 2 (swivels sweep the deck) |
| Reload, player / enemy | 2.0 / 2.4 s | `RELOAD_MULT: 2.0` -> 4.0 / 4.8 s |
| Fort assault range | 165 / 145 | unchanged |

### All ships: today and proposed

Player figures; "dmg/s" is with every volley on target (broadside reload 2.0 s, bow 4.0 s).
Hull, top speed (under sail) and turn rate (under sail) are not changed by GP1 for any ship.
Changes are in **bold**: crew of `galley` and `galley_start`, guns of the seven oared ships, the
brigantine's oar bonus, and brave crew.

| Ship | Hull | Crew (`maxCrew`) | Speed | Turn | Oars: speed, turn | Guns/side | Today: volley, dmg/s | GP1: battery, volley, dmg/s | Brave crew (boarding x1.3) |
|---|---|---|---|---|---|---|---|---|---|
| galley | 135 | 90 -> **110** | 65 | 1.75 | x1.00, x1.00 | 7 | 28, 14.0 | **bow: 1 heavy + 2 light, 14, 3.5** | by faction |
| galley_start | 110 | 75 -> **100** | 61 | 1.80 | x1.00, x1.00 | 5 | 18, 9.0 | **bow: 1 heavy + 2 light, 14, 3.5** | by faction |
| galiot | 80 | 55 | 71 | 2.15 | x1.00, x1.00 | 4 | 10, 5.0 | **bow: 1 medium + 2 light, 12, 3.0** | by faction |
| fusta | 65 | 45 | 75 | 2.35 | x1.00, x1.00 | 3 | 10, 5.0 | **bow: 1 medium + 1 light, 9, 2.25** | by faction |
| galliot_light | 60 | 40 | 77 | 2.45 | x1.00, x1.00 | 3 | 10, 5.0 | **bow: 1 medium + 1 light, 9, 2.25** | by faction |
| chaika | 65 | 45 | 73 | 2.35 | x1.00, x1.00 | 3 | 10, 5.0 | **bow: 1 medium + 1 light, 9, 2.25** | by faction |
| brigantine | 100 | 60 | 68 | 2.00 | **x1.40, x1.30** | 5 | 18, 9.0 | **bow: 2 small, 8, 2.0** | **always** |
| galleon_small | 135 | 65 | 53 | 1.25 | no oars | 4 | 10, 5.0 | unchanged | by faction |
| bertone | 125 | 60 | 55 | 1.35 | no oars | 5 | 18, 9.0 | unchanged | by faction; never as a merchant |
| nave (carrack) | 120 | 50 | 47 | 1.35 | no oars | 4 | 10, 5.0 | unchanged | by faction; never as a merchant |
| pinnace | 85 | 55 | 75 | 2.15 | no oars | 4 | 10, 5.0 | unchanged | by faction |
| fluyt | 115 | 55 | 50 | 1.15 | no oars | 3 | 10, 5.0 | unchanged | by faction; never as a merchant |
| hulk | 130 | 65 | 43 | 1.05 | no oars | 3 | 10, 5.0 | unchanged | by faction; never as a merchant |
| polacca | 95 | 45 | 61 | 1.65 | no oars | 3 | 10, 5.0 | unchanged | by faction; never as a merchant |
| karamursel | 105 | 50 | 50 | 1.45 | no oars | 3 | 10, 5.0 | unchanged | by faction; never as a merchant |
| sayka | 72 | 36 | 55 | 1.85 | no oars | 2 | 8, 4.0 | unchanged | by faction; never as a merchant |
| buss | 75 | 32 | 47 | 1.75 | no oars | 2 | 8, 4.0 | unchanged | by faction; never as a merchant |

"By faction" = x1.3 for Maniots, Uskoks, Cossacks, pirates, Barbary corsairs and Knights of Malta,
x1 for everyone else (see "Brave crew"). The eight "never as a merchant" types are the game's
`MERCHANT_SHIP_TYPES`: an enemy in one of them is a merchant and counts 1.

- Galley against galleon: at best 3.5 against 5.0 damage/s, and only with the bow held on target;
  the galleon can fire on either side almost all the time. Against a bertone it is 3.5 against 9.0.
- Brigantine: 9.0 -> 2.0 damage/s, the weakest guns of all ships (a buss has 4.0). It is meant to
  run or to board, not to trade shots.
- **Side effect to decide:** the brigantine is the starting ship of Venice (`NATIONS.venice.ship`), so a
  Venetian career would start with the weakest guns in the game. It is also in the Venetian
  shipyard list, in the Malta and Tuscany fleets, and used by bounty hunters and by some famous
  captains (Barbary, corsairs, Malta); all of these get the new brigantine.
- Boarding with the new crews, both ships at full crew against a galleon_small (65): `galley` 110
  gives a 63% crew share, `galley_start` 100 gives 61%; the duel advantage starts above 60%
  (`DUEL_CREW_EDGE`, unchanged). Before: 58% and 54%.
- More crew also raises wages and food for these two ships and their weight in
  `getBattleShipStrength` (enemy galleys attack more readily). Check in Code mode that minimum-crew
  rules and enemy crew sizes that derive from `maxCrew` still make sense.
- These figures come from the formulas above. They have not been simulated or play-tested.

### Rowers: proposed numbers (new `CONFIG.ROWERS`)

Applies to every ship with `hasOars`. "Under oars" means the oar floor is what is driving the ship
(sail drive below the oar floor); a ship sailing on a good wind is not rowing.

**Oar speed (decided):** a fixed base, independent of wind strength, equal to today's oar speed in a
moderate wind. "Moderate" is taken as the middle of the game's wind range (0.36 to 1.0), `REF_WIND: 0.68`.

```
oarSpeed  = topSpeed * OAR_BASE * headWind * moraleFactor * fatigueFactor
headWind  = 1 - 0.25 * headOn * strong
headOn    = max(0, cos(angle between the bow and the direction the wind blows from))   // 1 dead ahead, 0 abeam or aft
strong    = clamp((windStrength - 0.68) / (1.0 - 0.68), 0, 1)                           // 0 at moderate or lighter, 1 at strongest
sailSpeed = as today (sail fill x point of sail x wind strength)
speed     = max(sailSpeed, oarSpeed)        // sails and oars together are never slower than oars alone
```

- With all sails furled (sail level 0) the ship still stops, as today; that is also how rowers rest.
- With any sail set, the oar speed no longer shrinks with a partly set sail.
- On the map the other existing factors (fleet, crew, navigation skill, latitude, ice, river) still
  apply to the final speed. Fatigue is battle only, so on the map `fatigueFactor = 1`.

| Setting | Today | GP1 |
|---|---|---|
| `OAR_BASE` in battle, player | 0.26 x wind strength: 9% of top speed in the lightest wind, 18% moderate, 26% strongest | fixed 18% (0.26 x 0.68) |
| `OAR_BASE` in battle, enemy | 0.28 x wind strength: 10% / 19% / 28% | fixed 19% (0.28 x 0.68) |
| `OAR_BASE` on the map, player | 0.24 x sail fill x wind strength: up to 9% / 16% / 24% | fixed 16% (0.24 x 0.68) |
| Strong head wind | no special rule | down to x0.75, only above moderate strength and only from ahead |
| Sails and oars together | the larger of the two drives | the larger of sail speed and oar speed (decided) |
| Morale 80+ | no effect | oar speed and oar turn x1.10 |
| Morale 40-79 | no effect | x1.00 |
| Morale 25-39 | no effect | x0.85 |
| Morale below 25 | no effect | x0.75 |
| Under sail | - | no change at any morale |
| Where morale applies | - | battle **and map** (decided) |
| Enemy ships | - | no morale value exists; factor x1.00 |

Consequence to expect: under oars a galley becomes faster than today in light winds and slower than
today in strong winds (26% -> 18% of top speed at the strongest wind, 13% dead into it).

**Brigantine oar bonus (decided, numbers proposed):** two new optional fields in `SHIPS`,
`oarSpeedMult` and `oarTurnMult` (default 1). `brigantine: oarSpeedMult 1.40, oarTurnMult 1.30`.
They multiply the oar speed and the turn rate only while the oars drive the ship (oar speed above
sail speed), exactly like the morale factor. Under sail the brigantine is unchanged (68, 2.00).

| Under oars (player, battle, calm morale, no head wind) | Oar speed = top speed x 0.177 x mult | Turn rate under oars |
|---|---|---|
| **brigantine** | **16.8** | **2.60** |
| galliot_light | 13.6 | 2.45 |
| fusta | 13.3 | 2.35 |
| chaika | 12.9 | 2.35 |
| galiot | 12.6 | 2.15 |
| galley | 11.5 | 1.75 |
| galley_start | 10.8 | 1.80 |

The brigantine rows 24% faster than the next oared ship and 46% faster than a galley, and out-turns
every ship in the game. Sailing ships have no oar speed at all, so dead upwind and in light airs it
leaves them behind (open-sea escape needs a gap of 185 for 5 s).


Fatigue, sea battles only (decided; never on the map), player and enemy:

| Setting | Easy, Normal | Hard | Hardest |
|---|---|---|---|
| Fresh to exhausted, rowing without pause | no fatigue | 90 s | 60 s |
| Exhausted to fresh while sailing | - | 60 s | 80 s |
| Exhausted to fresh while stopped (sails furled) | - | 40 s | 55 s |
| Effect on oar speed and oar turn | - | none until half tired, then falling evenly to x0.60 when exhausted | same |
| Start of each battle | - | fresh | fresh |

- Head wind, morale and fatigue multiply (worst case x0.75 x 0.75 x 0.60 = x0.34 of the oar base).
- HUD: a small gauge next to the reload and sail bars (`ROWERS`), three states by colour:
  fresh / tired (half) / spent. Hidden on ships without oars and on Easy / Normal.
- Oar animation: stroke rate follows the oar factor; oars lie still when the ship sails or stops.
- A battle saved mid-fight stores the two fatigue values; older saves load as fresh.

### Brave crew (new `CONFIG.BRAVE_CREW`)

How boarding counts crew today (`startDuel`): `crewShare = playerCrew / (playerCrew + enemyCrew)`;
above 60% the enemy captain loses stamina (down to 65% at a full advantage). Relics with a
`boarding` bonus (Malta +15%, Maniot revenge +10%, pistols +5%) already multiply the player's crew.
There is no penalty for the player when the enemy has more men; guards and bounty hunters ignore crew.

GP1:

```
weight(crew)  = BRAVE_CREW.MULT (1.3) if the crew is brave, else 1          // one flag, never 1.3 x 1.3
playerMen     = state.crew x weight(player) x (1 + relic boarding bonus)    // relics as today
enemyMen      = enemyCrew x weight(enemy)
crewShare     = playerMen / (playerMen + enemyMen)                          // rest of startDuel unchanged
```

| Who | Brave when |
|---|---|
| Player | nation is `maniots`, `uskoks`, `barbary` or `malta` (`BRAVE_CREW.NATIONS`), **or** the ship in the fight is a `brigantine` |
| Enemy | faction is `maniots`, `corsairs`, `cossacks`, `barbary` or `malta` (`BRAVE_CREW.FACTIONS`) and the ship is not a merchant (`isMerchant`), **or** the ship is a `brigantine` |
| Everyone else | weight 1: all merchants, and the fleets of Venice, the Ottomans, Spain, France, England, the Dutch, Genoa, Tuscany, Denmark, Sweden, the Hansa, Poland and the rest |

Read from the code: "pirates" are the faction `corsairs` (the Uskok player nation also sails under
it); Cossacks are an enemy faction only, not a playable nation, so the nation screen shows brave
crew for four nations: Knights of Malta, Barbary, Maniots, Uskoks.

Examples at full crew (share of the player; the edge starts above 60%):

| Player | Enemy | Today | GP1 |
|---|---|---|---|
| brigantine 60 (brave) | galleon_small 65, state fleet | 48% | 55% |
| brigantine 60 (brave) | nave 50, merchant | 55% | 61% |
| brigantine 60 (brave) | pirate fusta 45 (brave) | 57% | 57% |
| Venetian galley 110 | Barbary galiot 55 (brave) | 62% (67% with the new crew) | 61% |
| Maltese galley_start 100 (brave) | Ottoman galley 110 | 45% (48% with the new crews) | 54% |
| Maniot galiot 55 (brave) | Ottoman galley_start 100 | 42% | 42% |

(The last row: 42% today is against the old crew of 75; against 100 it would be 35% without brave.)

- The duel result line (`DUEL_CREW_LINE`) shows the weighted share and marks a brave side.
- Assumption: relic boarding bonuses stay as they are and multiply on top of brave crew.
- Assumption: a brave faction's merchant ship counts 1; a brigantine counts 1.3 whoever sails it.
- Not included: any new penalty for the player when outnumbered. Brave enemies only make the
  player's crew edge harder to reach.
- Text clash to fix: the Maniot perk already reads `Ξιφομάχος (+1), γενναίο πλήρωμα` /
  `Fencer (+1), brave crew`, where "brave crew" means morale gains +25%
  (`MANIOT_MORALE_GAIN_MULT`). Proposed: reword that perk to the morale effect (see "Text
  changes") so that "brave crew" has one meaning. The morale bonus itself is not changed.

### Brigantine look (HD art, sample only)

- Today the brigantine uses a sail look (square fore sail, lateen main, no oars drawn). In HD it is
  an oared look: Mediterranean, low and narrow, open hull, **10 oars per side**, two lateen sails
  (tall main mast amidships, shorter fore mast), a few small guns in the bow. Clearly smaller than
  the galley and not a small copy of it: brown hull, no stern pavilion, no spur.
- Painted like the galley and the galleon: 16 views, plain sails, three sail states (set, half,
  furled); flag, oars and bow guns are drawn by code.
- Sample files: `docs/hd-sample/oil/sheets2/brigantine-*.png`, atlas
  `docs/hd-sample/oil/ship-test-assets/brigantine.webp`, test page
  `docs/hd-sample/oil/brigantine-test.html`. Hull length on a 1280x720 canvas: map 42 px
  (galley 56, galleon 64), battle 72 px (galley 97, galleon 124).
- Size of the sample atlas (16 views, three sail states, two sail layers): 0.42 MB as WebP
  (galley 0.57 MB, galleon 1.18 MB).
- Not yet approved; no other ship, port or portrait is to be made before the three are approved.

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
- Enemy brigantines use the same `BOW_ATTACK`, but with 2 small guns they depend on boarding or on
  running. Check in Code mode that `getBattleShipStrength` reads the new battery, so that a
  brigantine runs from a stronger player and closes on a weaker one. Bounty hunters and famous
  captains that sail brigantines get the new ship as it is; review their strength values there.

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
| `Δυνατός κόντρα άνεμος κόβει το κουπί έως 25%.` | `A strong head wind slows the oars by up to 25%.` |
| `Στα πανιά το ηθικό δεν αλλάζει την ταχύτητα.` | `Under sail, morale does not change speed.` |
| `Δύσκολο / Πολύ δύσκολο: το συνεχές κουπί στη ναυμαχία κουράζει τους κωπηλάτες.` | `Hard / Hardest: rowing without pause in battle tires the rowers.` |
| `Ξεκουράζονται όταν πλέεις με πανιά ή σταματάς.` | `They recover while you sail or lie stopped.` |

| `Το μπριγαντίνο έχει το πιο γρήγορο κουπί και την πιο γρήγορη στροφή.` | `The brigantine has the fastest oars and the quickest turn.` |

The battle HUD picks the hint, the warning and the gauge by the player's ship.

Brave crew:

| Key | Greek | English |
|---|---|---|
| `BRAVE_CREW` (new, label) | `ΓΕΝΝΑΙΟ ΠΛΗΡΩΜΑ` | `BRAVE CREW` |
| `BRAVE_CREW_DESC` (new, nation screen line and ship details) | `ΓΕΝΝΑΙΟ ΠΛΗΡΩΜΑ: στο ρεσάλτο κάθε άνδρας μετράει 1,3` | `BRAVE CREW: in boarding each man counts as 1.3` |
| `BRAVE_CREW_SHORT` (new, where space is tight: shipyard line, duel result) | `ΓΕΝΝΑΙΟ ΠΛΗΡΩΜΑ ×1,3` | `BRAVE CREW ×1.3` |
| `NATION_PERKS.fencing_1_morale` (changed) | `Ξιφομάχος (+1), ηθικό +25%` (was `Ξιφομάχος (+1), γενναίο πλήρωμα`) | `Fencer (+1), morale gains +25%` (was `Fencer (+1), brave crew`) |
| Help, group `BATTLE` (new text row) | `Γενναίο πλήρωμα: στο ρεσάλτο κάθε άνδρας μετράει 1,3 (Μανιάτες, Ουσκόκοι, Κοζάκοι, πειρατές, Μπαρμπαριά, Μάλτα, κάθε μπριγαντίνο).` | `Brave crew: in boarding each man counts as 1.3 (Maniots, Uskoks, Cossacks, pirates, Barbary, Malta, every brigantine).` |

- Nation screen: the dossier box at the bottom left has three lines today (type, ship, perk). For
  Malta, Barbary, Maniots and Uskoks it gets a fourth line with `BRAVE_CREW_DESC`, under the perk
  line, which stays as it is; the box grows by one line. If Venice (or any nation) starts in a
  brigantine, the same line is shown for it.
- Brigantine details: `BRAVE_CREW_SHORT` in the shipyard line of the brigantine (buy list and
  own fleet) and in the ship's line on the captain's fleet page.
- All new lines must fit at 1280x720 in both languages without the ellipsis.

### Code touch list (for Code mode; split in four small steps)

1. **GP1-a guns:** `CONFIG.BOW_GUNS`, `bowGuns` data, `isBowGunShip`, `isTargetOnBow`, bow branch in
   `fireBroadside` (arc, range, pieces, reload, muzzle at the bow), enemy `BOW_ATTACK`, the same
   check in `window.debugBattleSim`, hint / warning / help strings. `brigantine` gets `bowGuns`
   (2 small) like the other oared ships.
2. **GP1-b oars and morale:** `CONFIG.ROWERS` (`OAR_BASE`, `REF_WIND`, `HEAD_WIND_MAX: 0.25`, morale
   steps), one `getOarSpeedFactor(ship, wind, morale, fatigue)` used by the battle (player and enemy)
   and the map; morale applied to turning while under oars; `maxCrew` of `galley` and
   `galley_start`; `oarSpeedMult` / `oarTurnMult` (brigantine 1.40 / 1.30); `OARS` help group.
3. **GP1-c fatigue:** fatigue values on `b.player` / `b.enemy`, Hard / Hardest only, enemy rest rule,
   HUD gauge, oar stroke rate, battle save / restore.
4. **GP1-d brave crew:** `CONFIG.BRAVE_CREW` (`MULT: 1.3`, `NATIONS`, `FACTIONS`),
   `isBraveCrew(side)`, the two weights in `startDuel`, the duel result line, the nation screen
   line, the shipyard / fleet line, the Maniot perk text, the help row.

### Done when

- Player in a galley: `Q` and `E` both fire forward, share the reload, and show `BOW_WARN` when the
  enemy is outside the arc; in a galleon `Q` / `E` behave exactly as before.
- Enemy galleys turn their bow on the player to fire and never fire sideways or astern.
- `window.debugBattleSim` (200 battles each way) run for galley against galleon_small and the win
  rates written here. No target rate: the galley is meant to lose a pure gun duel.
- Under oars the measured speed is the same at wind strength 0.36, 0.68 and 1.0 with the wind abeam
  or aft, and 25% lower at 1.0 dead ahead; with sails and oars together the speed is never below
  the oar speed.
- Under oars the measured speed and turn rate match the morale table at morale 90, 60, 30 and 20,
  in battle and on the map; under sail they are identical at all four.
- `galley` holds 110 men and `galley_start` 100; old saves with these ships load unchanged.
- Brigantine: `Q` and `E` fire 2 small balls forward; under oars it is measurably the fastest and
  the quickest-turning oared ship (table above); under sail its speed and turn are as before.
- Brave crew: the crew share in the duel matches the examples table for the six cases; a Maniot
  crew in a brigantine counts 1.3; merchants and state fleets count 1; the nation screen shows the
  extra line for exactly Malta, Barbary, Maniots and Uskoks, in both languages.
- Hard and Hardest: time to exhaustion and to recovery match the fatigue table within 5%; Easy and
  Normal show no gauge and no fatigue; an enemy galley visibly rests.
- Help screen and battle hint correct in Greek and English; no clipped text at 1280x720.
- Old saves load; sailing-ship battles give the same results as before (same seed, same outcome).

### Decisions (2026-12-28)

1. `brigantine` is an oared ship: bow guns only, a weak volley (2 small pieces, 4 damage each), and
   in return a clear lead in speed and turning under oars (proposed x1.40 and x1.30). This replaces
   the rev. 3 decision that it keeps its broadsides.
2. `maxCrew`: `galley` 110, `galley_start` 100. `DUEL_CREW_EDGE` stays at 0.6.
3. Oar speed has a fixed base, independent of wind strength, equal to today's in a moderate wind;
   a strong head wind cuts it by up to 25%; sails plus oars are never slower than oars alone;
   morale and fatigue apply on top.
4. Morale changes the oars on the map as well as in battle. Fatigue exists only in sea battles.
5. Brave crew: x1.3 per man in boarding for Maniots, Uskoks, Cossacks, pirates, Barbary corsairs,
   Knights of Malta and every brigantine crew; x1 for merchants and state fleets; no stacking;
   player and enemies; shown on the nation screen and in the brigantine's details (EL / EN).
6. Brigantine art: Mediterranean oared look, 10 oars per side, two lateen sails, small bow guns,
   clearly smaller than the galley; 16 views, three sail states; flag, oars and guns by code.

Open points:

1. Venice starts in a brigantine. Keep it (a boarding and escape start), or give Venice another
   starting ship?
2. The Maniot perk text is reworded so that "brave crew" has one meaning (proposal above).
3. Relic boarding bonuses multiply on top of brave crew (assumption).

Assumption to confirm in Code mode: "moderate wind" = strength 0.68, the middle of the game's range.
