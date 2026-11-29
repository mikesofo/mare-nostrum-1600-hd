# Report: F-20261129-treasure-maps - T1/5

Status: DONE
Card: Subtask 1/5 - Data, strings, saved state, sites and map helpers
Files touched: `index.html`, `ai/reports/F-20261129-treasure-maps-T1.md` (this report)

## What changed

- `index.html` TOC: added a `TREASURE` section entry after `FAMOUS` with all helpers
  (`MAIN_SEA`, `buildMainSeaMask`, `isMainSeaPoint`, `generateTreasureSites`,
  `findLandPointNear`, `findMainSeaLandingPoint`, `findLandNear`, `getNearestUndugSite`,
  `grantTreasureMap`, `makeTreasureHint`, `getTreasureMapEntries`, `getSiteById`,
  `getRelicTotalValue`, `isShadyPort`, `restoreTreasureSave`).
- `CONFIG` (`index.html:457`): added the full Step 5E treasure block from the plan plus a few
  extra keys so every tuning number stays in `CONFIG` (`TREASURE_RING_SAMPLES`,
  `TREASURE_ISLET_VERTICES`, `TREASURE_LAND_MIN/MAX_PX`, `TREASURE_HINT_DAYS_MAX`,
  `TREASURE_RELIC_MAX`, `TREASURE_DECOY_TRIES`, `TREASURE_SEP_RELAX`, `MAP_PIECE_CHANCE`).
- `STRINGS.el` (`index.html:717`) and `STRINGS.en` (`index.html:1097`): all 25 requested keys,
  including the 8-word `TREASURE_DIRS`, `TREASURE_HINT_1/N`, log tabs, dig, relic, fake/offer
  and tavern-sale text. `TREASURE_DIRS` order matches `getCompassLabel`/`COMPASS`
  (N, NE, E, SE, S, SW, W, NW) so `hint.dir` indexes it directly.
- New `// === SECTION: TREASURE ===` (`index.html:3621`) between `FAMOUS` and `BATTLE`:
  - `MAIN_SEA` / `buildMainSeaMask` / `isMainSeaPoint`: 16 px coarse cells over the 8 px
    `LAND_GRID`, sea only when a child is water (`0`, or `2` where
    `!isPointOnLandPrecise`), never a river (`3`); BFS from the coarse cell at `candiaPort`
    (nearest sea cell fallback); `Uint8Array` mask cached for the session.
  - `findLandPointNear` (8 dirs, 4-12 px), `findMainSeaLandingPoint` (16 dirs, 8-20 px,
    main sea, not river), `findLandNear` (2-30 px shore scan for the later dig prompt),
    `getNearestUndugSite` (ship to `seaLon/seaLat`, skips `mapDug`).
  - `generateTreasureSites`: samples coast rings (one vertex per islet-sized ring, five per
    large ring), nudges inland, requires main-sea landing water and port clearance, groups by
    `getRegionForLonLat`, keeps the smallest/islet rings per region, caps the pool, then a
    two-pass greedy fill: 6 east-Med sites first, then the rest, respecting region max 3 and
    `TREASURE_MIN_SEP_DEG` with progressive relaxation. Saves lon/lat and seaLon/seaLat only.
  - `grantTreasureMap`: refuses at `TREASURE_MAP_MAX`; picks an undug, not-fully-mapped site;
    65% full / 35% piece via `MAP_PIECE_CHANCE`; a second piece merges into one exact-X map;
    fake roll builds a decoy at least `TREASURE_FAKE_MIN_SITE_PX` from every real site and
    away from ports. Unique ids (`tm1`, ...) checked against the collection.
  - `makeTreasureHint`: nearest port anchor, 8-way bearing, `days = clamp(round(distPx /
    TREASURE_HINT_PX_PER_DAY), 1, TREASURE_HINT_DAYS_MAX)`.
  - `isShadyPort`, `getSiteById`, `getRelicTotalValue`, `getTreasureMapEntries`.
  - `restoreTreasureSave`: validates saved sites (finite lon/lat in bbox, `tsN` ids, dedupe),
    maps (site ids known, piece 0/1/null, unique ids, cap, real vs fake shape, fake decoy
    required, hint rebuilt when missing), `mapDug` (known ids, day clamped) and relics
    (known site ids, cap). Bad records are dropped; absent fields keep the fresh New Game
    sites/empty state.
- `state` (`index.html:3181`): four saved fields (`treasureSites`, `maps`, `mapDug`,
  `relics`) and four transient fields (`logTab`, `mapIndex`, `tavernMapOffer`,
  `tavernOfferMsg`).
- `saveGame` (`index.html:2555`) writes the four saved fields; `loadGame` calls
  `restoreTreasureSave(data)` (`index.html:2772`) after the existing save restore.
- `resetNewGame` (`index.html:6592`) clears all four treasure fields and transient UI fields,
  then sets `state.treasureSites = generateTreasureSites()`. `MAIN_SEA` is not cleared, so the
  mask is built once and cached.

## Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| New Game generates exactly 20 sites | PASS | Node vm harness: `20 sites generated` |
| At most 3 sites per region | PASS | Harness: `region max <=3`, counts `levant_egypt:3, aegean:3, barbary:2, ...` |
| At least 6 east-Med sites | PASS | Harness: `at least 6 east Med`, `east=6` |
| Every seaLon/seaLat is main sea and not a river | PASS | Harness: `landing points in main sea` (badSea 0), `landing points not rivers` (badRiver 0) |
| No site within a port clear radius | PASS | Harness: `no site within port clear radius`, min site-anchor distance 72.91 px > 70 |
| Save, reload/Continue keeps the same site coordinates | PASS | Harness: `load restores sites` (JSON equality), maps, dug and relics restored |
| A v4 save without the new fields loads and gets 20 sites | PASS | Harness: `legacy v4 loads`, `legacy v4 gets 20 sites`, maps/dug/relics empty |
| No console errors | PASS (headless) / UNVERIFIED (browser) | Node vm run printed no errors; real Firefox/Chrome not run in this card (Debug covers card 6) |
| Gameplay unchanged / New Game still works | PASS (headless reset) / UNVERIFIED (browser) | `resetNewGame` completed and produced a playable state in the harness; no browser interaction tested |
| Palettes/literals | PASS | PALETTE still 256 entries, 256 unique; no new colour literals |
| All player text in STRINGS / tuning in CONFIG | PASS | New keys only in `STRINGS.el`/`STRINGS.en`; new numbers in `CONFIG` |

## Commands and output

Card VERIFY command:

```
$ python3 - <<'PY'
import re
s=open('index.html').read()
m=re.findall(r'<script>(.*?)</script>', s, re.S)
open('/tmp/mn5e/game.js','w').write(m[-1])
print('script bytes', len(m[-1]))
PY
script bytes 602061

$ node --check /tmp/mn5e/game.js && echo SYNTAX_OK
SYNTAX_OK
```

Static checks:

```
$ python3 - (PALETTE count and helper/state wiring)
PALETTE entries 256 unique 256
buildMainSeaMask 1
isMainSeaPoint 1
generateTreasureSites 1
findLandPointNear 1
findMainSeaLandingPoint 1
grantTreasureMap 1
makeTreasureHint 1
getTreasureMapEntries 1
getSiteById 1
getRelicTotalValue 1
isShadyPort 1
findLandNear 1
getNearestUndugSite 1
restoreTreasureSave 1
save field treasureSites True
load hook True
reset generate True
SAVE_VERSION line ['SAVE_VERSION: 4, ...']
```

Headless runtime harness (real `index.html` script executed in Node `vm` with stubbed
canvas/DOM/localStorage; not a browser):

```
$ node /tmp/mn5e/assert.js
PASS 20 sites generated
PASS region max <=3
PASS at least 6 east Med
PASS landing points in main sea
PASS sites on land
PASS landing points not rivers
PASS no site within port clear radius
PASS site separation
PASS main sea mask built
PASS isShadyPort haven true
PASS isShadyPort ordinary false
PASS isShadyPort hideout true
PASS grant real map
PASS grant map saved fields
PASS grant fake map
PASS fake decoy far from sites
PASS relic total
PASS nearest undug site near landing point
PASS dug site skipped
PASS load restores sites
PASS load restores maps
PASS load restores dug (day clamped)
PASS load restores relics
PASS legacy v4 loads
PASS legacy v4 gets 20 sites
PASS legacy v4 empty maps/dug/relics
PASS corrupt save loads
PASS bad/duplicate maps dropped
PASS bad relics dropped
PASS bad dug keys dropped
PASS getTreasureMapEntries shape
generation ms 677
RESULT pass 31 fail 0
```

Mask/site profile (same harness): mask build ~545 ms first time (cached afterwards),
`generateTreasureSites` ~116 ms once the mask exists.

`git diff --stat`:

```
 index.html | 752 ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++-
 1 file changed, 751 insertions(+), 1 deletion(-)
```

## Deviations / notes

- Plan line numbers were stale; anchors were found by grep, not by the quoted numbers.
- Added the extra `CONFIG` keys listed above so no tuning number is hard-coded in logic.
- `restoreTreasureSave` is slightly stricter than the minimum T1 text: it also rejects fake
  decoys closer than `TREASURE_FAKE_MIN_SITE_PX` to a real site and regenerates a missing
  piece fuzz, so a corrupted/old single piece can never become an exact-X chart. Both are
  save-validation rules, not new gameplay.
- `mapDug` days are clamped to the restored current day.
- No commit/push/stash was made, per instructions.
- Browser runtime (Firefox/Chrome), real keyboard/UI and localStorage behaviour remain
  UNVERIFIED for Debug in card 6.
