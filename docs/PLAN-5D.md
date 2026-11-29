# PLAN: Step 5D - Famous captains

Source: `docs/STEP5.md` part 5D. Rules: `AGENTS.md`. One file (`index.html`), offline, no libraries,
all text in `STRINGS.el` / `STRINGS.en`, all tuning numbers in `CONFIG`, old-book UI style,
palette only. Never read or edit the FONTS, MAP DATA or TERRAIN DATA blocks. No server.

The Europe map is live: `PORTS` has 390 entries (31 hand-made Aegean ports at `1562`, the rest
generated from `window.MAP_DATA.ports` by `generatePortsFromMapData`, `1677-1742`). Famous
captains must be placed with lon/lat home boxes and converted with `projectLonLat` /
`worldToLonLat`; do not hard-code Europe port ids or pixels.

Each subtask below is one Code session and ends playable with the stated commit.

## Code facts used by this plan (line numbers at commit a50a560)

- TOC: `index.html:91-105`; CONFIG: `112-409`; STRINGS el: `414`, en: `761`; DATA: `1110`;
  FACTIONS: `1112`; REGIONS: `1183`; PORTS base: `1562`; generate ports: `1677-1742`;
  projectLonLat: `1498`; worldToLonLat: `1515`; state: `2723`; saveGame: `2191`;
  loadGame: `2246`; resetNewGame: `4402`; initRelations: `2843`.
- Encounters: `chooseRegionalFactionAndType` `2946`; `createAiShip` `2999`; `initAiShips` `3034`;
  `forceOceanEncounter` `3051`; `openEncounterScreen` `3103`; `adjustRelation` `3114`.
- Battle: `startSeaBattle` `3123`; `resolveSeaBattle` `3235` (WIN replacement at `3278-3286`).
- Tavern: `buildPriceRumour` `4272`; `generateTavernRumours` `4305`; `openTavernScreen` `4325`.
- Sailing: `updateAiShips` `5680`; `updateSimulation` `5975`.
- Map drawing: `drawAiShips` `7483` (faction pennant at `7545-7555`).
- UI: `drawLogScreen` `9284`; `drawTavernScreen` `9362`; `drawEncounterModal` `9590`;
  `drawBattleResultModal` `10520`; `isModalScreen` `10673`; `render` `10784`.
- Input/debug: MAP keydown debug block `5631-5652` (Shift+G gold, P next port, Shift+F duel,
  F first encounter). `#debug` only.
- AI ships are NOT saved: `loadGame` calls `resetNewGame` -> `initAiShips`, so defeated famous
  captains must be filtered after the saved defeated list is read. `SAVE_VERSION` is 4; do not
  bump it (a bump would make every existing v4 Europe save "legacy" and teleport the ship).

## Decisions (fixed for this plan)

- `FAMOUS_CAPTAINS` is an id-keyed object in DATA (near FACTIONS), each entry:
  `id`, `name: {el,en}`, `faction`, `ship`, `home: {lon,lat,rx,ry}` (rx/ry in degrees; convert
  to a world ellipse with `projectLonLat`), `strength` (hull/crew multiplier), `rewardGold`,
  `rep: {factionId: delta, ...}` and `bio: {el,en}`. No historical dates or factual claims in
  bios; legends and tavern talk only.
- The captain bios live in `FAMOUS_CAPTAINS[*].bio` because STEP5 defines them as DATA; every
  UI label, rumour and trophy line still goes through `STRINGS.el` / `.en`.
- `state.famousDefeated` (id -> true) and `state.trophies` (`[{id, day}]`) are the only new
  saved state. Both are defaulted/cleared in `resetNewGame` and restored safely in `loadGame`.
  Old saves without them load normally.
- Home waters are lon/lat ellipses, never pixels. A famous ship patrols inside its ellipse and
  is steered back when it drifts beyond it. No change to normal AI destinations.
- Famous ships are ordinary `state.aiShips` entries with extra fields
  (`famousId`, `homeX/homeY/homeRX/homeRY`), so all existing encounter, battle, duel and respawn
  code keeps working.
