# Report: F-20261129-treasure-maps - T2/5

Status: DONE
Card: Subtask 2/5 - Finding and buying maps
Files touched: `index.html`, `ai/reports/F-20261129-treasure-maps-T2.md` (this report)

## What changed

- `resolveSeaBattle` WIN (`index.html:4447`): after loot/crew/deeds/famous handling, rolls
  `CONFIG.MAP_FIND_CHANCE` (or `MAP_FAMOUS_CHANCE` when `summary.famous` is set), calls
  `grantTreasureMap({ fakeChance: 0, source: "prize" })`, and sets `summary.mapFound = true`
  only when a chart was actually granted. Skips the roll at `TREASURE_MAP_MAX`.
- `drawBattleResultModal` (`index.html:16011`): when `res.mapFound`, draws
  `TREASURE_MAP_FOUND` at y `123` in `6.2` px `CPC.MUTED_GOLD` (shrinks only if wider than
  204 px). It sits below the relation line at y102 and the duel line at y114, and above the
  Continue button at y134.
- New `rollTavernMapEvent(port)` (`index.html:3854`, listed in the TOC): clears
  `tavernMapOffer`/`tavernOfferMsg`, skips entirely at `TREASURE_MAP_MAX` or when
  `pickTreasureSiteForMap()` has no candidate, otherwise rolls exactly one event:
  - gift first: `TAVERN_GIFT_CHANCE`, grants a real chart (`fakeChance: 0`, source `tavern`)
    and sets `state.tavernOfferMsg = TREASURE_TAVERN_GIFT`;
  - else seller: `TAVERN_SELLER_CHANCE`, price in `MAP_PRICE_MIN..MAP_PRICE_MAX`, fake chance
    `FAKE_MAP_HAVEN_CHANCE` when `isShadyPort(port)` else `FAKE_MAP_CHANCE`, stores
    `state.tavernMapOffer = { price, fake }` and sets the `TREASURE_OFFER` line with its price.
  `openTavernScreen` (`index.html:6543`) calls it before its existing `saveGame()`, so a gift is
  persisted.
- `getTavernItems` (`index.html:6548`): HIRE, optional REPAY (debt and gold), then BUY_MAP when
  an offer exists or SELL_RELICS when relics exist, then BACK; capped at 4 items.
- `activateTavernButton` (`index.html:6562`):
  - BUY_MAP: if gold < price, keeps the offer and sets `ERR_NO_GOLD`; otherwise deducts,
    grants with the offer's fake chance, clears offer/message, sets `TREASURE_BOUGHT` and
    calls `saveGame()`. A failed grant refunds the price and keeps the offer.
  - SELL_RELICS: adds `getRelicTotalValue()`, clears relics, shows `TREASURE_RELICS_SOLD`
    with the value, and calls `saveGame()`.
  - HIRE, REPAY and BACK are unchanged.
- `TAVERN_BTN_RECTS_4` and `getTavernButtonRect(i, count)` (`index.html:11099`,
  `index.html:11106`): x 24/92/160/228, w 62. The 3-item layout keeps the old 84 px rects.
  The hover, click and draw loops now use `getTavernButtonRect`.
- `drawTavernScreen` (`index.html:11794`): draws `state.tavernOfferMsg` first at y129, shrunk
  to fit 264 px, then the existing message and hint lines.
- TOC: added `rollTavernMapEvent` to the TREASURE entry.
- No new `CONFIG` or `STRINGS` keys were needed; T2 reuses the T1 keys. No new colour literals
  or dependencies.

## Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| Sea-battle WIN can grant a chart (`MAP_FIND_CHANCE`) | PASS | Harness: `win grants a chart`, `prize chart is real`, `prize chart source` |
| Famous defeat uses `MAP_FAMOUS_CHANCE` | PASS | Harness: `famous win grants a chart`, `famous summary.famous` |
| `summary.mapFound` only when granted | PASS | Harness: `mapFound set on grant`, `mapFound absent on failed roll`, `win skips chart at map cap` |
| Battle-result chart line at y123, 6.2 px, `CPC.MUTED_GOLD`, no overlap | PASS (draw path) / UNVERIFIED (browser pixels) | Harness `draw paths do not throw`; static diff shows y123 between y114 and y134. Real browser rendering not run. |
| One tavern map event per visit, not both | PASS | Harness: `gift grants exactly one chart`, `gift makes no seller offer`, `seller makes no gift chart` |
| Gift chance grants a real chart and sets `tavernOfferMsg` | PASS | Harness: `gift sets tavernOfferMsg` |
| Seller chance builds `{price,fake}`; fake chance depends on shady port | PASS | Harness: `seller offer has price+fake chance`, `seller price within CONFIG range`, `ordinary port fake chance`, `shady port fake chance` (Milo 0.55) |
| Event skipped at `TREASURE_MAP_MAX` or with no real candidate | PASS | Harness: `tavern skips event at map cap`, `tavern skips event with no real candidate` |
| Buying deducts gold, adds a map, clears the offer, sets `TREASURE_BOUGHT`, saves | PASS | Harness: `buy deducts gold`, `buy adds a map`, `buy clears offer`, `buy sets TREASURE_BOUGHT`, `buy saves the new chart` |
| Insufficient gold keeps the offer and sets `ERR_NO_GOLD` | PASS | Harness: `no gold keeps the offer`, `no gold keeps gold`, `no gold adds no map`, `no gold sets ERR_NO_GOLD` |
| Relic sale adds value, clears relics, saves | PASS | Harness: `relic sale adds value` (125), `relic sale clears relics`, `relic sale message has value`, `relic sale is saved` |
| 4 tavern items fit the panel; rect helper used by draw + both click loops | PASS (math) / UNVERIFIED (visual) | Harness: `4-item rects inside panel`, `4-item rects do not overlap`, `4-item rect starts 24/92/160/228`, `buy button uses 4-item rect`; loops use `getTavernButtonRect` (diff). Last rect ends at x290 in the 284-wide panel at x18. |
| `drawTavernScreen` draws `tavernOfferMsg` first and shrinks to 264 px | PASS (draw path) / UNVERIFIED (visual) | Harness draws a 200-character offer line without error; the shrink branch is `Math.max(4.6, fSmall * (264 / offerW))`. |
| Hire/repay/back and normal battles unchanged | PASS (logic) / UNVERIFIED (browser) | Harness: `hire/back items unchanged`, `back returns to port`; LOSE/ESCAPE paths and hire/repay bodies are untouched in the diff. |
| Game parses and New Game works | PASS | `node --check` SYNTAX_OK; every harness run calls `resetNewGame` (20 sites). |
| PALETTE stays 256 colours; no new literals | PASS | `PALETTE entries 256 unique 256` |
| All text in STRINGS, tuning in CONFIG, no new dependencies | PASS | Only existing `t()` keys and `CONFIG` values referenced; no external files or libraries added. |

## Commands and output

Card VERIFY command:

```
$ python3 - <<'PY'
import re
s=open('index.html').read()
m=re.findall(r'<script>(.*?)</script>', s, re.S)
open('/tmp/mn5e/game.js','w').write(m[-1]); print('script bytes', len(m[-1]))
PY
script bytes 605738

$ node --check /tmp/mn5e/game.js && echo SYNTAX_OK
SYNTAX_OK
```

T2 headless harness (real `index.html` script in Node `vm` with stubbed canvas/DOM/localStorage;
not a browser), exit code 0:

```
$ node /tmp/mn5e/assert-t2.js
PASS win grants a chart
PASS summary.mapFound set on grant
PASS prize chart is real
PASS prize chart source
PASS famous win grants a chart
PASS famous summary.mapFound
PASS famous summary.famous
PASS no chart on failed roll
PASS mapFound absent on failed roll
PASS gift grants exactly one chart
PASS gift sets tavernOfferMsg
PASS gift makes no seller offer
PASS seller makes no gift chart
PASS seller offer has price+fake chance
PASS seller price within CONFIG range
PASS ordinary port fake chance
PASS shady port fake chance
PASS offer message mentions price
PASS 4-item rects inside panel
PASS 4-item rects do not overlap
PASS 4-item rects use 62 width
PASS 4-item rect starts 24/92/160/228
PASS 3 items keep old rect
PASS no rect beyond count
PASS 4 items with debt+offer
PASS buy button uses 4-item rect
PASS buy deducts gold
PASS buy adds a map
PASS buy clears offer
PASS buy sets TREASURE_BOUGHT
PASS bought map from tavern source
PASS buy saves the new chart
PASS no gold keeps the offer
PASS no gold keeps gold
PASS no gold adds no map
PASS no gold sets ERR_NO_GOLD
PASS relic item present
PASS relic sale adds value
PASS relic sale clears relics
PASS relic sale message has value
PASS relic sale is saved
PASS tavern skips event at map cap
PASS tavern skips event with no real candidate
PASS win skips chart at map cap
PASS hire/back items unchanged
PASS back returns to port
PASS draw paths do not throw
RESULT pass 47 fail 0
```

T1 regression harness, exit code 0:

```
$ node /tmp/mn5e/assert.js
...
PASS getTreasureMapEntries shape
generation ms 632
RESULT pass 31 fail 0
```

Static checks:

```
$ python3 (PALETTE and T2 wiring)
PALETTE entries 256 unique 256
TAVERN_BTN_RECTS_4 2
getTavernButtonRect 4
rollTavernMapEvent 3
mapFound 2
```

`git diff --stat` before commit:

```
 index.html | 116 +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++-----
 1 file changed, 107 insertions(+), 9 deletions(-)
```

## Commit

Implementation commit (staged `index.html` and this report only):

```
$ git add index.html ai/reports/F-20261129-treasure-maps-T2.md
$ git commit -m "Step 5E (2/5): maps from prizes and taverns"
[master 566ea2a] Step 5E (2/5): maps from prizes and taverns
 2 files changed, 294 insertions(+), 9 deletions(-)
 create mode 100644 ai/reports/F-20261129-treasure-maps-T2.md

$ git log --oneline -3
566ea2a Step 5E (2/5): maps from prizes and taverns
48edb31 Step 5E (1/5): treasure data, sites and saved state
6bc74f5 Plan for Step 5E (refined)
```

Real hash: `566ea2a` (`566ea2a` is the full short hash reported by git; use
`git show 566ea2a` for the full SHA).

Because a commit cannot contain its own hash and the card forbids amend/rebase, this Commit
section was recorded in a report-only follow-up commit after `566ea2a`.

## Deviations / notes

- The seller's `fake` field holds the fake chance (0.55/0.25), matching the plan's wording;
  the buy path passes it as `grantTreasureMap({ fakeChance: offer.fake })`.
- The tavern event logic is a small helper (`rollTavernMapEvent`) instead of being inlined in
  `openTavernScreen`; behaviour follows the card and the helper is added to the TOC.
- If `grantTreasureMap` unexpectedly fails during a buy, the price is refunded and the offer is
  kept so the player never pays for nothing. With the event's own candidate/cap guards this is
  defensive only.
- Gift charts are persisted by the existing `saveGame()` call in `openTavernScreen`; buys and
  relic sales call `saveGame()` directly as specified.
- Browser-only checks (Firefox/Chrome rendering, real mouse/keyboard, actual localStorage
  round-trip, visual overlap at y102/114/123 and the 4-button row) remain UNVERIFIED; Debug
  card 6 covers them.
- No amend or rebase was used. `docs/PLAN-5E.md` and `docs/PLAN.md` were not touched.
