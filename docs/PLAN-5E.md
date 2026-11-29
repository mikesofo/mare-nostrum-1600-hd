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

- 20 sites at New Game from projected `window.MAP_DATA.coast` rings (`COAST_POLYGONS`, `1955`).
  Prefer islets/small rings, then coast far from ports; never within `TREASURE_PORT_CLEAR_PX`.
  Spread: at most `TREASURE_REGION_MAX` (3) per `getRegionForLonLat` region (the 16 `REGIONS`,
  `1251`), and at least `TREASURE_EAST_MED_MIN` (6) in the Mediterranean east of Sicily
  (`lon >= 15.5`, `30 <= lat <= 46`, region not `black_sea`). Fill the east-Med quota first,
  then the rest. Saved as lon/lat only (`lon,lat` land X plus `seaLon,seaLat` landing point);
  all conversions use `projectLonLat` / `worldToLonLat` (`1708`, `1725`).
- Landing point: the nearest water within `TREASURE_LANDING_MIN_PX/MAX_PX` (8-20) of the coast
  that is not a river and is in the main connected sea. `isMainSeaPoint` uses a one-time coarse
  flood fill from Candia over `LAND_GRID.cells` (`6048`, built at `6689`); lakes, rivers and
  landlocked water are rejected. This is the water the ship can actually reach.
- Map fragments are drawn directly from `COAST_POLYGONS` (sharp), not from the low-resolution
  chart cache. No port names or markers are drawn on a fragment; only the hint line names a port.
- A full map has an exact X. A single piece shows the coast on only one side of a vertical tear
  through its fuzzed X (the X stays visible) and offsets the X by `TREASURE_PIECE_FUZZ_DEG`
  (~0.09 deg, larger than the dig radius); the second piece replaces both with one full map
  (exact X). Fakes use a decoy lon/lat at least
  `TREASURE_FAKE_MIN_SITE_PX` from every real site, so digging there can never hit treasure.
- Digging is allowed on any shore (`R`). Success is measured from the ship to the site's
  `seaLon/seaLat` landing point (never the land X) within `DIG_SITE_RADIUS_PX` (20); the site is
  on land, so the ship can never be within 12 px of it. No map is required, but 20 px makes
  blind finds negligible. Wrong shore, fake X, or a dug site = nothing.
- No minimap markers for sites. `SAVE_VERSION` stays 4 (`257`); old saves load with fresh sites
  and empty map state (same pattern as 5D).
- Dig cost is half a day: add `0.5` to `dayProgress`, roll it into `day` if it reaches 1, and let
  the normal sailing day tick settle markets/upkeep.

## Saved state

- `treasureSites: [{ id, lon, lat, seaLon, seaLat }]` (20; ids `ts0..ts19`).
- `maps: [{ id, siteId|null, piece:0|1|null, fake, decoy:{lon,lat}|null, fuzz:{dlon,dlat},
  hint:{portId,dir,days}, foundDay, source }]`, unique `id` string, cap `TREASURE_MAP_MAX`.
- `mapDug: {siteId: day}`; `relics: [{siteId, value, day}]`, cap `TREASURE_RELIC_MAX`.
- Transient (not saved): `logTab`, `mapIndex`, `tavernMapOffer`, `tavernOfferMsg`.

## CONFIG block (after Famous captains, before `454`)

`TREASURE_SITE_COUNT 20`, `TREASURE_REGION_MAX 3`, `TREASURE_EAST_MED_MIN 6`,
`TREASURE_EAST_MED_LON 15.5`, `TREASURE_EAST_MED_LAT_MIN 30`, `TREASURE_EAST_MED_LAT_MAX 46`,
`TREASURE_MIN_SEP_DEG`, `TREASURE_PORT_CLEAR_PX`, `TREASURE_ISLET_AREA_MAX`,
`TREASURE_CANDIDATES_PER_REGION`, `TREASURE_CANDIDATE_LIMIT`, `TREASURE_LANDING_MIN_PX 8`,
`TREASURE_LANDING_MAX_PX 20`, `TREASURE_MAP_SPAN_PX 300`, `TREASURE_PIECE_FUZZ_DEG 0.09`,
`TREASURE_FAKE_MIN_SITE_PX`, `TREASURE_MAP_MAX 40`, `TREASURE_HINT_PX_PER_DAY 500`,
`FAKE_MAP_CHANCE 0.25`, `FAKE_MAP_HAVEN_CHANCE 0.55`, `FAKE_MAP_HAVENS ["milo","vitylo"]`,
`MAP_FIND_CHANCE 0.22`, `MAP_FAMOUS_CHANCE 0.7`, `TAVERN_GIFT_CHANCE 0.08`,
`TAVERN_SELLER_CHANCE 0.4`, `MAP_PRICE_MIN/MAX`, `DIG_LAND_RANGE_PX 30`,
`DIG_SITE_RADIUS_PX 20`, `DIG_AMBUSH_CHANCE 0.2`, `DIG_AMBUSH_PORT_PX 380`,
`DIG_GOLD_MIN/MAX`, `DIG_RELIC_CHANCE`, `DIG_RELIC_MIN/MAX`, `DIG_CLUE_CHANCE`.