- Defeat is detected in the WIN branch of `resolveSeaBattle` from `b.enemy.ref.famousId`.
  A famous captain is removed from `state.aiShips` instead of being replaced; the normal loot
  and crew/deed logic still runs, then an extra reward, big relation deltas, trophy and modal
  line are applied.
- Trophy display: when `state.trophies.length > 0`, the captain's log letter panel
  (`drawLogScreen`, rect `24,131,272,34`) shows a `LOG_TROPHIES` list instead of the static
  letter-of-marque text. When there are no trophies the current letter panel is unchanged.
- Debug only (`#debug`): Shift+B teleports the player next to the next undefeated famous
  captain (cycling) so all 5D cases are testable without sailing to Europe.

## Proposed data (8 captains)

Use these names/homes as written; bios are 1-2 legendary sentences in both languages.

| id | name en / el | faction | ship | home lon,lat (rx,ry) | str | reward |
| --- | --- | --- | --- | --- | --- | --- |
| rhodes_reis | Reis Selim of Rhodes / Ρέις Σελίμ της Ρόδου | ottoman | galley | 28.2, 36.3 (1.2, 0.7) | 1.55 | 320 |
| tunis_renegade | John Ward of Tunis / Τζον Γουόρντ της Τύνιδας | corsairs | galiot | 10.4, 37.0 (1.4, 0.8) | 1.50 | 300 |
| malta_knight | Fra Matteo, the Maltese Knight / Αδελφός Ματτέο, Ιππότης της Μάλτας | malta | brigantine | 14.5, 35.9 (1.1, 0.7) | 1.70 | 360 |
| uskok_senj | Vuk the Uskok / Βουκ ο Ουσκόκος | corsairs | fusta | 15.0, 45.0 (0.9, 0.6) | 1.45 | 280 |
| mani_chief | Petros the Maniot / Πέτρος ο Μανιάτης | maniots | galiot | 22.4, 36.5 (0.8, 0.6) | 1.50 | 300 |
| algiers_reis | Ali Bitchin of Algiers / Αλή Μπιτσίν του Αλγερίου | barbary | galiot | 3.0, 36.9 (1.3, 0.8) | 1.65 | 340 |
| dunkirk_privateer | Claes the Dunkirker / Κλάες ο Δουνκέρκιος | spain | brigantine | 2.4, 51.0 (1.8, 0.8) | 1.60 | 330 |
| ligurian_wolf | The Wolf of Liguria / Ο Λύκος της Λιγουρίας | corsairs | fusta | 8.9, 43.8 (1.1, 0.7) | 1.45 | 290 |

Relation deltas (`rep`) are one big loss with the captain's faction plus gains/losses with
neighbours, for example: Rhodes `{ottoman:-25, venice:+18}`; Tunis
`{corsairs:-25, venice:+15, england:+8}`; Malta `{malta:-30, venice:-12, ottoman:+8}`;
Senj `{corsairs:-20, venice:+12, hre:-8}`; Mani `{maniots:-25, ottoman:+10, venice:-8}`;
Algiers `{barbary:-25, venice:+15, spain:+8}`; Dunkirk
`{spain:-25, dutch:+12, venice:+8}`; Liguria `{corsairs:-25, genoa:+12, venice:+10}`.

## Subtask 1/5 - Famous captain data, strings, saved state and log trophies

Goal: the data exists in DATA, the new state survives save/load, and the captain's log can list
trophies. No captains are spawned or encountered yet, so the game stays exactly as now.

Touch:
- `CONFIG` after the Duel block (`~401`, before `// Ports & tavern`): add a marked
  `// Famous captains (Step 5D)` block with `FAMOUS_SPAWN_CREW_MIN/MAX`,
  `FAMOUS_SPAWN_GOLD_MIN/MAX`, `FAMOUS_SPAWN_CARGO_MIN/MAX`, `FAMOUS_PATROL_DRIFT`,
  `FAMOUS_RUMOUR_CHANCE`, `FAMOUS_LABEL_FONT`, `FAMOUS_REWARD_FALLBACK`, and
  `FAMOUS_TROPHY_MAX` (log line cap).
