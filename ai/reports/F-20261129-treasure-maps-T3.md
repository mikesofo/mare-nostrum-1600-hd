# Report: F-20261129-treasure-maps - T3/5

Status: DONE
Card: Subtask 3/5 - Maps tab in the log, T key and parchment fragments
Files touched: `index.html`, `ai/reports/F-20261129-treasure-maps-T3.md` (this report)

## What changed

- `toggleLogScreen(tab)` (`index.html:6799`): takes an optional tab, opens on `CAPTAIN` by
  default and on `MAPS` when asked, sets `state.logTab`, resets `logScroll`, and clamps
  `state.mapIndex` when opening on Maps. Closing is unchanged.
- New `openTreasureMaps()` (`index.html:6822`): opens the log on Maps only from `MAP`, remembers
  `MAP` as the return screen and clamps `mapIndex`.
- `KeyT` is added to `isToggleKey` (`index.html:7740`) so a held key does not repeat. The handler
  (`index.html:7940`): on `MAP` calls `openTreasureMaps`; on `LOG/CAPTAIN` switches to Maps; on
  `LOG/MAPS` closes via `toggleLogScreen`; other screens are unchanged. `R` is untouched (no
  `KeyR` anywhere).
- LOG key block (`index.html:7964`): Left/Right toggle `CAPTAIN`/`MAPS` in both languages and
  clamp `mapIndex` on entry. On `MAPS`, Up/Down move `state.mapIndex` with clamping. On
  `CAPTAIN`, the existing reputation Up/Down (and W/S) scroll is unchanged. Enter/Space and
  Escape still close the log.
- `drawLogScreen` (`index.html:11887`): header, close button and close hint are kept. Tabs
  (`LOG_TAB_CAPTAIN`, `LOG_TAB_MAPS`) are drawn right-aligned on the title line, active in
  `CPC.SEPIA`, inactive in `CPC.MUTED_GOLD`, with no body shift. The whole captain body is
  wrapped in `if (logTab === "CAPTAIN")`. The Maps branch draws:
  - left column x24-110: numbered `TREASURE_MAP_FULL`/`TREASURE_MAP_PIECE` rows, the
    `TREASURE_MAP_DUG` marker, a selection wedge and a centred scroll window
    (`CONFIG.LOG_MAP_ROWS`, new at `index.html:257`), with `TREASURE_NO_MAPS` when empty;
  - right x116-300: `drawTreasureFragment(116, 32, 184, 104, entry)`;
  - `LOG_RELICS` count/value when relics exist and `LOG_MAPS_HINT` at the bottom left.
- `drawTreasureFragment` (`index.html:4317`) in the TREASURE section, with helpers
  `treasureFragmentSeed` (`index.html:4274`) and `traceTreasureTornRect` (`index.html:4285`):
  - torn-edge clip from a deterministic FNV-1a hash of the map id, identical every frame;
  - parchment fill (`CPC.AGED_PAPER`) on the ragged outline with a thin `CPC.MUTED_GOLD` ink
    border drawn outside the clip;
  - `COAST_POLYGONS` (sharp real rings, never the chart cache) clipped to the crop around the
    site/decoy; the crop width is `CONFIG.TREASURE_MAP_SPAN_PX`, with uniform scale;
  - sepia coastline strokes, a small letterless compass rose, and an X at the exact point
    (full/fake) or the fuzzed point (piece);
  - for `piece !== null` the coast is clipped to one side of a dashed vertical tear through the
    fuzzed X, and the X is drawn after that clip so it stays visible;
  - hint line from `TREASURE_HINT_1`/`TREASURE_HINT_N` + `TREASURE_DIRS` +
    `getPortDisplayName`; no port markers or port labels are drawn on the fragment body.
- TOC updated: `drawTreasureFragment` under TREASURE and `openTreasureMaps` under PORTS.
- Minimap, sailing, battle, duel, tavern and port code were not touched. No new STRINGS keys
  were needed; `LOG_MAP_ROWS` is the only new CONFIG value. No colour literals were added.

## Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| `toggleLogScreen` accepts a tab and sets `state.logTab` | PASS | `toggleLogScreen(tab)` at 6799; harness `toggleLogScreen(MAPS) clamps` |
| `openTreasureMaps` opens LOG/MAPS from MAP only and clamps `mapIndex` | PASS | 6822; harness `openTreasureMaps clamps mapIndex`; guard `state.screen !== "MAP"` returns |
| `T` on MAP opens Maps; on LOG/CAPTAIN switches to MAPS; on LOG/MAPS closes | PASS | Harness: `T on MAP opens LOG`, `T opens MAPS tab`, `T on LOG/CAPTAIN switches to MAPS`, `T on LOG/MAPS closes` |
| `KeyT` added to `isToggleKey`; held key ignored | PASS | 7740; harness `held T is ignored` |
| `R` untouched | PASS | `KeyR` count 0 in index.html |
| Left/Right switch CAPTAIN/MAPS in both languages | PASS | Harness `Right switches to MAPS`, `Left switches to CAPTAIN` (same code path for el/en) |
| Up/Down move `mapIndex` with scroll window and clamping | PASS | Harness `Down at last chart stays`, `Up moves selection`, `Up clamps at zero`, `Down clamps at last`; window centred in draw at 12008 |
| Captain reputation scroll / Enter / Space / Esc unchanged | PASS | Captain branch keeps `logScroll`; `Escape still closes LOG`; Enter/Space close path unchanged |
| Tabs right-aligned on the title line, active SEPIA, inactive MUTED_GOLD, no body shift | PASS (draw calls) / UNVERIFIED (pixels) | Harness: `captain tab active sepia`, `maps tab inactive muted gold`, `maps tab active sepia`, `captain tab inactive muted gold`; heading rule still at y26, body at y32 |
| Header, close button and close hint kept | PASS | Harness: `title and close still drawn`, `close hint still drawn` |
| Captain body only on CAPTAIN; Maps tab on MAPS | PASS | `if (logTab === "CAPTAIN")` at 11912; `captain tab draws`, `Maps tab draws all entry types` |
| Left column shows full/piece lines, dug marker, selection, scroll and empty state | PASS | Harness: `dug marker drawn`, `empty maps state drawn`, `Maps tab draws all entry types`; selection wedge and scroll window at 12009-12026 |
| Right column calls `drawTreasureFragment` | PASS | 12034; harness `Maps tab draws all entry types` |
| `LOG_RELICS` count/value and `LOG_MAPS_HINT` drawn | PASS | Harness `relic count/value line drawn`, `maps hint drawn` |
| Fragment: deterministic torn clip hashed from map id | PASS | `treasureFragmentSeed`; same seed used for fill and border; harness draws every frame without throwing |
| Fragment: parchment bg, COAST_POLYGONS crop via `TREASURE_MAP_SPAN_PX`, sepia strokes, compass rose | PASS (draw path) / UNVERIFIED (pixels) | 4317-4462; harness `fragment drew coast strokes` |
| Full map: exact X; fake: plausible decoy X | PASS (data path) / UNVERIFIED (pixels) | X uses `base.lon/lat` and fake `base = map.decoy`; harness `fragment draws full`, `fragment draws fake` |
| Piece: coast only on one side of a vertical tear through the fuzzed X; X stays visible | PASS (clip order) / UNVERIFIED (pixels) | Piece clip at 4354-4358; X is drawn after the coast clip restore at 4421-4433; harness `fragment draws piece` |
| Hint line from TREASURE_HINT_1/N + dirs + port name | PASS | Harness text capture includes the hint; fragment draws the line below the parchment |
| No port markers/names on the fragment body | PASS | Harness `no bare port label on fragment` |
| Minimap untouched; TOC updated | PASS | No minimap hunk in the diff; TOC lines 101/104 include the new names |
| All text in STRINGS, tuning in CONFIG, palette-only drawing | PASS | No new STRINGS text; `LOG_MAP_ROWS` in CONFIG; fragment uses only `CPC` aliases (no hex/rgb literals) |
| PALETTE exactly 256 colours | PASS | `PALETTE entries 256 unique 256` |
| Game parses and New Game works | PASS (headless) | `node --check` SYNTAX_OK; every harness calls `resetNewGame`; `New Game still generates 20 sites` |
| No regressions in T1/T2 | PASS | T1 31/31, T2 47/47 |
| Browser rendering / real keyboard | UNVERIFIED | Debug card 6 covers Firefox/Chrome |

## Commands and output

Card VERIFY command:

```
$ python3 - <<'PY'
import re
s=open('index.html').read()
m=re.findall(r'<script>(.*?)</script>', s, re.S)
open('/tmp/mn5e/game.js','w').write(m[-1]); print('script bytes', len(m[-1]))
PY
script bytes 617344

$ node --check /tmp/mn5e/game.js && echo SYNTAX_OK
SYNTAX_OK
```

T3 headless harness (real `index.html` script in Node `vm` with a stubbed canvas 2D context that
records text/path calls, stubbed DOM/localStorage and a captured `keydown` listener; not a
browser), exit code 0:

```
$ node /tmp/mn5e/assert-t3.js
...
RESULT pass 37 fail 0
```

Full list of T3 checks:

```
PASS keydown listener captured
PASS T on MAP opens LOG
PASS T opens MAPS tab
PASS T remembers MAP return
PASS T on LOG/MAPS closes
PASS J still opens CAPTAIN
PASS T on LOG/CAPTAIN switches to MAPS
PASS T switch path closes from MAPS
PASS held T is ignored
PASS Right switches to MAPS
PASS Left switches to CAPTAIN
PASS Escape still closes LOG
PASS openTreasureMaps clamps mapIndex
PASS Down at last chart stays
PASS Up moves selection
PASS Up clamps at zero
PASS Down clamps at last
PASS toggleLogScreen(MAPS) clamps
PASS Maps tab draws all entry types
PASS fragment draws full
PASS fragment draws piece
PASS fragment draws fake
PASS no bare port label on fragment
PASS fragment drew coast strokes
PASS dug marker drawn
PASS captain tab active sepia
PASS maps tab inactive muted gold
PASS maps tab active sepia
PASS captain tab inactive muted gold
PASS title and close still drawn
PASS close hint still drawn
PASS maps hint drawn
PASS relic count/value line drawn
PASS empty maps state drawn
PASS captain tab draws
PASS PALETTE 256 colours
PASS New Game still generates 20 sites
RESULT pass 37 fail 0
```

Regression harnesses, both exit code 0:

```
$ node /tmp/mn5e/assert.js > /tmp/mn5e/t1-rerun.txt 2>&1; echo $?
0
$ tail -1 /tmp/mn5e/t1-rerun.txt
RESULT pass 31 fail 0

$ node /tmp/mn5e/assert-t2.js > /tmp/mn5e/t2-rerun.txt 2>&1; echo $?
0
$ tail -1 /tmp/mn5e/t2-rerun.txt
RESULT pass 47 fail 0
```

Static checks:

```
$ python3 (PALETTE count, symbols, literals)
PALETTE entries 256 unique 256
KeyR 0
PALETTE hex entries 256
drawTreasureFragment defs 1
openTreasureMaps defs 1
isToggleKey KeyT True
LOG_MAP_ROWS 2
TOC drawTreasureFragment True
TOC openTreasureMaps True
fragment hex literals []
fragment rgb/hsl []
```

`git diff --stat` before commit:

```
 index.html | 485 ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++-----------
 1 file changed, 398 insertions(+), 87 deletions(-)
```

## Deviations / notes

- No extra transient field was added for a Maps scroll offset: the visible window is derived
  from `mapIndex` (`first = clamp(sel - rows/2, 0, entries - rows)`), so the saved-state list in
  the plan is unchanged and there is nothing new to save.
- Scroll indicators are a centred selection wedge plus the moving list window; no separate
  scrollbar was drawn to keep the 86-px left column readable.
- `toggleLogScreen` still keeps `logTab` when a Maps view is closed with T or J, so reopening
  with J always shows CAPTAIN as specified while T restores its own tab.
- The fragment hint line is drawn just under the torn parchment, inside the right column; the
  parchment body itself contains no port marker or port label.
- Browser-only rendering (torn shapes, compass, hint fit, tab colours) and real keyboard events
  remain UNVERIFIED here; Debug card 6 covers them.
- On one T2 regression run the buy assertion failed because an earlier random single piece merged
  with the bought chart, so `state.maps.length` stayed the same (intended merge behaviour). For a
  stable regression signal only, the `/tmp` T2 harness sets `CONFIG.MAP_PIECE_CHANCE = 0` before
  its runs; no game code was changed for this. Three consecutive T2 runs then passed 47/47.
