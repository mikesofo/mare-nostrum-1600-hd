# Step 5C (5/5): debug report-only check

- **Role / card:** Debug, F-20261128-duel / T5.
- **Date:** 2026-11-28 UTC. Checks completed around 21:46 UTC.
- **Requested gameplay baseline:** `cc17df3a113d7b2bade96e1cd2084bbb66178bd2` (Step 5C 4/5).
- **Workspace HEAD at final verification:** `82a397724e998bc7ba12853f3f132f464c9e4ae2`. The intervening commit changes Kilo configuration only; `git diff cc17df3..HEAD -- index.html` was empty. Tested gameplay therefore matches the requested baseline.
- **Reviewed scope:** Step 5C changes in `index.html`, `61ce2ed..HEAD`; no game file edited. New report is the sole deliverable; pre-existing untracked `.kilo/` files are excluded.
- **Overall:** **61 PASS / 1 FAIL / 3 UNVERIFIED**, counting named browser assertions/coverage gaps below. **1 reproducible bug.** Health persistence fails at zero; complete Firefox/branded-Chrome sign-off is not available.

## Browser/environment and method

- Actual automated browser: **Chromium 158.0.8127.36**, `/usr/bin/chromium`, Linux, headless Python Playwright, 1280×720 viewport. Branded Google Chrome was not installed/found and is not claimed as tested.
- System **Mozilla Firefox 161.0** exists, but Playwright could not launch it with its Juggler transport. Playwright's patched `firefox-1572` executable is absent. Firefox normal URL and `#debug` are **UNVERIFIED**, not PASS.
- Loaded `file:///home/michails/Projects/mare-nostrum-1600/index.html` and the same URL with `#debug`; browser contexts were explicitly offline. No web server or network assets were needed.
- Live smoke sessions used the normal animation loop, actual keyboard input, separate clean localStorage contexts, console/error listeners and screenshots. Greek/English duel and result screenshots were inspected.
- Controlled cases used **runtime-only** diagnostic wrappers and fixtures in external `/tmp/kilo/` harnesses: parked requestAnimationFrame, stepped the real update/render functions, captured drawn text/sound dispatch, and seeded contact/stamina boundaries. They did not modify HTML or game data on disk. Rail-boundary checks used seven calls to the existing strike resolver; exhaustion checks used combat input plus elapsed simulation.
- Supplemental normal-URL boarding used initialized AI, encounter/Attack UI and sail/rudder key events; neither battle ship's coordinates nor heading was set. Its subsequent fight left AI active and used combat-key events, not forced strikes.
- “Nine combat keys” is interpreted from the implemented control scheme as Q/A/Z + E/D/C + Esc + Enter/Space; all are covered. NumpadEnter was also checked. No W/S/X combat bindings are specified or implemented.

## Checklist results

`C-` identifies the actual Chromium browser. Each row is one counted assertion; compound rows describe the assertions made together. Firefox rows below apply to the **entire** corresponding browser checklist, not merely startup.

### Live normal URL and #debug

