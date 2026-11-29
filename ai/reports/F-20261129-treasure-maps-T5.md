# Report: F-20261129-treasure-maps - T5/5

Status: DONE
Card: Subtask 5/5 - Compatibility, debug helpers and final tuning
Files touched: `index.html`, `ai/reports/F-20261129-treasure-maps-T5.md` (this report)

## What changed

- `restoreTreasureSave` (`index.html:4261`) now hardens every 5E reader:
  - saved sites are rounded to 4 decimals; ids must match `tsN`, ids and coordinates are
    deduped, both coordinates must be inside the map bbox, and the land point must be dry;
  - `seaLon/seaLat` must be finite, inside the bbox, in the main connected sea, on precise
    water and outside the river band; otherwise the landing point is recomputed from the land
    point with `findMainSeaLandingPoint` and the site is dropped only if that fails;
  - a short/partly corrupt site list is topped up from the fresh `resetNewGame` set to
    `TREASURE_SITE_COUNT` (20), skipping duplicate coordinates and allocating free `tsN` ids;
  - real maps must point at a known site, fake maps always store `siteId: null`, fake decoys
    must be finite and far enough from real sites, duplicate/missing map ids are dropped,
    pieces stay `0/1/null`, and missing fuzz for a piece is regenerated;
  - missing/invalid hints are rebuilt from the site (real) or decoy (fake); hint days, map
    `foundDay`, `mapDug` days and relic days are clamped; maps/relics are capped.
- Debug block (`index.html:8310`):
  - `Shift+M` grants one full, exact-X real chart (piece forced to `null`, zero fuzz);
  - `Shift+N` cycles to the next undug site's `seaLon/seaLat`, clears `nearPort`, clamps the
    ship into the world, updates the camera and beeps;
  - `Shift+U` grants one fake chart.
  - Normal `M`/`N` toggles now ignore Shift so those keys only act as debug helpers under
    `#debug`. `Shift+G/P/B/F` and plain `F` are unchanged. `debugTreasureIndex` was added as
    transient state (`index.html:3211`).
- Text fitting:
  - new `fitTextEllipsis` (`index.html:2261`) shortens a line only when it still overflows;
  - `drawUiButton` (`index.html:10678`) accepts an optional minimum font and uses the
    ellipsis fallback; the tavern passes a 4.2 px floor so the long Greek sell label fits;
  - tavern offer/relic-sale lines, the fragment hint, the log relic line and the battle chart
    line use the fitted text. The Maps log hint keeps its existing shrink-only path (needed for
    the existing exact-text log assertion).
- TOC: `TREASURE` lists `MAIN_SEA`, `drawTreasureFragment`, `attemptShoreDig`, `claimTreasure`,
  `grantTreasureMap` and `isShadyPort`; `openTreasureMaps` stays in `PORTS`.
- `SAVE_VERSION` remains 4 and the existing v4 resume logic is untouched. No new colour
  literals, dependencies, STRINGS keys or CONFIG tuning were needed.

## Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| Save made before 5E loads at the same ship position and gains 20 sites | PASS | T5: `pre-5E v4 keeps ship position`, `pre-5E v4 gains 20 sites`, `pre-5E v4 empty maps/dug/relics` |
| 5E save round-trips sites, maps, pieces, dug sites and relics | PASS | T5: `5E round-trips sites`, `5E round-trips maps and pieces`, `5E round-trips dug sites`, `5E round-trips relics` (JSON equality) |
| Bad coordinates/ids are dropped | PASS | T5: `bad site ids/coords dropped and list topped up to 20`, `kept site ids stay unique`, `kept site coordinates stay unique`, `map to dropped site removed`, `duplicate map id dropped`, `bad fake decoy dropped` |
| Finite main-sea `seaLon/seaLat` required or recomputed from the land point | PASS | T5: `land-as-sea point recomputed`, `missing sea point recomputed`, `all restored landing points are main sea` (precise water and non-river check in code) |
| Missing hint rebuilt from the site | PASS | T5: `missing hint rebuilt for real map`, `fake hint rebuilt and clamped` |
| Maps capped at `TREASURE_MAP_MAX`, relics at `TREASURE_RELIC_MAX` | PASS | T5: `maps capped at TREASURE_MAP_MAX`, `relics capped at TREASURE_RELIC_MAX` |
| Days clamped | PASS | T5: `hint days clamped`, `foundDay clamped to current day`, `mapDug days clamped`, `relic days clamped` |
| Short site list topped up to 20 without duplicate coordinates | PASS | T5: `short site list topped up to 20`, `topped-up sites unique coordinates`, `topped-up sites unique ids`, `saved short-list coordinates preserved` |
| `Shift+M` grants one full real map | PASS | T5: `Shift+M grants a real full chart`, `Shift+M exact X (zero fuzz)`, `Shift+M chart points at a real site` |
| `Shift+N` teleports to the next undug landing point, clamped, camera updated, beep | PASS (beep call in code) / UNVERIFIED (audio) | T5: `Shift+N teleports to an undug landing point`, `Shift+N updates camera`, `Shift+N clamps into the world`, `Shift+N advances to another site` |
| `Shift+U` grants a fake map | PASS | T5: `Shift+U grants a fake chart` |
| Debug keys work only with `#debug`, not a normal URL | PASS | T5: `Shift+M does nothing on a normal URL`, `Shift+M does not toggle minimap on a normal URL`, `Shift+N does nothing on a normal URL`, `Shift+N does not toggle labels on a normal URL`, `Shift+U does nothing on a normal URL` |
| Shift+G/P/B/F and F behaviour kept | PASS | T5: `Shift+G debug gold still works`, `P debug port hop still works`, `Shift+B debug famous hop still works`, `Shift+F debug duel still works`, `F debug encounter still works` |
| All new text fits in Greek and English | PASS (harness metric) / UNVERIFIED (real EBG glyphs) | T5: every `fragment hint fits 184 px <lang> <port>` (all ports), `tavern offer fits 264 px el/en`, `tavern buttons fit their rects el/en`, `SELL_RELICS buttons fit el/en`, `relic-sale message fits 264 px el/en`, `dig prompt fits 74 px el/en`, `battle chart line fits 204 px el/en`, `log relic line fits 184 px el/en` |
| TOC contains the required names | PASS | Static check: `TREASURE` line has `MAIN_SEA`, `drawTreasureFragment`, `attemptShoreDig`, `claimTreasure`, `grantTreasureMap`, `isShadyPort`; `openTreasureMaps` is in `PORTS` |
| `SAVE_VERSION` still 4 | PASS | Static: `SAVE_VERSION: 4`; T5: `SAVE_VERSION stays 4` |
| PALETTE exactly 256 colours; no new colour literals | PASS | T5: `PALETTE has 256 entries`, `PALETTE has 256 unique colours`; added-line scan found no `#hex`, `rgb()` or `hsl()` |
| Game parses and New Game works | PASS (headless) | VERIFY `SYNTAX_OK`; T5: `New Game still generates 20 sites`; T1-T4 reruns |
| No regressions in T1-T4 | PASS | T1 31/31, T2 47/47, T3 37/37, T4 65/65 |
| Browser rendering, real keyboard and actual font metrics | UNVERIFIED | Node `vm` with stubbed canvas/DOM; Debug card 6 covers Firefox/Chrome |

