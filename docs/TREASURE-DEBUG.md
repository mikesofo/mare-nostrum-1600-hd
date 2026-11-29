# Step 5E (6/6) — treasure maps debug report (report only)

- Feature/card: `F-20261129-treasure-maps`, T6/6. Review date: **2026-11-29 UTC**.
- Reviewed HEAD: `2ba7927`; baseline: `48edb31^` (`6bc74f5`). Read `AGENTS.md`, `docs/PLAN-5E.md` (fixed decisions, Saved state, T6, Acceptance), and all five `ai/reports/F-20261129-treasure-maps-T[1-5].md` reports.
- **Report complete; acceptance is not clean: 3 reproducible bugs.** No fixes were attempted.
- Initial working tree was clean. The only repository file created/changed by this review is this report. Game blob before/after verification: `d2540ff5f89f935b55f3535b2169c46cc593fa25`.

## Browsers and environment

| Environment/check | Result | Evidence |
| --- | --- | --- |
| Linux graphical session | PASS | X.Org 24.1.15, `DISPLAY=:1`; `xdpyinfo` exit 0. Real graphical windows were available; no headless fallback was necessary. |
| Firefox | PASS | `/usr/bin/firefox`, **Mozilla Firefox 161.0**, build `20261125061307`; native WebDriver BiDi reported `moz:headless:false`, Linux `6.18.63-3-MANJARO`. |
| Chrome/Chromium | PASS | `/usr/bin/chromium`, **Chromium 158.0.8127.36 (Arch Linux)**, Playwright `headless=False`, 1280×720 viewport. Google Chrome-branded executable is not installed; Chromium is the tested Chrome-family browser. |
| Normal URL, both browsers | PASS | `file:///home/michails/Projects/mare-nostrum-1600/index.html`; actual Enter/Enter started a Greek game with 20 sites. |
| Debug URL, both browsers | PASS | Same file URL plus `#debug`; forced document reload, not just hash navigation. Debug cheats and ordinary controls exercised separately. |
| Offline/double-click equivalent | PASS | Opened the actual file URL, no application server, dependency installation, or game-file substitution. Existing local Python Playwright and native Firefox BiDi were used. Browser-local automation endpoints are not game/web servers. |

Firefox's installed release does not support Playwright's `-juggler-pipe` launcher: that attempt exited without a supported connection. Native headed Firefox then worked with its own BiDi protocol; this is **not** an unverified Firefox check. Fresh temporary Firefox profiles and a temporary Chromium context isolated the user's saves. Screenshots/logs/scripts are under `/tmp/kilo/`; no browser artifacts were committed.

Limits: this is bounded browser automation plus code review, not a complete campaign playthrough. Helpers and in-memory fixtures shortened voyages and selected rare ambush/relic/clue/prize outcomes; these probability changes never touched `index.html`. Milo's seller/fake purchase was also exercised with natural event/fake rolls (extra test gold only). Complete hands-off naval/duel victories and long-term economy balance remain UNVERIFIED. Screenshot inspection used real EBG rendering. Palette verification used the static `PALETTE` array only; existing harness palette assertions are supplementary, not the palette evidence.

## Commit/diff and static audit

Commands executed (exit 0):

```sh
git status --short
git log --oneline 48edb31^..HEAD
git diff --stat 48edb31^..HEAD -- index.html
git diff --unified=3 48edb31^..HEAD -- index.html
git diff --name-only 48edb31^..HEAD
python3 /tmp/kilo/treasure-static.py
node --check /tmp/mn5e/game.js
```

Reviewed commits:

```text
2ba7927 Step 5E (5/5): compatibility, debug helpers and text fit
0f4a8cf Step 5E (4/5): digging, treasure and shore risk
3cd8dc0 Step 5E (3/5): maps tab and parchment fragments
83c46cd Step 5E (2/5): record T2 verification commit
566ea2a Step 5E (2/5): maps from prizes and taverns
48edb31 Step 5E (1/5): treasure data, sites and saved state
```

`index.html` feature delta: **1,533 insertions, 115 deletions**. The only other paths changed in the reviewed commit range are the T1–T5 reports, not unrelated game files; `docs/PLAN-5E.md` is unchanged in this range. The report-only review did not edit any of them.