- `STRINGS.el` (~`557-605`) and `.en` (~`904-950`): add `FAMOUS_ENCOUNTER_TITLE`, `FAMOUS_TAG`,
  `FAMOUS_RUMOUR`, `FAMOUS_DEFEATED`, `FAMOUS_TROPHY`, `LOG_TROPHIES`, `LOG_TROPHIES_COUNT`.
  Greek default, English counterpart next to the existing tavern/log keys.
- `DATA` after `REGIONS`/before `getPortFaction` (`~1329`): add `FAMOUS_CAPTAINS` using the table
  above, each with `name`, `faction`, `ship`, `home`, `strength`, `rewardGold`, `rep`, `bio`.
  Add helper `getFamousCaptain(id)` and `getFamousHomePort(def)` (nearest `PORTS` entry to
  `projectLonLat(home.lon, home.lat)`; used by rumours).
- `state` (`~2830`): add `famousDefeated: Object.create(null)` and `trophies: []`.
- `saveGame` (`2191-2240`): save `famousDefeated` and `trophies`.
- `loadGame` (`2246-2452`): read both after relations/metFactions; accept only ids present in
  `FAMOUS_CAPTAINS`; clamp trophy days; dedupe trophy ids. Then filter
  `state.aiShips = state.aiShips.filter(ai => !ai.famousId || !state.famousDefeated[ai.famousId])`.
  Old saves keep empty defaults. Do not change `SAVE_VERSION`.
- `resetNewGame` (`4402-4488`): clear `state.famousDefeated = Object.create(null)` and
  `state.trophies.length = 0` BEFORE the existing `initAiShips()` call.
- `drawLogScreen` (`9335-9353`): when `state.trophies.length > 0`, replace the letter-of-marque
  title/text inside the existing panel with `LOG_TROPHIES` and the trophy names
  (`FAMOUS_CAPTAINS[id].name[state.lang]`, capped by `CONFIG.FAMOUS_TROPHY_MAX`). Otherwise
  render the current letter panel unchanged. Append `LOG_TROPHIES_COUNT` (`{have}`/`{total}`,
  total from `Object.keys(FAMOUS_CAPTAINS).length`) to the deeds line if it fits.
- TOC (`93`, `95`, `104`): add the new CONFIG/DATA/UI helper names.

Must not change: existing log layout when no trophies; `SAVE_VERSION`; save fields for captain,
rank, maps, deeds; loading of old v4 saves; normal tavern/log text.

Test: start a game, open J -> the letter panel is unchanged; set a trophy in the console,
open J -> the trophy name appears; save, reload, Continue -> the trophy remains and no console
errors; a v4 save without the new fields still loads at the same position.

Commit: `Step 5D (1/5): famous captain data, save state and log`

## Subtask 2/5 - Home waters, map labels and special encounters

Goal: the eight famous ships exist in their home waters, are visibly special on the map, and
their encounter panel shows name and bio. Normal AI ships are untouched.

Touch:
- New marked section `// === SECTION: FAMOUS ===` after `ENCOUNTERS`/`adjustRelation` (`~3120`):
  `getFamousHomeRect(def)` (project `home` to world x/y/rx/ry),
  `pickFamousPointInHome(def, angle, radiusFrac)` (returns a water point; reject with
  `isHullOnLand` and `isPointOnLand`, retry 12 times, fall back to
  `getFamousHomePort(def).seaX/seaY`), `createFamousCaptainShip(def)` (uses `SHIPS[def.ship]`,
  `maxHull/hull = maxHull * def.strength`, crew from `FAMOUS_SPAWN_CREW_MIN/MAX`, `ref.gold`
  from `FAMOUS_SPAWN_GOLD_MIN/MAX`, `cargoQty` from `FAMOUS_SPAWN_CARGO_MIN/MAX`, plus
  `famousId`, `homeX/homeY/homeRX/homeRY`, `isMerchant:false`), and `spawnFamousCaptains()`
  (one ship per id not in `state.famousDefeated`). The startup call at `3760` runs before
  `buildLandCollisionGrid` (`5249`): if `!LAND_GRID.cells`, place each ship directly at
  `getFamousHomePort(def).seaX/seaY` and skip the water-point search.