## Commands and output

Card VERIFY command:

```
$ mkdir -p /tmp/mn5e
$ python3 - <<'PY'
import re
s=open('index.html').read()
m=re.findall(r'<script>(.*?)</script>', s, re.S)
open('/tmp/mn5e/game.js','w').write(m[-1]); print('script bytes', len(m[-1]))
PY
script bytes 627192

$ node --check /tmp/mn5e/game.js && echo SYNTAX_OK
SYNTAX_OK
```

T5 headless harness (real `index.html` script in Node `vm` with stubbed canvas/DOM/localStorage,
captured `keydown` listener and the same 0.52 px-per-glyph width metric; not a browser), exit
code 0:

```
$ node /tmp/mn5e/assert-t5.js
...
RESULT pass 888 fail 0
```

Key groups in that run: 5E save compatibility, 5E round-trip, bad-record dropping, short-list
top-up, caps/day clamps, debug keys with and without `#debug`, existing debug keys, and per-port
fragment-hint/tavern/log text fitting in both languages.

Regression harnesses, all exit code 0:

```
$ node /tmp/mn5e/assert.js > /tmp/mn5e/t1-final-t5.txt 2>&1; echo $?
0
$ tail -1 /tmp/mn5e/t1-final-t5.txt
RESULT pass 31 fail 0

$ node /tmp/mn5e/assert-t2.js > /tmp/mn5e/t2-final-t5.txt 2>&1; echo $?
0
$ tail -1 /tmp/mn5e/t2-final-t5.txt
RESULT pass 47 fail 0

$ node /tmp/mn5e/assert-t3.js > /tmp/mn5e/t3-final-t5.txt 2>&1; echo $?
0
$ tail -1 /tmp/mn5e/t3-final-t5.txt
RESULT pass 37 fail 0

$ node /tmp/mn5e/assert-t4.js > /tmp/mn5e/t4-final-t5.txt 2>&1; echo $?
0
$ tail -1 /tmp/mn5e/t4-final-t5.txt
RESULT pass 65 fail 0
```

Static checks:

```
PALETTE entries 256 unique 256
SAVE_VERSION: 4
TOC TREASURE: MAIN_SEA, drawTreasureFragment, attemptShoreDig, claimTreasure,
              grantTreasureMap, isShadyPort
TOC PORTS: openTreasureMaps
Added-line colour scan: no #hex / rgb() / hsl() outside the existing palette
```

`git diff --stat` before this report was committed:

```
 index.html | 165 ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++---------
 1 file changed, 141 insertions(+), 24 deletions(-)
```

## Deviations / notes

- The landing-point validation is slightly stricter than the card's literal "main sea": it also
  requires precise water and a non-river point, matching how `findMainSeaLandingPoint` builds
  sites. Without that, a land point could pass the coarse 16 px main-sea mask and never be
  recomputed.
- Top-up reuses the fresh sites already generated by `resetNewGame` instead of calling
  `generateTreasureSites` again; this keeps loading cheap and guarantees unique source
  coordinates.
- Shift+M forces the returned chart to a full exact-X map after the normal grant path, so the
  debug helper still benefits from site selection and the map cap.
- The Maps log hint keeps its shrink-only path because T3 asserts the exact `LOG_MAPS_HINT`
  text; it already fits its 92 px column. The fragment hint and tavern labels use shrink plus
  ellipsis.
- "No console errors" and real font metrics remain UNVERIFIED in a browser; Debug card 6 covers
  Firefox/Chrome, real keyboard events and localStorage.
- No data block was read, grepped inside or edited. No amend or rebase was used.
