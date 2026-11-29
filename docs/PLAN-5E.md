# PLAN: Step 5E - Treasure maps

Source: `docs/STEP5.md` part 5E. Rules: `AGENTS.md`. One file (`index.html`), offline, no libraries,
palette only, old-book UI, all text in `STRINGS.el` / `STRINGS.en`, all tuning in `CONFIG`.
Never read or edit the FONTS, MAP DATA or TERRAIN DATA blocks. No server.

## Key check (verified in code, do this first)

- `T` is free: no `KeyT` handler anywhere.
- `D` is NOT free. It steers right in sailing and battle (`7304`, `7517`), pans the chart (`6896`),
  moves down in menus (`6772`, `6787`, `7033`), and is a duel parry (`3883`). STEP5 says to pick a
  free key if taken, so digging uses **`R`** (no `KeyR` anywhere). `T` opens the Maps view at sea.
- Update `CONTROLS_HINT` (el `504`, en `859`) with `T:MAPS R:DIG` / `T:ΧΑΡΤΕΣ R:ΑΝΑΣΚΑΦΗ`, and
  auto-fit the hint to the 314-wide bar; keep `D` for steering/duels unchanged.

## Fixed decisions

- 20 sites generated at New Game from projected `window.MAP_DATA.coast` rings (`COAST_POLYGONS`,
  `1955`). Small rings/islets preferred, quiet coast otherwise, never within
  `TREASURE_PORT_CLEAR_PX` of a port. Saved as lon/lat only (`lon`, `lat` dig point plus
  `seaLon`, `seaLat` landing point); all runtime use goes through `projectLonLat` /
  `worldToLonLat` (`1708`, `1725`).
- Map fragments are drawn directly from `COAST_POLYGONS` (sharp), not from the low-resolution
  chart cache. No port names or markers are drawn on a fragment; only the hint line names a port.
- A full map has an exact X. A single piece has the X fuzzed by `TREASURE_PIECE_FUZZ_DEG`; finding
  the second piece replaces both with one full map (exact X). Fakes use a decoy lon/lat at least
  `TREASURE_FAKE_MIN_SITE_PX` from every real site, so digging there can never hit treasure.
- Digging is allowed on any shore (`R`). Success requires the ship within `DIG_SITE_RADIUS_PX` of
  any undug real site; a map is not required, but the tiny radius makes blind finds negligible.
  Wrong shore, fake X, or a second dig on a dug site = nothing.
- No minimap markers for sites. `SAVE_VERSION` stays 4 (`257`); old saves load with fresh sites
  and empty map state (same pattern as 5D).
- Dig cost is half a day: add `0.5` to `dayProgress`, roll it into `day` if it reaches 1, and let
  the normal sailing day tick settle markets/upkeep.

## Saved state

- `treasureSites: [{ id, lon, lat, seaLon, seaLat }]` (20).
- `maps: [{ id, siteId|null, piece:0|1|null, fake, decoy:{lon,lat}|null, fuzz:{dlon,dlat},
  hint:{portId,dir,days}, foundDay, source }]`.
- `mapDug: {siteId: day}`; `relics: [{siteId, value, day}]`.
- Transient (not saved): `logTab`, `mapIndex`, `tavernMapOffer`, `tavernOfferMsg`.

## CONFIG block (after Famous captains, before `454`)

`TREASURE_SITE_COUNT 20`, `TREASURE_MIN_SEP_DEG`, `TREASURE_PORT_CLEAR_PX`, `TREASURE_ISLET_AREA_MAX`,
`TREASURE_CANDIDATE_LIMIT`, `TREASURE_MAP_SPAN_PX 300`, `TREASURE_PIECE_FUZZ_DEG 0.05`,
`TREASURE_FAKE_MIN_SITE_PX`, `FAKE_MAP_CHANCE 0.25`, `FAKE_MAP_HAVEN_CHANCE 0.55`,
`FAKE_MAP_HAVENS ["milo","vitylo"]`, `MAP_FIND_CHANCE 0.22`, `MAP_FAMOUS_CHANCE 0.7`,
`TAVERN_GIFT_CHANCE 0.08`, `TAVERN_SELLER_CHANCE 0.4`, `MAP_PRICE_MIN/MAX`,
`DIG_LAND_RANGE_PX 26`, `DIG_SITE_RADIUS_PX 12`, `DIG_AMBUSH_CHANCE 0.2`,
`DIG_AMBUSH_PORT_PX 380`, `DIG_GOLD_MIN/MAX`, `DIG_RELIC_CHANCE`, `DIG_RELIC_MIN/MAX`,
`DIG_CLUE_CHANCE`, `TREASURE_RELIC_MAX`, `TREASURE_DAYS_PER_SCREEN`.

