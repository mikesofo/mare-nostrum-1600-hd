# Report: F-20261129-treasure-maps - T4/5

Status: DONE_WITH_NOTES
Card: Subtask 4/5 - Digging with R, rewards and shore risk
Files touched: `index.html`, `ai/reports/F-20261129-treasure-maps-T4.md` (this report)

## What changed

- Input (`index.html:8010`): immediately after the `if (state.paused) return;` guard, `KeyR`
  (also Latin/Greek `r`/`ρ`) with `!e.repeat` on `MAP` calls `attemptShoreDig()` and returns.
  No other key is matched or consumed: A/D/W/S, Enter, E, C, V, J, P, Escape and the debug
  keys keep their existing handlers. `R` outside `MAP` falls through untouched.
- `getNearestUndugSite` (`index.html:3817`, from T1) already compares the ship to
  `projectLonLat(site.seaLon, site.seaLat)`, never the land X, skips `state.mapDug`, and
  returns the nearest within the passed radius (default `DIG_SITE_RADIUS_PX`).
- New TREASURE helpers (`index.html:3838-3929`):
  - `showTreasureNotice(msg)`: one transient HUD notice without a STRINGS lookup.
  - `spendHalfDay()`: adds `0.5` to `dayProgress`, rolls it into `day`. It deliberately does
    not settle markets/upkeep or trigger encounters; the normal sailing day tick remains the
    only place that does (per the plan).
  - `findHostilePortNear(x, y, range)`: nearest `isHostilePort` anchor within the range.
  - `claimTreasure(site)`: marks `mapDug[site.id] = state.day`, rolls
    `DIG_GOLD_MIN..DIG_GOLD_MAX`, adds it with `addGoldFloat`, rolls `DIG_RELIC_CHANCE`
    (`DIG_RELIC_MIN..MAX` into `state.relics`, or the same value as gold when the relic rack is
    at `TREASURE_RELIC_MAX`), rolls `DIG_CLUE_CHANCE` and calls
    `grantTreasureMap({fakeChance:0, source:"dig"})` when a candidate exists, builds one
    `TREASURE_FOUND` notice plus optional `TREASURE_RELIC_LINE` / `TREASURE_CLUE`, saves and
    beeps.
  - `attemptShoreDig()`: requires `screen === "MAP"`; rejects rivers, `nearPort`, and points
    with neither land within `DIG_LAND_RANGE_PX` nor a site within `DIG_SITE_RADIUS_PX` with
    `TREASURE_NOTHING` and no time spent. Otherwise spends half a day, rolls the hostile-port
    ambush (`DIG_AMBUSH_PORT_PX`, `DIG_AMBUSH_CHANCE`), and on success builds a raider with
    `createAiShip`, forces its faction to the port's faction, opens the normal encounter,
    sets `state.encounterNoticeKey = "TREASURE_AMBUSH"`, leaves the site undug and returns.
    Otherwise it claims the nearest undug site or shows `TREASURE_NOTHING`.
- HUD (`index.html:11080-11106`, `11290`): `drawHudDigPrompt()` draws a small
  `TREASURE_DIG_PROMPT` panel at x236/y176 (80x14) only on `MAP`, when not paused, not near a
  port, and when `findLandNear(...,30)` or `getNearestUndugSite(...,20)` is true. It shows only
  the generic label, never a site marker or id. `fitHudHintFont` shrinks the controls hint to
  `314 - 2*padX` px, with a 4.2 px floor when the base font is already that large (it never
  enlarges the text).
- `CONTROLS_HINT` now ends with `T:ΧΑΡΤΕΣ R:ΑΝΑΣΚΑΦΗ` (`index.html:556`) and
  `T:MAPS R:DIG` (`index.html:936`); `D` is unchanged for steering and duels.
- TOC TREASURE entry now lists `attemptShoreDig` and `claimTreasure`.
- No new CONFIG or STRINGS keys were needed: all T4 tuning and text already exist from T1.
  No new colour literals, libraries or data-block edits.

## Acceptance criteria