## STRINGS (el `600-626`, en `960-981`; plus log keys)

`TREASURE_NO_MAPS`, `TREASURE_MAP_FULL`, `TREASURE_MAP_PIECE`, `TREASURE_MAP_DUG`,
`TREASURE_HINT_1`, `TREASURE_HINT_N` (`{days} {dir} of {port}`), `TREASURE_DIRS` (8 words),
`LOG_TAB_CAPTAIN`, `LOG_TAB_MAPS`, `LOG_MAPS_HINT`, `LOG_RELICS`,
`TREASURE_DIG_PROMPT`, `TREASURE_NOTHING`, `TREASURE_FOUND`, `TREASURE_FOUND_PLAIN`,
`TREASURE_RELIC_LINE`, `TREASURE_CLUE`, `TREASURE_AMBUSH`, `TREASURE_MAP_FOUND`,
`TREASURE_TAVERN_GIFT`, `TREASURE_OFFER`, `TREASURE_BOUGHT`, `BTN_BUY_MAP`,
`BTN_SELL_RELICS`, `TREASURE_RELICS_SOLD`.

## Subtask 1/5 - Data, strings, saved state, sites and map helpers

Goal: everything exists and is saved; no map can be obtained yet, so gameplay is unchanged.

Touch:
- `CONFIG` block and `STRINGS` keys above; TOC (`93-105`) entries for the new section/helpers.
- New `// === SECTION: TREASURE ===` after the FAMOUS section (`~3504`, before
  `// === SECTION: BATTLE ===`): `MAIN_SEA` (`buildMainSeaMask`, `isMainSeaPoint`),
  `generateTreasureSites()`, `findLandPointNear(x,y)`, `findMainSeaLandingPoint(x,y)`,
  `grantTreasureMap(opts)`, `makeTreasureHint(lon,lat)`, `getTreasureMapEntries()`,
  `getSiteById`, `getRelicTotalValue`, `isShadyPort(port)`, `findLandNear(x,y,range)`,
  `getNearestUndugSite(x,y,radius)`.
- `buildMainSeaMask`: 16 px coarse cells over `LAND_GRID` (8 px, values 0 water, 1 land,
  2 exact coast, 3 river); a coarse cell is sea if any child 8 px cell is water (0, or 2 with
  `!isPointOnLandPrecise`), never 3. BFS from the coarse cell at `candiaPort` (or the nearest
  water cell); cache the `Uint8Array`. `isMainSeaPoint` builds lazily and returns true only for
  reachable main-sea cells. If `LAND_GRID.cells` is absent, return null/[] safely.
- `generateTreasureSites`: collect coast-ring vertices, nudge each to a land point
  (`findLandPointNear`, 8 directions, 4-12 px), find a main-sea landing point (16 directions,
  8-20 px), reject within `TREASURE_PORT_CLEAR_PX` of any port anchor, group by
  `getRegionForLonLat`, keep up to `TREASURE_CANDIDATES_PER_REGION` smallest-area candidates per
  region (islets first, `TREASURE_ISLET_AREA_MAX`), cap the total at `TREASURE_CANDIDATE_LIMIT`,
  then two-pass greedy:
  pass 1 fills 6 east-Med sites, pass 2 fills the rest; both respect `TREASURE_REGION_MAX` and
  `TREASURE_MIN_SEP_DEG`. Store `lon/lat` and `seaLon/seaLat` via `worldToLonLat`. Return `[]`
  safely if coast/main-sea data is absent.
- `grantTreasureMap`: refuses at `TREASURE_MAP_MAX`; chooses an undug site not fully mapped;
  65% full / 35% missing piece; if the site has one piece, grant the second and merge to one full
  map. Fake roll creates a decoy (a coast point at least `TREASURE_FAKE_MIN_SITE_PX` from every
  real site and not in a port). Stores a unique id, hint (`{portId,dir,days}`) and fuzz; full
  maps have zero fuzz. `makeTreasureHint`: nearest port by projected distance, 8-way bearing
  from port to site, `days = clamp(round(distPx / TREASURE_HINT_PX_PER_DAY), 1, 9)`.