## STRINGS (el `600-626`, en `960-981`; plus log keys)

`TREASURE_NO_MAPS`, `TREASURE_MAP_FULL`, `TREASURE_MAP_PIECE`, `TREASURE_MAP_DUG`,
`TREASURE_HINT_1`, `TREASURE_HINT_N` (`{days} {dir} of {port}`), `TREASURE_DIRS` (8 words),
`LOG_TAB_CAPTAIN`, `LOG_TAB_MAPS`, `LOG_MAPS_HINT`, `LOG_RELICS`,
`TREASURE_DIG_PROMPT`, `TREASURE_NOTHING`, `TREASURE_FOUND`, `TREASURE_FOUND_PLAIN`,
`TREASURE_RELIC_LINE`, `TREASURE_CLUE`, `TREASURE_AMBUSH`, `TREASURE_MAP_FOUND`,
`TREASURE_TAVERN_GIFT`, `TREASURE_OFFER`, `TREASURE_BOUGHT`, `BTN_SELL_RELICS`,
`TREASURE_RELICS_SOLD`, `TREASURE_MAP_SAVED`.

## Subtask 1/5 - Data, strings, saved state, site generation and map helpers

Goal: everything exists and is saved; no map can be obtained yet, so gameplay is unchanged.

Touch:
- `CONFIG` block and `STRINGS` keys above; TOC (`93-105`) entries for the new section/helpers.
- New `// === SECTION: TREASURE ===` after the FAMOUS section (`~3504`, before `// === SECTION: BATTLE ===`):
  `generateTreasureSites()`, `findSeaPointNear(lon,lat)`, `grantTreasureMap(opts)`,
  `makeTreasureHint(lon,lat)`, `getTreasureMapEntries()`, `getSiteById`, `getRelicTotalValue`,
  `findLandNear(x,y,range)`, `getNearestUndugSite(x,y,radius)`.
- `generateTreasureSites`: sample up to `TREASURE_CANDIDATE_LIMIT` vertices from `COAST_POLYGONS`
  (prefer smallest area rings), nudge each onto land, find a water landing point, reject near
  `PORTS` (`1772`), greedily pick 20 with `TREASURE_MIN_SEP_DEG`; store lon/lat via
  `worldToLonLat`. Return `[]` safely if coast data is absent.
- `grantTreasureMap`: chooses an undug site not fully mapped; 65% full / 35% missing piece; if the
  site already has one piece, grant the second and merge to one full map. Fake roll creates a
  decoy. Stores hint (`{portId,dir,days}`) and fuzz. No duplicates.
- `state` (`2957`): add the four saved fields and three transient fields. `saveGame` (`2403-2455`)
  saves the four; `loadGame` (`2460+`) restores after `resetNewGame` (`2477`) with validation
  (finite lon/lat inside the bbox, known site ids, piece 0/1/null, capped arrays, fake decoy
  required). `resetNewGame` (`5839+`) clears all four and sets `treasureSites =
  generateTreasureSites()`.

Done when: a New Game logs `state.treasureSites.length === 20`, all points inside the map bbox,
none within a port's clear radius, each has a water landing point; save, reload, Continue keeps
the same site coordinates; a v4 save without the fields loads and gets 20 sites; no console errors.

Commit: `Step 5E (1/5): treasure data, sites and saved state`

## Subtask 2/5 - Finding and buying maps

Goal: maps enter the collection from prizes, famous captains, a tavern gift and a shady seller.

Touch:
- `resolveSeaBattle` WIN (`3635-3680`): after loot/crew/deeds roll `MAP_FIND_CHANCE`
  (`MAP_FAMOUS_CHANCE` after a famous defeat); call `grantTreasureMap({fakeChance:0})`, set
  `summary.mapFound`, and set `state.hudNoticeText = t("TREASURE_MAP_FOUND")`.
- `openTavernScreen` (`5762`): roll `TAVERN_GIFT_CHANCE` for a free real map and set
  `state.tavernOfferMsg`; roll `TAVERN_SELLER_CHANCE` to build
  `state.tavernMapOffer = { price, fake }` (fake = `FAKE_MAP_CHANCE`, or
  `FAKE_MAP_HAVEN_CHANCE` for `note === "pirate_haven"` / `FAKE_MAP_HAVENS`).