| Audit item | Result | Evidence |
| --- | --- | --- |
| Card/feature scope | PASS | New sites/state/helpers, grant/drop/tavern actions, log fragment UI, landing/dig/ambush, persistence and debug keys are 5E paths. No unrelated combat rewrite, inventory, assets, or dependencies. |
| Shared UI behavior | PASS (bounded) | `drawUiButton` gained a defaulted `minFont` argument and ellipsis for overflowing labels, affecting all callers, not only the tavern. This is a cross-cutting T5 fit change; bounded existing-screen smokes found no new button regression. |
| Duplicate/unused code | PASS with note | No duplicate named function definitions. `TREASURE_FOUND_PLAIN` is unused: only its Greek/English definitions (`index.html:732`, `1112`) occur. This is dead localized text, not a reproduced gameplay bug. No other unused new helper was identified by call-site review. |
| Forbidden colour literals | PASS | Every feature commit checked separately: no newly added hex/RGB/HSL literals; new drawing uses existing `CPC`/palette values. |
| Generated blocks | PASS | No FONTS, MAP DATA, or TERRAIN DATA hunk overlaps in **any** of the six reviewed commits. Source inspection/extraction skipped generated block bodies; they were not edited. Runtime geometry was accessed through existing initialization/helpers. |
| Save version | PASS | `SAVE_VERSION: 4` at `index.html:261`, same as baseline, no version declaration edits in any reviewed commit. |
| Fixed palette | PASS | Static array has **256 entries, 256 unique colours**, byte-equivalent entry sequence to baseline. |
| Unchanged existing paths | PASS (static) | Function-body comparisons: `drawMinimap`, `drawChartScreen`, `updateSimulation`, `startDuel`, `updateDuelSimulation`, `tradeGood` unchanged from baseline. Prize grant and log/tavern additions were reviewed as explicit integration points. |

Static output tail (exit 0; duplicated-body/colour/version checks covered all commits):

```text
PALETTE static: 256 entries, 256 unique; unchanged: True
SAVE_VERSION static: ['4'] baseline: ['4']
UNCHANGED_BODY drawMinimap True
UNCHANGED_BODY drawChartScreen True
UNCHANGED_BODY updateSimulation True
UNCHANGED_BODY startDuel True
UNCHANGED_BODY updateDuelSimulation True
UNCHANGED_BODY tradeGood True
DUPLICATE_FUNCTION_NAMES []
TREASURE_FOUND_PLAIN total references 2 (two locale definitions, no uses)
48edb31 DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
566ea2a DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
83c46cd DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
3cd8dc0 DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
0f4a8cf DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
2ba7927 DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
INDEX_BLOB d2540ff5f89f935b55f3535b2169c46cc593fa25
```

`node --check /tmp/mn5e/game.js`: exit **0**, no output. Before rerunning harnesses, `/tmp/mn5e/game.js` was regenerated from the current main script, with generated HTML blocks excluded, so the tests did not run a stale feature snapshot.

## Existing T1–T5 harness reruns — exact commands and tails

All commands below exited **0**. Harnesses execute game/map initialization with Node canvas/storage stubs; these are not substitutes for the separate real-browser checks.

```text
$ node /tmp/mn5e/harness.js
legacy load true fresh sites 20 maps 0 dug 0 relics 0
MAIN_SEA cached false findLandNear near Candia {"x":10557,"y":14793.5}

$ node /tmp/mn5e/assert.js
PASS bad dug keys dropped
PASS getTreasureMapEntries shape
generation ms 632
RESULT pass 31 fail 0

$ node /tmp/mn5e/assert-t2.js
PASS hire/back items unchanged
PASS back returns to port
PASS draw paths do not throw
RESULT pass 47 fail 0

$ node /tmp/mn5e/assert-t3.js
PASS captain tab draws
PASS PALETTE 256 colours
PASS New Game still generates 20 sites
RESULT pass 37 fail 0

$ node /tmp/mn5e/assert-t4.js
PASS hint mentions T and R in en
PASS PALETTE has 256 entries
PASS PALETTE has 256 unique colours
RESULT pass 65 fail 0

$ node /tmp/mn5e/assert-t5.js
PASS battle chart line fits 204 px en
PASS log maps hint drawn en
PASS log relic line fits 184 px en
RESULT pass 888 fail 0
```