| Case | Result | Observed evidence |
| --- | --- | --- |
| `C-NORMAL-TITLE` | **PASS** | Greek title rendered without errors. |
| `C-NORMAL-NEW` | **PASS** | Title → specialty → new voyage reached MAP using Enter. |
| `C-NORMAL-SAIL` | **PASS** | W/W raised sails to 2; ship moved about 6.6 world units in one real second; S/S lowered sails. |
| `C-NORMAL-TRADE` | **PASS** | Port/market navigation by keyboard: grain 0→1→0, gold 200→182→198. |
| `C-NORMAL-TAVERN` | **PASS** | Two rumours; hiring changed crew 30→35 and gold 198→98. |
| `C-NORMAL-LOG` | **PASS** | J opened LOG and J returned to MAP. |
| `C-NORMAL-SHIFT-F` | **PASS** | Shift+F left MAP unchanged without #debug. |
| `C-NORMAL-PLAIN-F` | **PASS** | Plain F remained inactive without #debug, preserving the existing debug-only encounter shortcut. |
| `C-NORMAL-CONSOLE` | **PASS** | No console.error or uncaught pageerror in this live browser session. |
| `C-DEBUG-TITLE` | **PASS** | Greek title rendered without errors. |
| `C-DEBUG-NEW` | **PASS** | Title → specialty → new voyage reached MAP using Enter. |
| `C-DEBUG-SAIL` | **PASS** | W/W raised sails to 2; ship moved about 6.6 world units in one real second; S/S lowered sails. |
| `C-DEBUG-TRADE` | **PASS** | Port/market navigation by keyboard: grain 0→1→0, gold 200→182→198. |
| `C-DEBUG-TAVERN` | **PASS** | Two rumours; hiring changed crew 30→35 and gold 198→98. |
| `C-DEBUG-LOG` | **PASS** | J opened LOG and J returned to MAP. |
| `C-DEBUG-SHIFT-F` | **PASS** | Shift+F opened DUEL under #debug. |
| `C-DEBUG-LANGUAGE` | **PASS** | L changed the rendered duel title Greek→English; L restored Greek. Both screenshots inspected. |
| `C-DEBUG-LIVE-AI` | **PASS** | Unmodified real-time practice ran 3.67 s: enemy hit, advantage -0.15, player stamina 95.75; no console errors. |
| `C-DEBUG-PLAIN-F` | **PASS** | Plain F still opened ENCOUNTER under #debug. |
| `C-DEBUG-BATTLE` | **PASS** | Plain F/Enter reached BATTLE; E fired three cannonballs and set reload 2.4; Q, W and held A remained usable. |
| `C-DEBUG-BATTLE-CONTINUE` | **PASS** | Esc escaped the naval battle; Enter on result returned MAP. |
| `C-DEBUG-CONSOLE` | **PASS** | No console.error or uncaught pageerror in this live browser session. |

### Controlled combat, boarding and persistence