- `initAiShips` (`3034-3048`): after the ten seeded ships call `spawnFamousCaptains()`.
- `updateAiShips` (`5680-5733`): add a `famousId` branch before the normal `distToTarget < 12`
  block: when `distToTarget < 12` OR the ship is outside `1.4 * home radius`, call
  `pickFamousPointInHome` with a new random angle and set `targetX/targetY`; skip the normal
  `pickRandomDestPort` for famous ships. Keep every other branch and the proximity encounter
  trigger identical.
- `forceOceanEncounter` (`3051-3073`): pick only ships with `!ai.famousId` so the regular
  encounter cadence never drags a famous captain out of its home water. Keep the 2-4 day
  cadence and all normal encounter behaviour.
- `drawAiShips` (`7483-7559`): after the existing faction pennant, for `ai.famousId` draw a
  small gold pennant and the captain's name (`FAMOUS_CAPTAINS[ai.famousId].name[state.lang]`)
  in `CPC.WHITE` with a `CPC.BLACK` outline at `CONFIG.FAMOUS_LABEL_FONT`, centred above the
  ship. Do not add labels for normal ships.
- `drawEncounterModal` (`9590-9641`): if `ai.famousId`, use `FAMOUS_ENCOUNTER_TITLE`, draw the
  captain name on the ship-type line, add `FAMOUS_TAG` plus a wrapped 2-line bio under the owner
  line, and keep hull/crew, the notice line and both buttons. Normal encounters render exactly
  as now.
- Debug block (`5631-5652`): add `Shift+B` (only `#debug`): find the next undefeated famous
  captain not currently next to the player, place the player ~30 px away on water, clamp,
  update the camera, and play a beep. Keep Shift+G/P/F/F behaviour.
- STRINGS: bios are drawn from `def.bio[state.lang]` in DATA, not duplicated in STRINGS; the
  new UI keys above stay in STRINGS.
- TOC (`97`, `103`): add the FAMOUS helpers.

Must not change: `createAiShip`, `chooseRegionalFactionAndType`, regular AI destinations and
speeds, `openEncounterScreen`, encounter buttons/keys, battle start, the map's collision tests,
port generation.

Test: `index.html#debug` -> Shift+B cycles all 8 named ships in the right sea areas (Rhodes,
Tunis, Malta, Senj, Mani, Algiers, Channel, Liguria); each shows a name label and its encounter
panel shows name/bio in Greek, L switches to English; plain P still teleports ports and normal
encounters have no label/bio.

Commit: `Step 5D (2/5): home waters and special encounters`

## Subtask 3/5 - Tavern rumours of famous captains

Goal: tavern rumours sometimes name a living famous captain and the waters where they were last
seen; the rumour points roughly at the real home water and marks that port known.

Touch:
- New helper near `buildPriceRumour` (`~4272`): `buildFamousCaptainRumour()` picks a random id
  not in `state.famousDefeated`, finds `getFamousHomePort(def)`, and returns
  `{ text: t("FAMOUS_RUMOUR").replace("{name}", def.name[state.lang]).replace("{place}", getPortDisplayName(homePort, false)), ports: [homePort] }`.
- `generateTavernRumours` (`4305-4323`): with `CONFIG.FAMOUS_RUMOUR_CHANCE`, add the famous
  rumour to `gathered` after the price rumour. Keep the final list capped at 2, so it may
  replace the generic RUMOURS pick; still call `markPortsNamedInText` and `markPortKnown` for
  the returned ports. No famous rumour when all are defeated.