Total assertion harness results: **1,068 PASS, 0 FAIL**. Existing tests do not cover the three reproduced bugs below.

## Browser checklist results

Unless explicitly limited, the evidence applies to **both graphical browsers, both normal and debug URLs**. Browser suites used keyboard events/real keyboard controls and the actual loaded game functions; injected fixtures are identified above. PASS means the stated check passed, not that the whole subsystem is exhaustively certified.

| Checklist / acceptance item | Result | What was done and observed |
| --- | --- | --- |
| New game: coastal site generation and region spread | PASS | 20 deterministic sites. Regions: levant_egypt 3, aegean 3, barbary 2, baltic 2, british_isles 1, italy 2, north_sea 1, atlantic_iberia 1, scandinavia 2, channel 1, low_countries 1, france_atlantic 1. Max 3; east Med exactly 6. All X points precise land, all landing points precise water/main sea/nonriver. Minimum port-to-site-or-landing clearance 72.467 px (>60). |
| Landing approach and radius 20 | PASS | `getNearestUndugSite` accepts 19.99 px and rejects 20.01 px from `seaLon/seaLat`, not the land X. Every site's circle contains a hull-collision-clear ship position (sampled headings/positions); `ts0` was successfully dug from a clear point 2 px from its landing. A full navigated voyage to every site is not claimed. |
| River/lake shore rejects treasure | PASS | Actual river midpoint R: no reward and no time cost. Actual Lake Van shoreline at lon 42.6051889453, lat 38.6: precise water, not main sea; R returned false, no gold/dug changes, “nothing here.” Lake attempts still cost 0.5 day like a wrong shore; zero lake time cost was not verified/claimed. No generated site is in either inland water or river water. |
| Buy a map in Milo, including fake | PASS | Repeated natural Milo tavern visits produced offers; BUY_MAP deducted the offered 80–160 price and granted a chart. Natural fake purchases occurred in both browsers and URL modes; fake identity remained concealed in the map list. Shady rate 0.55 and Milo/Vitylo/hideout classification checked; ordinary rate 0.30 covered by harnesses. |
| Map from a prize | PASS | Started an existing AI ship battle, resolved a fixture win with map-drop chance selected to 1, and observed a real `source:"prize"` chart plus `battleResult.mapFound=true`. Real result modal rendered; ordinary/famous chance branches also covered by T2 harness. No claim of a hands-off naturally won battle. |
| View with T; log/tab navigation | PASS | T opened LOG/MAPS, T closed it, J opened CAPTAIN, arrows switched tabs, Escape returned to MAP. Empty/selected/list paths covered by existing harness. Screenshots show readable real-font layouts in both languages. |
| Full chart versus single-piece X | PASS | Full has zero fuzz/exact X; piece has nonzero ±0.09° offsets (39.2605 world px here), torn side/dashed rip, shifted X. Both real coast crops and hints rendered; no port markers in fragments. Full/piece screenshots reviewed in both browsers. |
| Piece merge | PASS | Restricted candidate fixture to one undug site, granted a piece twice: exactly one map/id remained, `piece:null`, fuzz reset to `{dlon:0,dlat:0}`, exact X restored. Cap/dedup cases also rerun in existing harnesses. |
| Dig with R, rewards and persistence | PASS | R at a landing without an owned map gave gold, marked the site dug, and (selected rare rolls) added a relic and clue. Half day was charged. Repeated dig returned nothing and did not duplicate gold/relics. |
| Wrong shore / fake decoy | PASS | Wrong shore beyond landing radius and a fake decoy's shore produced “nothing,” no gold and no new dug site. Fake was a separated coast decoy, not a random real site. |
| Half-day elapsed-time/upkeep integration | **FAIL** | Digging advances day numbers but permanently bypasses food/wage settlement for those days. Normal sailing subsequently pays only its own next day; see bug 1. |
| Relic sale | PASS | A 125-value relic produced +125 gold, emptied relics, and real localStorage saved no relics. Existing debt/hire/back cases remained functional in T2 harness. |
| Hostile-shore ambush | PASS | Selected hostile relation and ambush roll at an eligible existing site: ENCOUNTER opened, notice was TREASURE_AMBUSH, raider faction matched nearby port, half day charged, site stayed undug. Sail-away returned to MAP; retry/reward paths covered by harnesses. |
| No minimap / ordinary chart treasure markers | PASS | Drawing functions unchanged from baseline. Before/after granting real/fake maps, stabilized pixel-buffer hashes were identical in both browsers for minimap and chart. Chromium's initial readback hashes varied even before grants, so four warm-up draws were used before comparison; no marker inference was made from those initial frames. |
| Save / browser reload / Continue | PASS | Used real localStorage with real+fake maps, a nonzero-fuzz piece, dug site, relic and coordinates. Actual document reload followed by Continue restored the compared sites/maps/dug/relics/position signature exactly in both browsers. |
| Genuine pre-5E v4 save at same position | PASS | Executed the baseline main script from `6bc74f5` in an isolated Node VM with the unchanged runtime map initialization. It generated a v4 save without any treasure fields: day 87, gold 431, position **[10527,14785.5]**. Both current browsers loaded it via localStorage/reload/Continue at exactly that position/day/gold, with 20 sites and empty maps/dug/relics. |
| SAVE_VERSION remains 4 | PASS | Static per-commit audit and the baseline-produced/current saves agree. |
| Greek default and English map UI | PASS | Fresh profiles start Greek; maps/hints/tabs/buttons rendered in Greek and English. 802 real-EBG port-hint renders per browser (401 ports × 2 locales) fit their 184 px allocation; max observed width 97.036 px Chromium / 98.083 px Firefox. |
| Changing language with open seller message | **FAIL** | L changes buttons/interface to English but the existing Greek seller sentence remains Greek; see bug 3. |
| Tavern message layout | **FAIL** | Insufficient-gold error and seller sentence render at identical coordinates and overprint; see bug 2. |
| Console errors | PASS | Chromium pageerror/console-error collectors: `[]`; native Firefox subscribed log-entry collector: `0` errors in the full suite. No exceptions in real render paths exercised. |
| Debug keys and isolation | PASS | Normal URL: Shift+M/N/U grant/move nothing and do not toggle ordinary minimap/labels. `#debug`: Shift+M full exact real map, Shift+N moves/cycles undug sites, Shift+U fake map. Existing harness covers counts/cycling/reset bounds; ordinary M/N controls unchanged except deliberate Shift gating. |
| Sailing / trading / battles / duels / tavern / captain log | PASS (smoke only) | Simulation moved the ship in water; market BUY/SELL changed cargo out/back; battle start/win/result rendered; practice duel start/render/exit worked; tavern hire/debt/back tests and J/captain log render passed. New tavern defects are separately failed above. |
| Complete campaign, unforced rare-outcome rates, natural combat victories | UNVERIFIED | No exhaustive campaign/victory/statistical-rate claim; bounded fixtures/smokes only. |
| Palette remains 256 | PASS | Static array-only check: 256 distinct entries, unchanged from baseline. |