| Case | Result | Observed evidence |
| --- | --- | --- |
| `C-COMBAT-SIX-KEYS` | **PASS** | Q/A/Z produced attack heights 0/1/2; E/D/C produced parry heights 0/1/2. Attack cost 4; parry cost 2. |
| `C-COMBAT-WINDUP-RECOVERY` | **PASS** | Timed thrust landed: enemy 87 stamina, advantage +0.15. Mid-attack input ignored; Z accepted after recovery. |
| `C-COMBAT-PARRIES` | **PASS** | Matching mid parry: player 96, enemy 91, advantage 0, one spark. Wrong/missed/expired parries: player 85/87/85, advantage -0.15. |
| `C-RESULT-PLAYER-RAIL` | **PASS** | Practice victory by rail: DONE, expected wound (3/14), bilingual result reason/stamina/health/skill/age/crew text rendered; no loot/deed change. |
| `C-DISMISS-PLAYER-RAIL` | **PASS** | Enter dismissed that completed result to MAP, duel=null. |
| `C-RESULT-PLAYER-EXHAUSTED` | **PASS** | Practice victory by stamina exhaustion: DONE, expected wound (3/14), bilingual result reason/stamina/health/skill/age/crew text rendered; no loot/deed change. |
| `C-DISMISS-PLAYER-EXHAUSTED` | **PASS** | Space dismissed that completed result to MAP, duel=null. |
| `C-RESULT-ENEMY-RAIL` | **PASS** | Practice defeat by rail: DONE, expected wound (3/14), bilingual result reason/stamina/health/skill/age/crew text rendered; no loot/deed change. |
| `C-DISMISS-ENEMY-RAIL` | **PASS** | Enter dismissed that completed result to MAP, duel=null. |
| `C-RESULT-ENEMY-EXHAUSTED` | **PASS** | Practice defeat by stamina exhaustion: DONE, expected wound (3/14), bilingual result reason/stamina/health/skill/age/crew text rendered; no loot/deed change. |
| `C-DISMISS-ENEMY-EXHAUSTED` | **PASS** | Space dismissed that completed result to MAP, duel=null. |
| `C-PRACTICE-ESC` | **PASS** | Esc during practice returned to MAP without changing health or ship position. Real Esc forfeit checked separately. |
| `C-SKILL-HEALTH-AGE` | **PASS** | Merchant/fencer windup 0.200/0.154 s; health 50 gave stamina 78; age 40 gave stamina 80. |
| `C-BOARD-WIN-ONCE` | **PASS** | Contact fixture entered one non-practice DUEL, set boardingStarted, retained the same duel and froze naval ship state over one simulated second. |
| `C-BOARD-WIN-RESOLVE` | **PASS** | Win: gold 1000→1084, oil +12, crew 30→34, health 100→97; enemy replaced, deed +1, result.duel=WON. |
| `C-BOARD-WIN-CONTINUE` | **PASS** | Enter then 0.5 s simulation returned/stayed MAP, duel=null, battle=null; no second boarding. |
| `C-BOARD-LOSE-ONCE` | **PASS** | Contact fixture entered one non-practice DUEL, set boardingStarted, retained the same duel and froze naval ship state over one simulated second. |
| `C-BOARD-LOSE-RESOLVE` | **PASS** | Exhaustion loss: gold 1000→650, grain 20→12, crew 30→21, health 100→86, hull 100→22; enemy retained with cooldown 9; result.duel=LOST. |
| `C-BOARD-LOSE-CONTINUE` | **PASS** | Enter then 0.5 s simulation returned/stayed MAP, duel=null, battle=null; no second boarding. |
| `C-BOARD-FORFEIT-ONCE` | **PASS** | Contact fixture entered one non-practice DUEL, set boardingStarted, retained the same duel and froze naval ship state over one simulated second. |
| `C-BOARD-FORFEIT-RESOLVE` | **PASS** | Esc forfeit: gold 1000→650, grain 20→12, crew 30→21, health 100→86, hull 100→22; enemy retained with cooldown 9; result.duel=LOST. |
| `C-BOARD-FORFEIT-CONTINUE` | **PASS** | Enter then 0.5 s simulation returned/stayed MAP, duel=null, battle=null; no second boarding. |
| `C-BOARD-LOWHULL-ONCE` | **PASS** | Contact fixture entered one non-practice DUEL, set boardingStarted, retained the same duel and froze naval ship state over one simulated second. |
| `C-BOARD-LOWHULL-RESOLVE` | **PASS** | Defensive low-hull fixture: forfeit with hull set to 5 after contact retained 5 (never repaired upward); ordinary loss shares/wound applied. |
| `C-BOARD-LOWHULL-CONTINUE` | **PASS** | Enter then 0.5 s simulation returned/stayed MAP, duel=null, battle=null; no second boarding. |
| `C-SAVE-FORMAT` | **PASS** | Runtime save contained version 4 and no duel, battle, or screen field. SAVE_VERSION remains unchanged at index.html:256. |
| `C-SAVE-RELOAD-CONTINUE` | **PASS** | Save at health 97; reload and keyboard Continue restored the entire captain object unchanged, MAP, duel=null. |
| `C-SAVE-ACTIVE-TRANSIENT` | **PASS** | Save hook called during unfinished real boarding; reload and Continue returned MAP with duel=null and battle=null. |
| `C-POST-DUEL-LOOPS` | **PASS** | After boarding and reload: log opened; grain bought; tavern opened/hire action accepted; sailing speed >0; encounter entered BATTLE. |
| `C-SAVE-ZERO-HEALTH` | **FAIL** | Eight losses gave health 86,72,58,44,30,16,2,0. Save stored 0; reload/Continue restored 100. Bug B1. |
| `C-CONTROLLED-CONSOLE` | **PASS** | No console.error or uncaught pageerror across controlled combat/save cases. |

### Supplemental natural boarding and edge cases

| Case | Result | Observed evidence |
| --- | --- | --- |
| `C-NORMAL-NATURAL-BOARDING` | **PASS** | Normal URL: encounter/Attack, sail/rudder controls only, no ship-position or heading writes. Initial separation ~116.5; DUEL after 5.4 simulated seconds at distance 8.582 (<8.75). |
| `C-NORMAL-LIVE-AI-REAL-FINISH` | **PASS** | Real enemy AI active, combat-key events only: eight attacks, win after 5.54 simulated seconds; gold +32, wine +6, crew +1, health 97; BATTLE_RESULT. |
| `C-NORMAL-REAL-SPACE-CONTINUE` | **PASS** | Space on the real boarding result returned MAP and cleared duel/battle. |
| `C-REAL-RAIL-PLAYER-ONCE` | **PASS** | Real rail victory resolved once; health 97, damaged hull 47 retained; duplicate finish call changed no reward or wound. |
| `C-REAL-RAIL-ENEMY-ONCE` | **PASS** | Real rail defeat resolved once; health 86, hull capped from 47 to 22; duplicate finish call changed no loss or wound. |
| `C-CREW-ADVANTAGE` | **PASS** | Player/enemy crew 30/30, 60/20, 60/1 gave enemy max stamina 100,87,66. |
| `C-SOUND-SPARKS-FLASH` | **PASS** | Runtime wrapper observed duelClash then duelHit, one spark and enemy hit flash 0.32. Sound dispatch verified, not human audio listening. |
| `C-NUMPAD-ENTER` | **PASS** | NumpadEnter dismissed the completed practice result to MAP. |
| `C-EXTRA-CONSOLE` | **PASS** | No console.error or uncaught pageerror across supplemental cases. |

