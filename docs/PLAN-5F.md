# PLAN: Step 5F - Choose your nation and home harbour

Source: `docs/STEP5F.md`. Rules: `AGENTS.md`. One file (`index.html`), offline, no libraries,
PALETTE only, old-book UI, all text in `STRINGS.el` / `STRINGS.en`, data in `CONFIG` / marked
DATA objects. Never read or edit the FONTS, MAP DATA or TERRAIN DATA blocks; use
`window.MAP_DATA` and helpers. Keep the top TOC comment up to date. Commit after every subtask.

## Key check (verified in code)

- `Shift+U` is taken by 5E debug fake charts (`index.html:8381`). Do not reuse it.
- Also taken: `Shift+K/P/G/M/N/B/F`; plain `L/M/N/G/H/P/C/V/J/T/E/R`. `KeyO` and `KeyY` have no
  handler anywhere.
- Use **`Shift+O`** for "cycle nation on the title screen", only when
  `location.hash === "#debug"`, `state.screen === "TITLE"` and `!e.repeat`. Put it inside the
  title block (`7994`) before navigation so it cannot leak into sailing.
- `SAVE_VERSION` is 4 (`261`). `loadGame` uses `legacyMapSave = version < SAVE_VERSION` (`2603`).
  Bumping naively would relocate v4 saves from the current Europe map. Change the map-legacy
  test to `version < 4`; v4 saves must keep their coordinates.
- Current new-game flow is TITLE NEW -> SPECIALTY -> `resetNewGame(specialty)` (`7055`), which
  hard-codes Candia, brigantine, 30 crew, 200 gold, Venetian known ports and Venetian promotion
  ports (`286`, `3005`, `6382`).

## Fixed decisions

- `CONFIG.NATIONS` holds the 16 nations from 5F-1: id, faction, names el/en, flag colours, home
  port ids (first = default), start ship, perk, rank-title key, type (`crown` / `order` /
  `city_league` / `pirate`), and starting relations. `CONFIG.NATION_ORDER` fixes list order.
- `state.nation`, `state.homePortId`, `state.fame` and `state.minimapZoom` are saved.
  Pre-start selection uses transient `state.newGameNation` / `state.newGameHomeId`.
- Old saves (version <= 4) load as `venice` / `candia`. Missing or invalid home port falls back
  to the nation's first harbour; keep saved relations if present.
- New-game flow: TITLE NEW -> new `NATION` screen (nation + home harbour, "Set sail" continues)
  -> existing `SPECIALTY` screen -> start. There is no captain-name field in the current code;
  do not invent one. Esc backs out one step.
- Venice/Candia remains the default only. All player-facing fallbacks use the selected nation's
  home port; `candiaPort` stays only as a last-resort legacy fallback.
- Rank ladders are 5 titles for every nation; crown/Order/city-league use reputation + deeds,
  pirate clans use `state.fame` and promote on any home-harbour visit.
- Flag drawing uses existing PALETTE slots from each nation entry; do not add palette colours.

## Subtasks

### 1/7 - Nation data and start ships (5F-1)

- Add `CONFIG.NATIONS`, `CONFIG.NATION_ORDER` and one `CONFIG.NATION_RELATIONS` table (own +50,
  listed allies +20, listed wars -40, Ottoman-Venice -20, everyone else 0).
- Add missing ship types next to `SHIPS` (`pinnace`, `fluyt`, `hulk`, `galleon_small`, light
  galliot); reuse `galiot` for the generic galliot. Keep every start ship at or below 120% of
  the brigantine's effective battle strength; add a start variant if the existing `galley`
  exceeds it. Do not change AI-only ship numbers.
- Add helpers `getNation`, `getNationFaction`, `getNationHomePorts`, `getNationStartShip`.
- Done when a console check prints 16 nations, every home port id resolves in `PORTS`, every
  start ship id resolves in `SHIPS`, and no palette entry was added.

Commit: `Step 5F (1/7): nation data and start ships`

### 2/7 - Save v5 and migration (5F-1)

- Bump `SAVE_VERSION` 4 -> 5 (`261`); save `nation`, `homePortId`, `fame`, `minimapZoom`.
- In `loadGame` (`2583`), restore those fields with validation; force `venice` / `candia` for
  version <= 4. Change the map-legacy check (`2603`, `2796`) to `version < 4`.
- Add `nation`, `homePortId`, `fame`, `minimapZoom` defaults to `state` (`3082`) and
  `resetNewGame` (`7055`); reset rank/fame/relations for the selected nation.
- Done when a v4 save keeps its position and loads as Venice/Candia, a new v5 save round-trips
  nation/home/fame/zoom, and a v3-or-older save still uses the old relocation fallback.

Commit: `Step 5F (2/7): save v5 and migration`

### 3/7 - Rank ladders and pirate fame (5F-2)

- Add all 5F-2 titles to `STRINGS.el` / `STRINGS.en`; keep the existing Venetian `RANKS` keys
  working. Add `getRankTitle(nation, rank)` and use it everywhere `getVeniceRankName` is used.
- Generalise `getEarnedVeniceRank`, `updateVeniceRank`, `maybeStartPromotion` to the active
  nation. Crown promotions only in that nation's home harbours with governor; Order/city-league
  use the same crown path; pirate clans have no governor and promote from `state.fame` on entry.
- Add `state.fame`, increase it from loot, prizes and famous-captain defeats, and save it.
  Rank rewards stay as 5B; land grants get tower-house / Senj house / Algiers palace texts.
- Done when `Shift+P` stages correct titles for Venice, England, Ottoman and Maniots; titles show
  in Greek and English; a Maniot/Uskok rank rises from fame at a home harbour; rank/fame survive
  save/reload.