- `getTavernItems` / `activateTavernButton` (`5771-5794`): fourth slot shows `BUY MAP` when an
  offer exists (`price` in the offer line, not the label); on buy deduct gold, call
  `grantTreasureMap({fakeChance: offer.fake, source:"tavern"})`, clear the offer, set the bought
  message, `saveGame()`. `TAVERN_BTN_RECTS` (`10272`) becomes 4 columns at x 24/94/164/234, w 62.
- `drawTavernScreen` (`10959-10962`): draw `tavernOfferMsg` first, then the existing message/hint.
  Keep all existing buttons/keys and the two-rumour cap.

Done when: a prize win sometimes shows the chart notice and the chart appears in `state.maps`;
tavern visits sometimes show a chart offer and buying it deducts gold and adds a map; Milo/Vitylo
produce fakes noticeably more often; tavern hire/repay/back and normal battles are unchanged.

Commit: `Step 5E (2/5): maps from prizes and taverns`

## Subtask 3/5 - Maps tab in the log, T key and parchment fragments

Goal: the player can read owned maps at sea, with pieces/fakes drawn as torn parchment fragments.

Touch:
- `toggleLogScreen` (`5796`): accept `tab` and set `state.logTab`; new `openTreasureMaps()` opens
  LOG on `MAPS` from `MAP` only. `T` handler near the LOG keys (`6906`): on `MAP` open the Maps
  tab; on `LOG/MAPS` close; add `KeyT` to `isToggleKey` (`6712`). `R` is not touched here.
- LOG key block (`6917-6925`): `ArrowLeft`/`ArrowRight` switch `CAPTAIN`/`MAPS`; on `MAPS`,
  `Up`/`Down` move `state.mapIndex`; Enter/Esc keep closing as now.
- `drawLogScreen` (`10811`): keep header and close button; draw two tab labels; wrap the existing
  captain body in `if (logTab === "CAPTAIN")`; otherwise draw the Maps tab:
  - left column: `TREASURE_MAP_FULL` / `TREASURE_MAP_PIECE` lines, dug marker, selection, scroll;
  - right: `drawTreasureFragment(x,y,w,h,entry)`; empty state `TREASURE_NO_MAPS`;
  - hint line `LOG_MAPS_HINT` and relic line `LOG_RELICS` when relics exist.
- `drawTreasureFragment` (TREASURE section): deterministic torn-edge clip (hash of map id),
  parchment background, `COAST_POLYGONS` clipped to the crop around the site/decoy using
  `TREASURE_MAP_SPAN_PX`, sepia strokes, compass rose, X at the exact or fuzzed point, hint line
  from `TREASURE_HINT_1/N` + `TREASURE_DIRS` + `getPortDisplayName` (`5184`). Never draw ports.
- Keep the minimap (`9646`) untouched.

Done when: `T` opens the Maps tab and `Esc`/`T` closes it; `J` still opens the captain tab and
Left/Right switches tabs in both languages; a fragment shows the correct coastline around its site
with an X and hint and no port labels; two pieces of one site merge into one exact-X chart; a fake
looks plausible; `state.mapDug` sites are marked; the minimap shows no sites.

Commit: `Step 5E (3/5): maps tab and parchment fragments`

## Subtask 4/5 - Digging with R, rewards and shore risk

Goal: sailing close to a mapped shore and pressing `R` sends a landing party with real outcomes.

Touch:
- Input (`7059-7071` area): on `MAP`, `!e.repeat`, `KeyR` -> `attemptShoreDig()`; do not consume
  `A/D/W/S`, Enter/E, C, V, J, P, Escape or debug keys.
- `attemptShoreDig()` in TREASURE: require `screen === "MAP"`, no river, and
  `findLandNear` within `DIG_LAND_RANGE_PX`; spend half a day; if a hostile port is within
  `DIG_AMBUSH_PORT_PX` roll `DIG_AMBUSH_CHANCE`, and on success create a raider near the player
  (`createAiShip` from that port), force a hostile faction, `openEncounterScreen`, and leave the
  site undug. Otherwise `getNearestUndugSite(...DIG_SITE_RADIUS_PX)`: none -> `TREASURE_NOTHING`;
  found -> `claimTreasure(site)`.