### Browser coverage gaps

| Case | Result | Observed evidence |
| --- | --- | --- |
| `FIREFOX-NORMAL` | **UNVERIFIED** | System Firefox 161.0 could not launch through Playwright; patched binary absent. All normal-URL browser checklist cases remain unverified. |
| `FIREFOX-DEBUG` | **UNVERIFIED** | No Firefox browser session. All #debug input/combat/boarding/save/regression cases remain unverified; source review only. |
| `GOOGLE-CHROME` | **UNVERIFIED** | No branded Google Chrome executable found. Chromium was tested instead; no claim of a Google Chrome run. |

Firefox code review covered standard keyboard dispatch (`index.html:5258–5315`, `5628–5648`), transient state and save/load (`2184–2242`, `2245–2277`, `2834–2836`), duel/combat/boarding (`3346–3649`, `5937–5944`), and render dispatch (`10853–10862`). This is not a substitute for Firefox execution.

## Reproducible bugs (1 / maximum 10)

### B1 — medium: saved zero captain health is restored as full health

**[index.html:2276] Saved captain health `0` becomes `100` on reload/Continue → expected the saved `0` to survive, just as nonzero health does.**

- **Case:** `C-SAVE-ZERO-HEALTH`; independently reproduced by the supplemental harness.
- **Observed twice:** successive losses produced health `[86,72,58,44,30,16,2,0]`; `readSave().captain.health === 0`; after load the live captain had `health === 100`. The primary run used actual reload and keyboard Continue. The independent run used practice losses and `loadGame()` without any direct captain-health assignment.
- **Root cause confirmed by source:** `Number(cd.health) || CONFIG.CAPTAIN_START_HEALTH` treats valid zero as absent. Duel wounds legitimately clamp to zero at `index.html:3521–3525`.
- **Provenance:** the faulty loader predates Step 5C (`git blame` attributes line 2276 to `9ffb58c`, 2026-11-24). Step 5C's new wounds expose this persistence boundary; this report does not claim the loader was introduced in 5C.
- **Impact:** reload silently removes all accumulated wounds at zero health, violating the requested health-save acceptance criterion.

Minimal browser-console reproduction, after starting a new voyage (test fixture invokes existing combat functions; no source edit):

```js
resetNewGame("fencer");
for (let loss = 0; loss < 8; loss++) {
  startDuel();
  for (let hit = 0; hit < 7; hit++) resolveDuelStrike("ENEMY", 1);
  handleDuelKey("Enter");
}
saveGame();
console.log(readSave().captain.health); // observed: 0
// Reload the page, select Continue with ArrowDown + Enter.
console.log(state.captain.health);     // observed: 100; expected: 0
```

The primary real-boarding reproduction reset only fixture hull/crew between eight forfeits so the next boarding could start; it did not assign captain health. No fix was applied.

## Commands and actual results

External harnesses and JSON/screenshot evidence are temporary diagnostics under `/tmp/kilo/`, **not committed deliverables**. Commands below were run from the project directory; their exit outcomes are recorded rather than inferred.

### Browser discovery

```text
chromium --version
Chromium 158.0.8127.36 Arch Linux
firefox --version
Mozilla Firefox 161.0
```

These version commands completed successfully (exit 0); executable discovery returned `/usr/bin/chromium` and `/usr/bin/firefox`, no `google-chrome` path. Python import detection found `playwright=True`, `selenium=False`.

### Firefox launch attempts

```sh
python -u -c "from playwright.sync_api import sync_playwright; p=sync_playwright().start(); b=p.firefox.launch(headless=True,timeout=15000); print(b.version); b.close(); p.stop()"
```

Exit **1**. Actual diagnostic:

```text
BrowserType.launch: Executable doesn't exist at /home/michails/.cache/ms-playwright/firefox-1572/firefox/firefox
```