- `STRINGS.el`/`.en` near `RUMOURS`: `FAMOUS_RUMOUR` ("They say {name} was last seen off
  {place}." / Greek equivalent).
- TOC (`97`/`100`): add `buildFamousCaptainRumour`.

Must not change: the always-true price rumour, `RUMOURS` generic pool, maximum of two rumours,
known-port marking, tavern buttons and hiring.

Test: open a tavern several times -> sometimes a rumour names a living famous captain and the
home port; the home port becomes known on the chart; after defeating that captain, no rumour
names them; price rumours still appear and are still true.

Commit: `Step 5D (3/5): tavern rumours of famous captains`

## Subtask 4/5 - Defeat rewards, trophies and permanent removal

Goal: beating a famous captain gives a big reputation change, bonus gold and a trophy, and the
captain never returns. Losing, escaping or sailing away leaves them in place.

Touch:
- New `applyFamousCaptainDefeat(def, ref)` in the FAMOUS section: set
  `state.famousDefeated[def.id] = true`, push `{ id: def.id, day: state.day }` to trophies
  (once), add `def.rewardGold` (or `CONFIG.FAMOUS_REWARD_FALLBACK`), call `adjustRelation` for
  every entry in `def.rep`, `markFactionMet(def.faction)`, `updateVeniceRank()`, and
  `addGoldFloat(def.rewardGold, 118, 70)`.
- `resolveSeaBattle` WIN branch (`3251-3287`): after the existing loot/crew/deeds and before
  the normal respawn block, if `ref && ref.famousId` call `applyFamousCaptainDefeat`, remove
  `ref` from `state.aiShips` with `splice`, and set `summary.famous = ref.famousId` and
  `summary.famousGold = def.rewardGold`; otherwise keep the existing replacement ship exactly.
  ESCAPE and LOSE branches stay untouched (captain remains, cooldown/hull/crew as now).
- `drawBattleResultModal` (`10520-10585`): when `res.famous`, draw `FAMOUS_TROPHY` (name plus
  `+gold`) on the free line at y `95`; shift the Venice relation line/duel line down by 6-8 px
  only if needed, keeping the Continue button and all existing amounts. Do not change normal
  results.
- STRINGS: `FAMOUS_TROPHY`, `FAMOUS_DEFEATED`, `FAMOUS_REWARD` in both languages.
- TOC (`98`/`104`): add `applyFamousCaptainDefeat`.

Must not change: normal loot percentages, crew/deed counting, ship respawn for non-famous
ships, loss/escape consequences, duel result flow, save format beyond the 5D fields.

Test: `#debug` -> Shift+B to a captain -> Attack -> win (guns or boarding duel): result modal
shows the trophy and bonus gold, relation deltas are large, J lists the trophy, and Shift+B no
longer finds that captain; save, reload, Continue -> still gone and trophy kept. Lose/escape
once -> the captain is still there and can be met again.

Commit: `Step 5D (4/5): defeat rewards, trophies and permanent removal`

## Subtask 5/5 - Debug report-only check

Goal: full browser check of 5D; report only, no `index.html` edits (Debug mode rules: max 10
bugs, each with line numbers). Write the report to `docs/FAMOUS-DEBUG.md`; fixes are a later
Code task.

Touch: none in `index.html`. Create/overwrite `docs/FAMOUS-DEBUG.md` with browser/version, date,
checklist result per case, and at most 10 bugs `[line] symptom -> expected`.

Checklist:
- Firefox and Chrome, normal URL and `#debug`: no console errors; title/sailing/trade/tavern/
  battle/duel/log still work.
- All 8 captains spawn once, patrol their own waters, and carry a map label plus name/bio
  encounter panel in both languages; normal ships have no label.
- Rumours: a living captain is named with the right home port; defeated captains never appear.
- Defeat: bonus gold, big relation change, trophy in the log, permanent removal after
  save/reload; lose/escape leaves the captain alive.
- Save/reload/Continue: trophies and defeated list restore; old v4 saves still load at the same
  position; `SAVE_VERSION` unchanged.
- `#debug` Shift+B cycles captains and does nothing without `#debug`.

Test: the report exists, lists only reproducible findings with line numbers, and no game file
changed.

Commit: `Step 5D (5/5): debug report-only check` (report file only)

## Acceptance (matches docs/STEP5.md)

- About 8 named famous captains with faction, ship, home waters, strength, reward and bilingual
  legend bios; they sail their home waters and appear as special encounters (flag + name).
- Tavern rumours sometimes point at a living captain's waters.
- Defeating one gives a big reputation change, bonus gold and a trophy listed in the captain's
  log; defeated captains are gone for good and stay gone after save/reload.
- Both languages work, no console errors, and sailing/trading/battles/duels/tavern/log/save
  still work.

## Plan file commit

After approval, commit this plan (and only this plan) with:

`Plan for Step 5D`