## Real-browser commands, exit codes and tails

All browser-driver commands exited **0 because they are report collectors**; their internal FAIL entries are preserved and **do not mean acceptance passed**.

```text
$ python3 /tmp/kilo/treasure-chromium.py
PASS Shift+M/N/U work in #debug null
PASS Trading BUY/SELL remains functional null
PASS Duel starts/renders null
PASS Sailing simulation moves ship null
RESULT #debug {'PASS': 30, 'FAIL': 3, 'UNVERIFIED': 0}
CONSOLE_ERRORS []
# exit 0; normal URL also 30 PASS / 3 FAIL / 0 UNVERIFIED

$ node /tmp/kilo/treasure-firefox-full.mjs
PASS Trading BUY/SELL remains functional null
PASS Duel starts/renders null
PASS Sailing simulation moves ship null
RESULT debug {"PASS":30,"FAIL":3,"UNVERIFIED":0}
CONSOLE_ERRORS 0
FIREFOX_GUI_BOTH_URLS_PASS
# exit 0; normal URL also 30 PASS / 3 FAIL / 0 UNVERIFIED

$ node /tmp/kilo/treasure-legacy-producer.js
PRE5E_PRODUCER version 4 day 87 position 10527 14785.5 noTreasureFields true
# exit 0

$ python3 /tmp/kilo/treasure-extra.py
ACTUAL_RELOAD_CONTINUE MAP True
UPKEEP [{'day': 1, 'progress': 0.5, 'gold': 200, 'food': 60}, {'day': 2, 'progress': 0, 'gold': 200, 'food': 60}, {'day': 2, 'progress': 0.5, 'gold': 200, 'food': 60}, {'day': 3, 'progress': 0, 'gold': 200, 'food': 60}, {'day': 4, 'progress': 0.003349999999999964, 'gold': 196, 'food': 57}]
GENUINE_PRE5E_V4 {'screen': 'MAP', 'pos': [10527, 14785.5], 'day': 87, 'gold': 431, 'sites': 20, 'maps': 0, 'relics': 0, 'dug': 0} SAME_POSITION True
CONSOLE_ERRORS []
# exit 0

$ node /tmp/kilo/treasure-firefox-extra.mjs
ACTUAL_RELOAD_CONTINUE MAP true
GENUINE_PRE5E_V4 {"screen":"MAP","pos":[10527,14785.5],"day":87,"gold":431,"sites":20,"maps":0,"relics":0,"dug":0} SAME_POSITION true
FIREFOX_GUI_BOTH_URLS_PASS
# exit 0
```