System-Firefox attempt (also exit **1**):

```sh
python -u -c "from playwright.sync_api import sync_playwright; p=sync_playwright().start(); print('firefox_expected_executable',p.firefox.executable_path); b=p.firefox.launch(executable_path='/usr/bin/firefox',headless=True,timeout=15000); page=b.new_page(); page.goto('file:///home/michails/Projects/mare-nostrum-1600/index.html',timeout=30000); print('FIREFOX',b.version,page.title()); b.close(); p.stop()"
```

```text
BrowserType.launch: Failed to launch the browser process.
/usr/bin/firefox -no-remote -headless ... -juggler-pipe -silent
*** You are running in headless mode.
<process did exit: exitCode=0, signal=null>
```

No page was reached by either attempt. These are environment/automation gaps, not game defects.

### Primary regression harness

```sh
python -u /tmp/kilo/duel-debug-t5.py
```

Exit **1**, because B1 is a genuine failed assertion; no harness exception occurred. Selected output:

```text
BROWSER 158.0.8127.36
PASS C-COMBAT-SIX-KEYS ...
PASS C-COMBAT-PARRIES ...
PASS C-BOARD-WIN-RESOLVE ...
PASS C-BOARD-LOSE-RESOLVE ...
PASS C-BOARD-FORFEIT-RESOLVE ...
PASS C-BOARD-LOWHULL-RESOLVE ...
PASS C-SAVE-RELOAD-CONTINUE ... health: 97 ...
PASS C-SAVE-ACTIVE-TRANSIENT {"screen":"MAP","duel":null,"battle":null}
FAIL C-SAVE-ZERO-HEALTH {"successiveLossHealth":[86,72,58,44,30,16,2,0],"savedHealth":0,"loadedHealth":100}
PASS C-CONTROLLED-CONSOLE []
SUMMARY {"PASS":52,"FAIL":1,"UNVERIFIED":3} ERRORS 0
```

### Supplemental harness

```sh
python -u /tmp/kilo/duel-debug-t5-extra.py
```

Exit **0**. Selected output:

```text
PASS C-NORMAL-NATURAL-BOARDING ... seconds: 5.4, minDist: 8.581669294744326, screen: DUEL ...
PASS C-NORMAL-LIVE-AI-REAL-FINISH ... attacks: 8, screen: BATTLE_RESULT, duel: WON, health: 97 ...
PASS C-REAL-RAIL-PLAYER-ONCE ... hull: 47 ...
PASS C-REAL-RAIL-ENEMY-ONCE ... hull: 22 ...
PASS C-CREW-ADVANTAGE ... max: 100 ... max: 87 ... max: 66 ...
PASS C-SOUND-SPARKS-FLASH {"sounds":["duelClash","duelHit"],"sparks":1,"enemyFlash":0.32}
REPRO-ZERO-HEALTH {"wounds":[86,72,58,44,30,16,2,0],"saved":0,"loaded":100}
PASS C-EXTRA-CONSOLE []
SUMMARY {"PASS":9,"FAIL":0}
```

The `REPRO-ZERO-HEALTH` diagnostic confirms the already-counted B1; it is not counted as a second failure/bug.

Temporary evidence: `duel-debug-t5-results.json`, `duel-debug-t5-extra-results.json`, and screenshots `t5-duel-el.png`, `t5-duel-en.png`, `t5-practice-result.png`, `t5-boarding-{win,lose,forfeit,lowhull}.png`, `t5-natural-boarding-result.png` under `/tmp/kilo/`.

### Source provenance and report-only verification

```sh
git blame -L 2274,2277 -- index.html
git blame -L 252,258 -- index.html
git diff --exit-code 61ce2ed..HEAD -G 'SAVE_VERSION:' -- index.html
git diff --exit-code HEAD -- index.html
git diff --stat cc17df3..HEAD -- index.html
```

All completed with exit **0**. Blame showed the health fallback at `2276` originated in `9ffb58c`; `SAVE_VERSION: 4` at `256` originated in `ea4f1f8`. Both diff checks and the baseline-to-HEAD game diff produced no changes. Game code and generated data blocks were not edited.

**Disposition:** report complete; one save/load issue needs a later Code decision/fix. Firefox and branded Google Chrome coverage remains explicitly UNVERIFIED.