- `isShadyPort(port)`: true for `note === "pirate_haven"`, `FAKE_MAP_HAVENS`, or
  `!!(mp && mp.hideout)` where `mp = window.MAP_DATA?.ports?.[port.mdId || port.id]` (with the
  `napoli_romania` alias). `port.mdId` is set at `1895`/`2099`; never read the block, only the
  map object.
- `state` (`2957`): add the four saved fields and four transient fields. `saveGame` (`2403-2455`)
  saves the four; `loadGame` (`2460+`) restores after `resetNewGame` (`2477`) with validation
  (finite lon/lat inside the bbox, known site ids, piece 0/1/null, capped arrays, fake decoy
  required, dedupe ids, drop bad maps). `resetNewGame` (`5839+`) clears all four and sets
  `treasureSites = generateTreasureSites()`; the `MAIN_SEA` mask is cached after the first build.

Done when: a New Game logs 20 sites; at most 3 per region; at least 6 east-Med; every
`seaLon/seaLat` is main sea and not a river; none is within a port's clear radius; save, reload,
Continue keeps the same site coordinates; a v4 save without the fields loads and gets 20 sites;
no console errors.

Commit: `Step 5E (1/5): treasure data, sites and saved state`

## Subtask 2/5 - Finding and buying maps

Goal: maps enter the collection from prizes, famous captains, a tavern gift and a shady seller.

Touch:
- `resolveSeaBattle` WIN (`3635-3680`): after loot/crew/deeds/famous handling roll
  `MAP_FIND_CHANCE` (`MAP_FAMOUS_CHANCE` after a famous defeat); call
  `grantTreasureMap({fakeChance:0})` and set `summary.mapFound = true` only if a map was granted.
- `drawBattleResultModal` (`15096`): when `res.mapFound`, draw `TREASURE_MAP_FOUND` at y `123`
  in 6.2 px `CPC.MUTED_GOLD` (above the y134 Continue button). Do not overlap the duel line at
  y114 or the relation line at y102.
- `openTavernScreen` (`5762`): one map event per visit, not both. Roll
  `TAVERN_GIFT_CHANCE` for a free real map (set `state.tavernOfferMsg`); otherwise roll
  `TAVERN_SELLER_CHANCE` to build `state.tavernMapOffer = { price, fake }`, where
  `fake = isShadyPort(p) ? FAKE_MAP_HAVEN_CHANCE : FAKE_MAP_CHANCE`. Skip the event if no real
  candidate or `maps.length >= TREASURE_MAP_MAX`.
- `getTavernItems` / `activateTavernButton` (`5771-5794`): up to 4 items: HIRE, REPAY (debt),
  MAP_ACTION (BUY_MAP if an offer, else SELL_RELICS if relics), BACK. If gold < price, keep the
  offer and set `ERR_NO_GOLD`; otherwise deduct, grant with the offer's fake chance, clear the
  offer, set `TREASURE_BOUGHT`, `saveGame()`. Selling adds `getRelicTotalValue()`, clears
  relics, sets `TREASURE_RELICS_SOLD`, `saveGame()`.
- `TAVERN_BTN_RECTS` (`10272`) stays the current 3-column layout; add `TAVERN_BTN_RECTS_4`
  (x 24/92/160/228, w 62) and `getTavernButtonRect(i, count)` so 3 items keep the old look and
  4 items fit the 292-wide panel. Use it in the draw and click loops (`10397`, `10539`, `10966`).
- `drawTavernScreen` (`10959-10962`): draw `tavernOfferMsg` first, then the existing message/hint;
  shrink the line to fit 264 px.

Done when: a prize win sometimes shows the chart line and the chart appears in `state.maps`;
tavern visits sometimes offer a chart; buying deducts gold and adds the map; Milo/Vitylo and any
`hideout:true` port produce fakes noticeably more often; tavern hire/repay/back and normal
battles are unchanged.

Commit: `Step 5E (2/5): maps from prizes and taverns`

## Subtask 3/5 - Maps tab in the log, T key and parchment fragments

Goal: the player can read owned maps at sea, with pieces/fakes drawn as torn parchment fragments.

Touch:
- `toggleLogScreen` (`5796`): accept `tab` and set `state.logTab`; new `openTreasureMaps()` opens
  LOG on `MAPS` from `MAP` only and clamps `mapIndex`. `T` handler near the LOG keys (`6906`):
  on `MAP` open the Maps tab; on `LOG/CAPTAIN` switch to MAPS; on `LOG/MAPS` close; add `KeyT`
  to `isToggleKey` (`6712`). `R` is not touched here.