- `claimTreasure`: set `mapDug[siteId]`, add gold (`DIG_GOLD_MIN/MAX`) with `addGoldFloat`
  (`5980`), roll a relic (`DIG_RELIC_CHANCE`, value `DIG_RELIC_MIN/MAX`) into `state.relics`, and
  roll `DIG_CLUE_CHANCE` to grant another real map (only if candidates remain). Set one combined
  HUD notice, `saveGame()`, beep.
- Tavern: when relics exist show `BTN_SELL_RELICS` in the free fourth slot (behind a map offer);
  selling adds `getRelicTotalValue()` to gold, clears relics, sets `TREASURE_RELICS_SOLD`.
- `drawHUD` (`9911-10087`): when on `MAP`, near land, no `nearPort`, and no warning, draw a small
  `TREASURE_DIG_PROMPT` panel above the bottom edge. Do not reveal site positions.
- `CONTROLS_HINT` gets `T`/`R`; auto-shrink the hint font to fit 314 px (min ~4.2).

Done when: near a mapped site the prompt appears and `R` gives gold, a relic and occasionally a
clue; dayProgress rises by 0.5; the same site gives nothing a second time; a fake or wrong shore
gives `TREASURE_NOTHING`; a hostile-shore dig can open a normal encounter (site stays undug);
relics sell in the tavern for their value; save/reload keeps dug sites and relics; sailing/trade/
battle/duel/tavern/log still work.

Commit: `Step 5E (4/5): digging, treasure and shore risk`

## Subtask 5/5 - Compatibility, debug helpers and final tuning

Goal: old saves, both languages and test access are solid; nothing in 5E needs hand editing.

Touch:
- `loadGame`: harden the 5E readers (drop bad coordinates/ids, rebuild a missing hint from the
  site, cap maps at 40, relics at `TREASURE_RELIC_MAX`, clamp days). Keep `SAVE_VERSION: 4` and
  the existing v4 resume logic.
- Debug only (`#debug`, block `7073-7138`): `Shift+M` grants one full real map; `Shift+N`
  teleports the ship to the next undug site's `seaLon/seaLat` (clamped, camera updated, beep).
  Keep Shift+G/P/B/F and F behaviour.
- Fit all new text: ellipsis/shrink long hint and tavern labels; verify Greek and English.
- TOC: add `TREASURE` section and `drawTreasureFragment`, `attemptShoreDig`, `claimTreasure`,
  `openTreasureMaps`, `grantTreasureMap`.

Done when: a save made before 5E loads at the same ship position and gains 20 sites; a 5E save
round-trips sites, maps, pieces, dug sites and relics; `#debug` Shift+M/N work and do nothing in a
normal URL; all new text fits in both languages; no console errors.

Commit: `Step 5E (5/5): compatibility, debug helpers and text fit`

## Subtask 6/6 - Debug report-only check

Goal: full browser check of 5E; report only, no `index.html` edits. Write
`docs/TREASURE-DEBUG.md` with browser/version, date, checklist results and at most 10 bugs
`[line] symptom -> expected`.

Checklist: Firefox and Chrome, normal URL and `#debug`; buy a map in Milo (try for a fake), find one
from a prize, view with `T`, dig with `R`; full vs single piece X; fake/wrong shore gives nothing;
piece merge; relic sale; ambush; no minimap markers; save/reload/Continue restores sites/maps/dug/
relics; old v4 save loads at the same position; `SAVE_VERSION` unchanged; Greek/English; no console
errors; sailing/trading/battles/duels/tavern/log unaffected.

Test: the report exists, lists only reproducible findings with line numbers, and no game file
changed. Commit: `Step 5E (6/6): debug report-only check`.

## Acceptance (matches STEP5 5E)

- 20 lon/lat sites on real coast, never in ports, never on the minimap.
- Maps found on prizes, famous captains and a rare tavern event; bought from a shady figure, with
  fakes more common in pirate havens.
- Torn parchment fragments with real coast, compass rose, X, hint and no port names; two pieces
  make one clear map; Maps tab in the log; `T` at sea.
- `R` sends a landing party near a shore; correct site gives gold, a relic and sometimes a clue;
  wrong/fake/digged gives nothing; small hostile-shore risk; half a day passes.
- All new state saved/loaded without a `SAVE_VERSION` bump; both languages; no console errors.

## Plan file commit

After approval, commit only this plan: `Plan for Step 5E`.