Full logs: `/tmp/kilo/treasure-{static,chromium,firefox-full,extra,firefox-extra}.log`. Runtime diagnostic suites: `/tmp/kilo/treasure-core.js`, `/tmp/kilo/treasure-extended.js`. Native Firefox initial smoke: `node /tmp/kilo/treasure-firefox.mjs` (exit 0). Browser version commands: `firefox --version`, `chromium --version` (both exit 0).

Screenshot evidence (temporary, not committed):

- Chromium: `/tmp/kilo/treasure-chromium-{full,piece}-{el,en}.png` and matching `-debug.png` files.
- Firefox: `/tmp/kilo/treasure-firefox-{full,piece}-{el,en}-{normal,debug}.png`.
- Overprint: `/tmp/kilo/treasure-chromium-overlap.png`, `/tmp/kilo/treasure-firefox-overlap-normal.png` (also debug variants).

## Reproducible bugs — 3 (no fixes)

1. **[index.html:3866] Dig-advanced days permanently skip upkeep -> elapsed dig days should eventually receive the normal daily settlement promised by the plan.**
   Reproduction: New Game; reach an eligible coastal landing, dig it, then repeatedly press R there after it is dug (or use a wrong shore). Each R costs half a day. The isolated diagnostic marks the site already dug to remove rewards/ambush randomness: four R-equivalent dig calls advance day 1 to day 3 while gold stays 200 and food stays 60. Trigger the next normal sailing rollover: day 4 has gold 196 / food 57, only one day's upkeep. The two dig days are never caught up. Root cause: `spendHalfDay` consumes the rollover and increments `day` without recording deferred daily work; the unchanged sailing settlement (`8931–8962`) only handles its own future progress rollover. Confirmed in both browser suites; extended Chromium snapshots above show the missing catch-up. This is not merely the intended “do not deduct immediately” behavior.

2. **[index.html:12367] Seller text and tavern error overprint at (28,129) -> the offer and action feedback should remain separately readable.**
   Reproduction: Enter Milo's tavern while a seller is present; have less gold than the offer price; select BUY MAP. The Greek/English insufficient-gold error is drawn directly on top of the offer. The diagnostic uses a 90-gold offer and zero gold after entering the real tavern. Native canvas tracing records the seller and `ERR_NO_GOLD` both at `x:28,y:129`; the second draw is at line 12370. Both real-browser screenshots visibly show overprinting. The same shared message slot can also collide with unrelated tavern feedback while an offer persists.

3. **[index.html:3990] An open seller sentence stays in the previous language after L -> current treasure UI text should follow the language toggle.**
   Reproduction: With a Greek Milo seller offer visible, press L without leaving the tavern. `state.lang` and buttons become English, but the offer remains “Μια σκιώδης φιγούρα … 90 δουκάτα.” instead of “A shady figure sells a treasure chart: 90 gold.” Confirmed in both browsers and URL modes. Root cause: `tavernOfferMsg` stores an already translated string on event creation, while `toggleLanguage` (`7125–7132`) does not rebuild it. The gift and relic-sale strings use the same stored-text path; only the seller case is claimed as directly reproduced.

No product code, repository tests, plans, generated data, or save version was changed. This document records findings only.