- LOG key block (`6917-6925`): `ArrowLeft`/`ArrowRight` switch `CAPTAIN`/`MAPS`; on `MAPS`,
  `Up`/`Down` move `state.mapIndex` (with scroll window); on `CAPTAIN`, the existing reputation
  scroll. Enter/Space/Esc keep closing as now.
- `drawLogScreen` (`10811`): keep header, close button and close hint; draw `LOG_TAB_CAPTAIN` and
  `LOG_TAB_MAPS` right-aligned on the title line, active in `CPC.SEPIA`, inactive in
  `CPC.MUTED_GOLD` (no body shift). Wrap the existing captain body in
  `if (logTab === "CAPTAIN")`; otherwise draw the Maps tab:
  - left column (x 24-110): `TREASURE_MAP_FULL` / `TREASURE_MAP_PIECE` lines, `TREASURE_MAP_DUG`
    marker, selection, scroll; empty state `TREASURE_NO_MAPS`;
  - right (x 116-300): `drawTreasureFragment(x,y,w,h,entry)`;
  - `LOG_MAPS_HINT` plus `LOG_RELICS` (count/value) when relics exist.
- `drawTreasureFragment` (TREASURE section): deterministic torn-edge clip from a hash of the map
  id; parchment background; `COAST_POLYGONS` clipped to the crop around the site/decoy using
  `TREASURE_MAP_SPAN_PX`; sepia strokes, small compass rose, X at the exact or fuzzed point; for
  `piece !== null` draw only the coast on one side of a vertical tear through the fuzzed X
  (keep the X visible); hint line from
  `TREASURE_HINT_1/N` + `TREASURE_DIRS` + `getPortDisplayName` (`5184`). Never draw ports on the
  fragment.
- Keep the minimap (`9646`) untouched.

Done when: `T` opens the Maps tab and `Esc`/`T` closes it; `J` still opens the captain tab and
Left/Right switches tabs in both languages; a fragment shows the correct coastline around its
site with an X and hint and no port labels; a single piece shows only one side of the coast with an
offset X (the X stays visible); two pieces of one site merge into one exact-X chart; a fake looks
plausible; `state.mapDug` sites are marked; the minimap shows no sites.

Commit: `Step 5E (3/5): maps tab and parchment fragments`

## Subtask 4/5 - Digging with R, rewards and shore risk

Goal: sailing close to a mapped shore and pressing `R` sends a landing party with real outcomes.

Touch:
- Input (`7059-7071` area, after `if (state.paused) return`): on `MAP`, `!e.repeat`,
  `KeyR` -> `attemptShoreDig()`; do not consume `A/D/W/S`, Enter/E, C, V, J, P, Escape or debug
  keys.
- `getNearestUndugSite(x,y,radius)` compares the ship to `projectLonLat(seaLon,seaLat)`, never
  the land X; skip `mapDug` ids; return the nearest within `DIG_SITE_RADIUS_PX` (20).
- `attemptShoreDig()`: require `screen === "MAP"`, no river; if near a port or neither land
  within `DIG_LAND_RANGE_PX` (30) nor a site within 20 px, show `TREASURE_NOTHING` and do not
  spend time. Otherwise spend half a day; if a hostile port (`isHostilePort`, `3175`) is within
  `DIG_AMBUSH_PORT_PX` roll `DIG_AMBUSH_CHANCE`, and on success create a raider from that port
  (`createAiShip`), force its faction, `openEncounterScreen(raider)`, set
  `state.encounterNoticeKey = "TREASURE_AMBUSH"`, leave the site undug, and return. Then
  `getNearestUndugSite(...20)`: none -> `TREASURE_NOTHING`; found -> `claimTreasure(site)`.
- `claimTreasure`: set `mapDug[siteId] = state.day`, add gold (`DIG_GOLD_MIN/MAX`) with
  `addGoldFloat` (`5980`), roll a relic (`DIG_RELIC_CHANCE`, value `DIG_RELIC_MIN/MAX`) into
  `state.relics` (or gold if the relic cap is full), and roll `DIG_CLUE_CHANCE` to grant another
  real map if a candidate remains. Build one concise HUD notice (`TREASURE_FOUND` plus optional
  `TREASURE_RELIC_LINE`/`TREASURE_CLUE`), `saveGame()`, beep.
- Tavern: SELL_RELICS uses the free fourth slot behind a map offer (see 2/5); it adds
  `getRelicTotalValue()` to gold, clears relics, sets `TREASURE_RELICS_SOLD`.