| Criterion | Result | Evidence |
|---|---|---|
| `R` on `MAP`, `!e.repeat`, calls `attemptShoreDig()` after the paused guard | PASS | `index.html:8010`; harness `R on MAP digs and claims gold`, `held R does not dig`, `R outside MAP does not dig` |
| Other keys are not consumed | PASS | Diff only adds a `KeyR` branch; harness `D/Enter/E do not dig`; existing handlers untouched |
| `getNearestUndugSite` uses `seaLon/seaLat`, skips dug, nearest within 20 | PASS | `index.html:3817`; T1 `nearest undug site near landing point`, `dug site skipped`; T4 `dug site still marked` |
| Rejects river / port / no-land-no-site with `TREASURE_NOTHING`, no time | PASS | `index.html:3902-3917`; harness `river dig rejected`, `river dig spends no time`, `port dig rejected`, `port dig spends no time`, `wrong shore finds nothing`, `wrong shore spends no time` |
| A real shore/landing spends half a day and rolls into the next day | PASS | `spendHalfDay`; harness `half day spent on claim`, `half-day advance rolls into the day` (0.8 -> day+1, 0.3) |
| Hostile port within 380 px can ambush; raider uses `createAiShip`, forced faction, encounter opens, notice key set, site stays undug | PASS | `index.html:3922-3929`; harness `ambush opens encounter`, `ambush sets notice key`, `ambush site stays undug`, `ambush spends half a day`, `ambush raider exists`, `ambush raider faction forced` |
| No undug site within 20 px -> nothing; otherwise `claimTreasure(site)` | PASS | `index.html:3930-3935`; `second dig finds nothing`, `R on MAP digs and claims gold` |
| `claimTreasure` marks `mapDug`, adds gold in range, rolls relic, overflow pays gold, rolls clue | PASS | `index.html:3870-3899`; harness `dug site marked with day`, `R on MAP digs and claims gold` (60-180), `relic roll stores a relic`, `stored relic uses DIG_RELIC range`, `relic cap overflow pays its value in gold`, `clue grants a chart`, `clued chart is real and from a dig` |
| One concise HUD notice with optional relic/clue lines | PASS | `parts.join("  ")`; harness `claim HUD notice is TREASURE_FOUND`, `relic notice line present`, `clue notice line present`, `overflow notice has no relic line` |
| `mapDug`/relics are saved and survive reload | PASS | `saveGame()` in claim; harness `claim saves dug site`, `claim save reloads`, `reload restores the dug site`, `reload restores the relic` |
| HUD prompt only on MAP, not paused, no nearPort, and shore/site nearby; no site reveal | PASS (logic/draw path) | `drawHudDigPrompt`; harness `HUD prompt shows near a shore/site`, `HUD prompt does not reveal the site`, and the four hidden-condition checks |
| `CONTROLS_HINT` includes T/R and fits the 314 px bar in el and en | PASS (harness metric) / UNVERIFIED (real glyphs) | `fitHudHintFont`; harness `hint fits 314 px in el` (257.8 px), `hint fits 314 px in en` (210.8 px), `hint mentions T and R` in both |
| `D` still steers / parries | PASS | No `KeyD` change in the diff; harness `D/Enter/E do not dig`; T2/T3 regressions pass |
| PALETTE stays exactly 256 colours; no new literals | PASS | Harness `PALETTE has 256 entries/unique`; static scan of the new dig and HUD blocks found no hex/rgb/hsl |
| All player text in STRINGS, tuning in CONFIG, no dependencies | PASS | Only existing `TREASURE_*`/`CONTROLS_HINT` keys and `DIG_*`/`TREASURE_*` CONFIG values are referenced |
| Game parses and New Game works | PASS (headless) | `node --check` SYNTAX_OK; harness `New Game still works (20 sites)` |
| T1/T2/T3 regressions | PASS | T1 31/31, T2 47/47, T3 37/37 |
| Browser rendering / real keyboard / actual font metrics | UNVERIFIED | Harness is Node `vm` with stubbed canvas/DOM; Debug card 6 covers Firefox/Chrome |

## Commands and output

Card VERIFY command:

```
$ python3 - <<'PY'
import re
s=open('index.html').read()
m=re.findall(r'<script>(.*?)</script>', s, re.S)
open('/tmp/mn5e/game.js','w').write(m[-1]); print('script bytes', len(m[-1]))
PY
script bytes 622192

$ node --check /tmp/mn5e/game.js && echo SYNTAX_OK
SYNTAX_OK
```

T4 headless harness (real `index.html` script in Node `vm` with stubbed canvas/DOM/localStorage,
captured `keydown` listener; not a browser), exit code 0:

```
$ node /tmp/mn5e/assert-t4.js
PASS New Game still works (20 sites)
PASS keydown listener captured
PASS R on MAP digs and claims gold
PASS half day spent on claim
PASS dug site marked with day
PASS claim saves dug site
PASS claim HUD notice is TREASURE_FOUND
PASS second dig finds nothing
PASS second dig adds no gold
PASS dug site still marked
PASS half-day advance rolls into the day
PASS found open-sea test point
PASS wrong shore finds nothing
PASS wrong shore spends no time
PASS wrong shore adds no gold
PASS found river test point
PASS river dig rejected
PASS river dig spends no time
PASS river dig adds no gold
PASS port dig rejected
PASS port dig spends no time
PASS port dig adds no gold
PASS fake chart created for the test
PASS fake X finds nothing
PASS fake X marks nothing dug
PASS fake X adds no gold
PASS fake X cannot reach a real site
PASS found site/hostile-port pair for ambush
PASS ambush opens encounter
PASS ambush sets notice key
PASS ambush site stays undug
PASS ambush spends half a day
PASS ambush raider exists
PASS ambush raider faction forced
PASS relic roll stores a relic
PASS stored relic uses DIG_RELIC range
PASS relic notice line present
PASS claim save reloads
PASS reload restores the dug site
PASS reload restores the relic
PASS relic cap overflow keeps the rack full
PASS relic cap overflow pays its value in gold
PASS overflow notice has no relic line
PASS clue grants a chart
PASS clued chart is real and from a dig
PASS clue notice line present
PASS held R does not dig
PASS R outside MAP does not dig
PASS D/Enter/E do not dig
PASS HUD prompt shows near a shore/site
PASS HUD prompt does not reveal the site
PASS HUD prompt hidden near a port
PASS HUD prompt hidden when paused
PASS HUD prompt hidden on open sea
PASS HUD prompt hidden off the map
PASS hint drawn in el
PASS hint fits 314 px in el
PASS hint min font in el
PASS hint mentions T and R in el
PASS hint drawn in en
PASS hint fits 314 px in en
PASS hint min font in en
PASS hint mentions T and R in en
PASS PALETTE has 256 entries
PASS PALETTE has 256 unique colours
RESULT pass 65 fail 0
```

Regression harnesses, all exit code 0:

```
$ node /tmp/mn5e/assert.js > /tmp/mn5e/t1-final.txt 2>&1; echo $?
0
$ tail -1 /tmp/mn5e/t1-final.txt
RESULT pass 31 fail 0

$ node /tmp/mn5e/assert-t2.js > /tmp/mn5e/t2-final.txt 2>&1; echo $?
0
$ tail -1 /tmp/mn5e/t2-final.txt
RESULT pass 47 fail 0

$ node /tmp/mn5e/assert-t3.js > /tmp/mn5e/t3-final.txt 2>&1; echo $?
0
$ tail -1 /tmp/mn5e/t3-final.txt
RESULT pass 37 fail 0
```

Static checks:

```
$ python3 (PALETTE, new symbols, literals)
PALETTE entries 256 unique 256
attemptShoreDig 1
claimTreasure 1
drawHudDigPrompt 1
fitHudHintFont 1
spendHalfDay 1
findHostilePortNear 1
KeyR occurrences 1
TOC attempt True
hint el T True
hint en T True
dig block hex []
dig block rgb/hsl []
hud block hex []
```

`git diff --stat` before commit:

```
 index.html | 162 +++++++++++++++++++++++++++++++++++++++++++++++++++++++++----
 1 file changed, 152 insertions(+), 10 deletions(-)
```

## Deviations / notes

- The card's harness line "wrong shore/fake -> nothing and no time" is split by the card's own
  algorithm: an open-water/wrong shore point with no land within 30 px and no site within 20 px
  spends no time, while a fake chart's X is deliberately on a coast (a decoy at least
  `TREASURE_FAKE_MIN_SITE_PX` from every real site). Digging at that coast therefore takes the
  landing half-day and returns `TREASURE_NOTHING`; the fake can never reach a real site
  (harness `fake X cannot reach a real site`). This keeps the half-day cost from revealing
  which charts are fake.
- `spendHalfDay` only advances `dayProgress`/`day`, as the plan says; markets, upkeep and sea
  encounters are still settled only by the normal sailing day tick.
- The dig prompt is 80x14 at x236/y176 so it clears the compact 314 px controls-hint bar
  (which starts at y~191 at the default `HUD_SCALE` 0.5).
- `fitHudHintFont` starts from the existing HUD sub font and only shrinks when the measured
  text exceeds the bar; the 4.2 px floor applies whenever the base font is at least 4.2 px and
  the helper never enlarges text. At the default `HUD_SCALE` the hint already fits (257.8 px
  el / 210.8 px en under the harness metric), so it is not shrunk.
- `findHostilePortNear` measures to the port's land-side anchor (`p.x/p.y`), the same anchor
  used by the existing "near port" check; either anchor is within a few pixels at the 380 px
  ambush range.
- The ambush raider is created for the encounter but not added to `state.aiShips`; sailing
  away or finishing the battle works because `activateEncounterButton`/`resolveSeaBattle`
  already tolerate a ship that is not in the roaming list (T1/T2 paths unchanged).
- Browser-only checks (real Firefox/Chrome, actual EBG metrics, mouse and keyboard events,
  localStorage round-trip) remain UNVERIFIED; Debug card 6 covers them.
- No amend or rebase was used. No data block was read, grepped inside or edited.