Commit: `Step 5F (3/7): nation ranks and pirate fame`

### 4/7 - New-game nation and home screen (5F-3)

- Add `NATION` screen state, draw and input: 16 nations in 2 columns, selected home-harbour list,
  a small map dot for the selected harbour, mouse + arrows, Esc back. Default Venice / Candia.
  Text keys for type, ship, perk, homes and "Set sail" in both languages.
- Title `NEW` opens `NATION` instead of `SPECIALTY` (`11500`); "Set sail" opens the existing
  specialty screen; `activateSpecialty` passes the chosen nation/home to `resetNewGame`.
- Parameterise `resetNewGame(specialtyId, nationId, homePortId)`: start port, ship type/hull,
  crew, gold (Genoa +50%), relations and known ports. Mark the home port and the nation's home
  harbours known; remove the hard-coded Venetian Aegean known-port block for non-Venice nations.
- Done when every nation starts in every listed harbour, Venice/Candia is the default, Esc
  backs out, and a screenshot is saved to `/tmp/kilo/newgame.png`.

Commit: `Step 5F (4/7): new-game nation and home harbour`

### 5/7 - Pirate hideouts and pirate play (5F-4)

- Add `isHideoutPort(port)` using `window.MAP_DATA` (`hideout:true`) and `isPortActive(port)`
  using `from` (La Mamora absent before 1604, present from 1604). Gate chart/minimap labels,
  rumours, docking and AI destinations.
- Hide hideouts until a tavern rumour names them or the ship sights them (proximity marks them
  known). Add all hideouts to `CONFIG.FAKE_MAP_HAVENS` (`488`).
- Branch the port screen on `isHideoutPort` into four actions: Fence loot (buy at -30%, sell loot
  without questions), Recruit (cheap, lower morale), Basic repairs (to 60% max hull), Rumours.
  No governor, shipyard or normal market. Pirate-clan players treat hideouts as friendly; a
  crown player seen there loses 5 reputation with their own crown.
- Add Dulcigno and Segna as pirate-friendly for pirate clans; pirate clans get no letters of
  marque and may attack anyone.
- Done when hideouts are invisible until rumour/sighted at every minimap zoom, Mamora is absent
  in 1600 and present in 1604, all four actions work, and a screenshot is saved to
  `/tmp/kilo/hideout.png`.

Commit: `Step 5F (5/7): pirate hideouts and pirate play`

### 6/7 - Use the nation everywhere (5F-5)

- Replace hard-coded Venice/Candia in HUD flag, ship pennant (`10581`, `12774`), port/ceremony
  flag colours, governor and promotion texts, home-harbour checks, starting relations and the
  `candiaPort` player fallback. Use one short ceremony template per nation type filled with the
  nation name and rank title.
- Famous captains of the player's own faction become neutral rumours, not targets.
- Add the title debug cycle on **`Shift+O`** (see Key check), cycling `state.newGameNation` and
  resetting the home selection; show the debug nation name on the title only under `#debug`.
- Wire the 5F-1 perks where the existing systems already support them: hull, speed, gunnery,
  fencing, leadership, crew limit, buy/sell prices, start gold, ransom/loot, Sound Toll, Livorno
  tax, grain price, Adriatic speed and hideout access.
- Done when a Maniot game from Porto Kagio and a Dutch game from Amsterdam show the right flag,
  ceremony text and starting relations, no Venetian UI text leaks, and `Shift+O` cycles nations
  on the debug title screen. If flags/ceremony look poor, one drawing-only Carbon pass may follow.

Commit: `Step 5F (6/7): nation-specific gameplay and UI`

### 7/7 - Minimap zoom (5F-6)

- Add four zoom levels (coast ~1 day, local, region, sea basin) as
  `CONFIG.MINIMAP_ZOOM_WORLD_H`; `state.minimapZoom` starts at local and is saved.
- `getMinimapWorldSize` (`10943`) uses the active level. `+` / `-` change it on `MAP` when the
  minimap is visible; wheel over the minimap rect (`10616`) changes it too. Do not affect chart
  zoom.
- Keep the existing chart-cache crop, known-port filter and no treasure markers. Scale dots so
  they stay readable and non-overlapping at every level.
- Done when all four levels draw under 2 ms per frame, keys and wheel work, hidden hideouts and
  treasure sites stay hidden at every level, and the level survives save/reload.

Commit: `Step 5F (7/7): minimap zoom levels`

## Final Debug - report only

Do not edit game code in this subtask. Test in Firefox/Chrome offline and report at most 10 bugs
with `file:line`, steps and expected/actual.

- Every one of the 16 nations starts in every listed home harbour; default Venice/Candia works.
- Old v4 save loads as Venice/Candia with position preserved; new save reloads nation, home,
  rank, fame and minimap zoom.
- `PALETTE.length === 256`; no console errors on title, new game, port, hideout, promotion,
  minimap zoom and save/load.
- Hideouts: hidden until rumour/sighted; Mamora absent 1600, present 1604; fence/recruit/repair/
  rumours work; no governor/shipyard/market.
- Debug keys: `Shift+O` cycles title nations under `#debug`; `Shift+P` promotes; `Shift+U` still
  grants a fake chart.
- Capture `/tmp/kilo/newgame.png` and `/tmp/kilo/hideout.png`; report-only, no fixes.

## Tweaks (approved)
- Split 6/7 into 6a (replace hard-coded Venice: HUD flag, pennant, texts, ceremony, fallbacks,
  own famous captains, Shift+O) and 6b (wire the perks). Commit each separately.
- Minimap zoom keys: KeyCodes Equal/Minus and NumpadAdd/NumpadSubtract (no Shift needed).