- `drawHUD` (`9911-10087`): when on `MAP`, not paused, no `nearPort`, and (`findLandNear` within
  30 px or a site within 20 px), draw a small `TREASURE_DIG_PROMPT` panel bottom-right
  (x~236, y~176) without revealing the site. `CONTROLS_HINT` gets `T`/`R`; auto-shrink the hint
  font to fit 314 px (min ~4.2).

Done when: near a site's landing point the prompt appears and `R` gives gold, a relic and
occasionally a clue; `dayProgress` rises by 0.5; the same site gives nothing a second time; a
fake or wrong shore gives `TREASURE_NOTHING`; a hostile-shore dig can open a normal encounter
with `TREASURE_AMBUSH` (site stays undug); relics sell in the tavern for their value;
save/reload keeps dug sites and relics; sailing/trade/battle/duel/tavern/log still work.

Commit: `Step 5E (4/5): digging, treasure and shore risk`

## Subtask 5/5 - Compatibility, debug helpers and final tuning

Goal: old saves, both languages and test access are solid; nothing in 5E needs hand editing.

Touch:
- `loadGame`: harden the 5E readers (drop bad coordinates/ids, require a finite main-sea
  `seaLon/seaLat` or recompute it from the land point, rebuild a missing hint from the site,
  cap maps at `TREASURE_MAP_MAX`, relics at `TREASURE_RELIC_MAX`, clamp days, dedupe ids, top up
  a short site list to 20 without duplicates). Keep `SAVE_VERSION: 4` and the existing v4 resume
  logic.
- Debug only (`#debug`, block `7073-7138`): `Shift+M` grants one full real map; `Shift+N`
  teleports to the next undug site's landing point (`seaLon/seaLat`, clamped, camera updated,
  beep); `Shift+U` grants a fake map for testing. Keep Shift+G/P/B/F and F behaviour.
- Fit all new text: ellipsis/shrink long hint and tavern labels; verify Greek and English.
- TOC: add `TREASURE`, `MAIN_SEA`, `drawTreasureFragment`, `attemptShoreDig`, `claimTreasure`,
  `openTreasureMaps`, `grantTreasureMap`, `isShadyPort`.

Done when: a save made before 5E loads at the same ship position and gains 20 sites; a 5E save
round-trips sites, maps, pieces, dug sites and relics; `#debug` Shift+M/N/U work and do nothing in
a normal URL; all new text fits in both languages; no console errors.

Commit: `Step 5E (5/5): compatibility, debug helpers and text fit`

## Subtask 6/6 - Debug report-only check

Goal: full browser check of 5E; report only, no `index.html` edits. Write
`docs/TREASURE-DEBUG.md` with browser/version, date, checklist results and at most 10 bugs
`[line] symptom -> expected`.

Checklist: Firefox and Chrome, normal URL and `#debug`; buy a map in Milo (try for a fake), find one
from a prize, view with `T`, dig with `R`; verify a site is diggable only at its landing point
(radius 20), including a lake/river shore rejecting; full vs single-piece X; fake/wrong shore
gives nothing; piece merge; relic sale; ambush; region spread (max 3, at least 6 east Med); no
minimap markers; save/reload/Continue restores sites/maps/dug/relics; old v4 save loads at the
same position; `SAVE_VERSION` unchanged; Greek/English; no console errors;
sailing/trading/battles/duels/tavern/log unaffected.

Test: the report exists, lists only reproducible findings with line numbers, and no game file
changed. Commit: `Step 5E (6/6): debug report-only check`.

## Acceptance (matches STEP5 5E)

- 20 lon/lat sites on real coast, max 3 per region, at least 6 east Med; landing points are in
  the main connected sea (not lakes/rivers); never in ports; never on the minimap.
- Maps found on prizes, famous captains and a rare tavern event; bought from a shady figure;
  fakes are more common in pirate havens and every `hideout:true` port.
- Torn parchment fragments with real coast, compass rose, X, hint and no port names; a piece
  shows one side of the coast with an offset X; two pieces make one clear map; Maps tab in the
  log; `T` at sea.
- `R` sends a landing party; success is ship-to-landing-point within 20 px; correct site gives
  gold, a relic and sometimes a clue; wrong/fake/digged gives nothing; small hostile-shore risk;
  half a day passes.
- All new state saved/loaded without a `SAVE_VERSION` bump; both languages; no console errors.

## Plan file handling

The Plan agent cannot commit. The Orchestrator commits this plan first with `Plan for Step 5E`,
before any implementation subtask starts.
