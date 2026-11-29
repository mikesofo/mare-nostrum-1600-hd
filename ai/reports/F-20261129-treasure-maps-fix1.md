# Report: F-20261129-treasure-maps - fix 1

Status: DONE
Feature: F-20261129-treasure-maps, single fix task after the T6 debug report.
Files touched: `index.html`, `ai/reports/F-20261129-treasure-maps-fix1.md` (this report).
Product scope: the three reproducible bugs in `docs/TREASURE-DEBUG.md` only. No plan or design change was needed.

## What changed

1. **Dig-advanced days now settle.** The daily block inside `updateSimulation` was extracted into
   `settleDailyUpkeep()` (`index.html:8789`): markets, sailor pools, captain ageing, land income,
   food rations and gold upkeep. The sailing tick calls it once per rolled day (`index.html:8997-8999`).
   `spendHalfDay()` now calls the same helper for every day it rolls (`index.html:3864-3871`).
   The half-day rule is unchanged; day advancement and settlement happen together, so a later
   sailing rollover settles only its own new day. River/ocean encounters stay in the sailing tick.
2. **Tavern offer and feedback rows separated.** The persistent `state.tavernOfferMsg` line is drawn
   first at `y=121`; the transient `state.tavernMsgKey` line stays at `y=129`; the tavern hint stays
   at `y=137` (`index.html:12398-12409`). The error line now uses `fitTextEllipsis` with the same
   264 px budget as the offer. With no offer, the old error/hint layout is byte-for-byte unchanged.
3. **Tavern treasure lines follow the language toggle.** The line now stores its STRING key and
   replacement args (`state.tavernOfferKey`, `state.tavernOfferArgs`) and renders through
   `formatTavernOfferMsg`/`setTavernOfferMsg`/`clearTavernOfferMsg` (`index.html:3999-4022`).
   Seller, gift and relic-sale events use those setters. `toggleLanguage()` deterministically rebuilds
   the visible line from the stored key/args (`index.html:7160-7162`), so Greek -> English -> Greek
   works without leaving the tavern.

## Bug -> root cause -> fix

| Bug (T6 anchor) | Root cause | Fix | Current anchors |
|---|---|---|---|
| 1. Dig days skip settlement (`index.html:3866`) | `spendHalfDay()` incremented `day` directly; the sailing tick was the only caller of the daily settlement, and it only settled its own next rollover. | Extracted the unchanged daily settlement into `settleDailyUpkeep()` and call it from both `spendHalfDay()` and the sailing tick. Each elapsed day settles once. | `settleDailyUpkeep` 8789; `spendHalfDay` 3864-3871; sailing call 8999 |
| 2. Seller line and error overprint at (28,129) (`index.html:12367/12370`) | Both `tavernOfferMsg` and `tavernMsgKey` were drawn at `y=129`; the error line also had no width fitting. | Offer row `y=121`, error row `y=129`, hint row `y=137`; both message rows fit 264 px. Offer is still drawn first. | `drawTavernScreen` 12357; drawn rows 12404-12409 |
| 3. Open message stays in the old language after L (`index.html:3990`, `7125-7132`) | `tavernOfferMsg` stored an already-translated string; `toggleLanguage()` only rebuilt `hudNoticeText`. | Store STRING key + args at event time; rebuild the rendered line in `toggleLanguage()` (and format at event time). | `setTavernOfferMsg` 4010; `toggleLanguage` 7160-7162; sellers 3980/3995; relic sale 6984 |

## Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| Dig day rollover settles markets/upkeep/ageing through the same path as sailing | PASS | `/tmp/mn5e/fix1-check.js`: `settlement ran once per elapsed day`, `markets settled once per elapsed day`, `dig days pay gold upkeep`, `dig days consume food` |
| No double settlement on the next sailing rollover | PASS | `next sailing rollover advances one day`, `sailing settles exactly once`, `sailing markets settle exactly once`, `no double upkeep after dig days` |
| Half-day rule preserved | PASS | `half-day remainder preserved` (4 digs at 0.5 progress -> day +2, progress 0.5); T4 `half-day advance rolls into the day`; Chromium `half day charged` |
| Relic/gold/clue rewards unaffected | PASS | T4 65/65 (reward ranges, relic cap, clue grant); Chromium `R at landing gives gold/relic/clue`, `Winning prize grants real map` |
| Offer and error use different rows, offer drawn first | PASS | Real EBG Chromium trace: offer `y=121`, error `y=129`, hint `y=137`; offer call precedes the error call in both locales |
| Offer and error fit 264 px in el and en | PASS | Real EBG widths: el offer 113.59 px, error 59.22 px; en offer 86.48 px, error 52.30 px (limit 264) |
| No-offer layout not broken | PASS | `/tmp/mn5e/fix1-check.js`: `no-offer error row unchanged el/en`, `no-offer hint row unchanged el/en`; Chromium `Insufficient-gold error does not overprint seller message` |
| Seller offer follows L both ways | PASS | `seller Greek line`, `seller English after toggle`, `seller Greek again after toggle`; real-browser L-key trace |
| Gift line follows L both ways | PASS | `gift key stored`, `gift Greek line`, `gift English after toggle`, `gift Greek again after toggle` |
| Relic-sale line follows L both ways | PASS | `relic key and args stored`, `relic Greek line`, `relic English after toggle`, `relic Greek again after toggle` |
| No new dependencies, colour literals, STRING/CONFIG entries or save-version change | PASS | Static checks: `NEW_COLOR_LITERALS []`, `DATA_BLOCK_HUNKS []`, `SAVE_VERSION ['4']`, `PALETTE entries 256 unique 256` |
| English comments only | PASS | All added/changed code comments are English. |

## Commands and output

```text
$ python3 - <<'PY'
import re
s=open('index.html').read()
m=re.findall(r'<script>(.*?)</script>', s, re.S)
open('/tmp/mn5e/game.js','w').write(m[-1]); print('script bytes', len(m[-1]))
PY
script bytes 628383

$ node --check /tmp/mn5e/game.js && echo SYNTAX_OK
SYNTAX_OK
# exit 0
```

T1-T5 harness rerun (regenerated `/tmp/mn5e/game.js` above):

```text
$ node /tmp/mn5e/harness.js            # exit 0
legacy load true fresh sites 20 maps 0 dug 0 relics 0
MAIN_SEA cached false findLandNear near Candia {"x":10557,"y":14793.5}

$ node /tmp/mn5e/assert.js             # exit 0
RESULT pass 31 fail 0

$ node /tmp/mn5e/assert-t2.js          # exit 0
RESULT pass 47 fail 0

$ node /tmp/mn5e/assert-t3.js          # exit 0
RESULT pass 37 fail 0

$ node /tmp/mn5e/assert-t4.js          # exit 0
RESULT pass 65 fail 0

$ node /tmp/mn5e/assert-t5.js          # exit 0
RESULT pass 888 fail 0
# 31+47+37+65+888 = 1,068 PASS, 0 FAIL
```

Targeted bug checks (`/tmp/mn5e/fix1-check.js`, all three bugs):

```text
$ node /tmp/mn5e/fix1-check.js         # exit 0
PASS dig N half-days advance elapsed days
PASS half-day remainder preserved
PASS settlement ran once per elapsed day
PASS markets settled once per elapsed day
PASS dig days pay gold upkeep
PASS dig days consume food
PASS next sailing rollover advances one day
PASS sailing settles exactly once
PASS sailing markets settle exactly once
PASS no double upkeep after dig days
PASS offer drawn el / error drawn el
PASS offer and error use different rows el
PASS offer drawn before error el
PASS offer fits 264 px el / error fits 264 px el
PASS no-offer error row unchanged el / no-offer hint row unchanged el
PASS offer drawn en / error drawn en
PASS offer and error use different rows en
PASS offer drawn before error en
PASS offer fits 264 px en / error fits 264 px en
PASS no-offer error row unchanged en / no-offer hint row unchanged en
PASS seller key stored / Greek line / English after toggle / Greek again
PASS gift key stored / Greek line / English after toggle / Greek again
PASS relic key and args stored / Greek line / English after toggle / Greek again
RESULT pass 39 fail 0
```

Static audit:

```text
$ python3 /tmp/kilo/treasure-static.py   # exit 0
PALETTE static: 256 entries, 256 unique; unchanged: True
SAVE_VERSION static: ['4'] baseline: ['4']
UNCHANGED_BODY drawMinimap True
UNCHANGED_BODY drawChartScreen True
UNCHANGED_BODY updateSimulation False   # expected: daily block moved into settleDailyUpkeep
UNCHANGED_BODY startDuel True
UNCHANGED_BODY updateDuelSimulation True
UNCHANGED_BODY tradeGood True
DUPLICATE_FUNCTION_NAMES []
DATA_BLOCK_HUNKS []
NEW_COLOR_LITERALS []
SAVE_VERSION_EDIT False
INDEX_BLOB c1fd509ad12c05e1e278ae553a892ee397dae7dd
```

Current-diff checks (uncommitted change): `PALETTE entries 256 unique 256`, `SAVE_VERSION ['4']`,
`DATA_BLOCK_HUNKS []`, `NEW_COLOR_LITERALS []`, `SAVE_VERSION_EDIT False`.

Debug browser suites (real Chromium 158 / Firefox 161, normal and `#debug` URL):

```text
$ python3 /tmp/kilo/treasure-chromium.py      # exit 0
RESULT normal {'PASS': 33, 'FAIL': 0, 'UNVERIFIED': 0}
RESULT #debug {'PASS': 33, 'FAIL': 0, 'UNVERIFIED': 0}
CONSOLE_ERRORS []

$ node /tmp/kilo/treasure-firefox-full.mjs    # exit 0
RESULT normal {"PASS":33,"FAIL":0,"UNVERIFIED":0}
RESULT debug {"PASS":33,"FAIL":0,"UNVERIFIED":0}
CONSOLE_ERRORS 0
FIREFOX_GUI_BOTH_URLS_PASS

$ python3 /tmp/kilo/treasure-extra.py         # exit 0
UPKEEP [{'day': 1, 'progress': 0.5, 'gold': 200, 'food': 60}, {'day': 2, 'progress': 0, 'gold': 196, 'food': 57}, {'day': 2, 'progress': 0.5, 'gold': 196, 'food': 57}, {'day': 3, 'progress': 0, 'gold': 192, 'food': 54}, {'day': 4, 'progress': 0.00335, 'gold': 188, 'food': 51}]
ACTUAL_RELOAD_CONTINUE MAP True
GENUINE_PRE5E_V4 {'screen': 'MAP', 'pos': [10527, 14785.5], 'day': 87, 'gold': 431, 'sites': 20, 'maps': 0, 'relics': 0, 'dug': 0} SAME_POSITION True
CONSOLE_ERRORS []

$ node /tmp/kilo/treasure-firefox-extra.mjs   # exit 0
ACTUAL_RELOAD_CONTINUE MAP true
GENUINE_PRE5E_V4 ... SAME_POSITION true
FIREFOX_GUI_BOTH_URLS_PASS
```

Real EBG font layout/L-key trace (Chromium, `/tmp/mn5e/fix1-layout-real.py`, exit 0):

```text
el: offer y=121 w=113.59, error y=129 w=59.22, hint y=137; offerFirst=true; maxW264=true
en: offer y=121 w=86.48,  error y=129 w=52.30, hint y=137; offerFirst=true; maxW264=true
langToggle: price 124; el -> en message -> Greek again; backLang el
CONSOLE ERRORS []
```

## Deviations and notes

- No design change. `SAVE_VERSION` stays 4; the new tavern fields are transient and not saved.
- `updateSimulation` is intentionally no longer a byte-identical function: the unchanged daily
  settlement body moved to `settleDailyUpkeep()`. Its behaviour is the same for sailing.
- Test-only changes outside the repository (not product code):
  - `/tmp/mn5e/assert-t4.js`: the old `second dig adds no gold` expectation encoded the bug. It now
    asserts that the rolled dig day pays exactly one daily upkeep and food ration.
  - `/tmp/kilo/treasure-core.js`: the repeated/wrong-shore/lake "gives nothing" fixtures now reset
    `dayProgress` first so they test the absence of rewards rather than day upkeep, and the
    language check now creates its offer through `setTavernOfferMsg` (the real event setter) instead
    of assigning a pre-translated string. Assertion count is unchanged.
- No FONTS, MAP DATA or TERRAIN DATA block was read, grepped inside, or edited. No new colour
  literals, dependencies, STRINGS keys or CONFIG tuning were added.
