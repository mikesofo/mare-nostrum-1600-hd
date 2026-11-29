# Coder Report — F-20261129-nations-5f / fix1
<!-- Owner: Code mode -->

STATUS: DONE

## Scope
Final Step 5F fix for the independent D1 findings: B1 (pirate disgrace demotion and
repeated promotion reward), B2 (pirate-friendly ports refusing pirate entry) and B3
(Constantinople initial hull overlap). Only `index.html`, `ai/state.md` and this report
were changed. No save-format change, new save field, dependency, colour literal or
generated-data edit.

## Files changed
| File | Change | Why |
|---|---|---|
| index.html | `addDisgrace()` ignores pirate clans; `openPortScreen()` reuses `isPirateFriendlyPort()` for pirate entry; new `getClearStartHeading()` used by `resetNewGame()`; TOC/comment accuracy | B1, B2, B3 |
| ai/state.md | D1 recorded DONE/CHANGES_REQUESTED; F1 recorded DONE; open issue closed | Ledger |
| ai/reports/F-20261129-nations-5f-fix1.md | This report | Delivery |

## B1 — pirate rank is no longer demoted by crown disgrace
- `addDisgrace()` now returns immediately for `isPirateNation()`. Pirate rank therefore
  remains the monotonic fame ladder already computed by `getEarnedVeniceRank()` on every
  `addFame()`; no new save field, save version bump or reward-tracking state was added.
- `applyAttackRelations()` is unchanged. Own-faction and victim relation penalties still
  apply exactly as before; only the crown disgrace/rank-decrement path is skipped.
- Regression (`/tmp/kilo/nations-fix1-check.js`) runs the D1 sequence for Maniots, Uskoks
  and Barbary: seed fame 40, real home entry grants rank 1 and the 400 gold reward
  (200 -> 600), then three real `startSeaBattle()` + `resolveSeaBattle("ESCAPE")` attacks
  on neutral factions, then home re-entry. Result for all three: rank stays 1, fame stays
  40, disgrace stays 0, each victim loses 14 relation, own faction loses 12 per attack,
  and the second entry pays nothing (gold stays 600). A crown control confirms
  `addDisgrace(DISGRACE_LIMIT)` still demotes Venice 1 -> 0.

## B2 — pirate-friendly havens accept their own clans
- `openPortScreen()` now computes `pirateHaven = isPirateNation() && isPirateFriendlyPort(port)`
  and keeps the existing hideout exemption. The `HOSTILE_REFUSE_AT` check remains for
  every non-pirate player and every other port.
- Regression: all three pirate nations enter both Dulcigno and Segna at reputation -100
  (`isHostilePort()` false, `openPortScreen()` true, screen `PORT`). Venice is still
  refused at both ports at -100 with `PORT_REFUSED`.

## B3 — Constantinople initial heading is validated
- New `getClearStartHeading(x, y, startAngle)` tests the default heading first, then
  alternating +/-22.5-degree steps, and returns the first heading whose hull footprint is
  not on land (`isHullOnLand`). `resetNewGame()` passes the existing north heading through
  it, so any clear start keeps the exact old value.
- Only Ottoman/Constantinople changes: heading -pi/2 -> -1.1781 (north + 22.5 degrees),
  land-clear and `isHullBlockedForPlayer()` false. The other 46 starts keep heading
  exactly -pi/2. All 47 starts are clear of land on their initial heading.

### Pre-existing observation, not fixed
- Dutch/Rotterdam's fluyt anchor lies inside a river corridor, so
  `isHullBlockedForPlayer()` is true there even though the hull is not on land. This is a
  river rule, not B3's land overlap; it is pre-existing and was deliberately left alone
  because the fix packet forbids changing any of the other 46 starts. B3's land-overlap
  criterion passes for all 47.

## Verification (actual output)
```
$ node /tmp/kilo/nations-t5-check.js
RESULT: PASS (0 failing checks)                    (exit 0)

$ node /tmp/kilo/nations-t6a-check.js
RESULT: PASS (0 failing checks)                    (exit 0)

$ node /tmp/kilo/nations-t7-check.js
RESULT: PASS (36 passing, 0 failing)               (exit 0)

$ node /tmp/kilo/nations-fix1-check.js
PASS B1 maniots: rank stays 1 after 3 neutral attacks — rank=1 disgrace=0
PASS B1 maniots: victim relations still change — neutrals=venice,ottoman,crimea rels=0->-14,0->-14,0->-14
PASS B1 maniots: no second 400 gold reward on home re-entry — gold 600->600 rank=1
PASS B1 uskoks: no second 400 gold reward on home re-entry — gold 600->600 rank=1
PASS B1 barbary: no second 400 gold reward on home re-entry — gold 600->600 rank=1
PASS B1 crown: disgrace still demotes a crown rank — rank=0 disgrace=0
PASS B2 maniots enters dulcigno at -100 — isHostile=false entered=true screen=PORT
PASS B2 uskoks enters segna at -100 — isHostile=false entered=true screen=PORT
PASS B2 barbary enters dulcigno at -100 — isHostile=false entered=true screen=PORT
PASS B2 crown player still refused at segna at -100 — entered=false screen=MAP notice=PORT_REFUSED
PASS B3 all 47 nation/home starts have hulls clear of land on initial heading — combos=47 landOverlap=(none)
PASS B3 only Constantinople changes heading; other 46 stay north — changed=ottoman/constantinople
PASS B3 Constantinople starts on a nearby clear, unblocked heading — angle=-1.1781 landClear=true unblocked=true
RESULT: PASS (0 failing checks)                    (exit 0)
```

```
$ python3 /tmp/kilo/treasure-static.py          (existing static audit)
PALETTE static: 256 entries, 256 unique; unchanged: True
SAVE_VERSION static: ['5'] baseline: ['4']
DUPLICATE_FUNCTION_NAMES []
... d6fafa6 DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
INDEX_BLOB 1032d20fb0350d744086483672f4a7601316bc69
(exit 0)

$ node /tmp/kilo/nations-fix1-static.js         (fix-scoped audit)
PALETTE static: 256 entries, 256 unique; unchanged: true
SAVE_VERSION static: ['5'] baseline: ['5']
SAVE_VERSION_EDIT false
DUPLICATE_FUNCTION_NAMES []
NEW_COLOR_LITERALS []
EXTERNAL_DEPS []
DATA_BLOCK_HUNKS []
TOC_NEW_HELPER true
NODE_CHECK exit=0 stderr=""
GIT_DIFF_CHECK exit=0 output=""
(exit 0)
```

`node --check /tmp/kilo/nations-game.js` exit 0. `git diff --check` exit 0.

## Acceptance
- [x] B1: pirates are not demoted by crown disgrace; rank stays 1 at fame 40; home
  re-entry does not re-pay 400 gold; victim and own-faction relation changes remain.
- [x] B2: all three pirate nations enter Dulcigno and Segna at -100; crown players are
  still refused at hostile ports.
- [x] B3: all 47 starts are land-clear on the initial heading; only Constantinople's
  heading changes; no generated map data edited.
- [x] Constraints: only `index.html` product edit; PALETTE 256 and unchanged; no new
  colour literals, dependencies, external URLs, data-block hunks or save-version change.

## Deviations
- None from the packet. B3 uses a heading-only fix; no nearby position was needed.
- The Rotterdam river observation above is reported but intentionally untouched.

## Git
Commit message: `Step 5F fix: pirate rank exploit and friendly port entry`.
`git status --short` before commit showed the three intended paths only; the post-commit
`git log --oneline -3` is reported in the Return Envelope.
