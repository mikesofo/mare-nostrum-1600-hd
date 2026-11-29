# Step 5D (5/5): debug report-only check

- **Date:** 2026-11-29 UTC.
- **Tested HEAD:** `4afb2a5d493ae6b7e3f30a8f7d2c81012db67b3b` (all four implementation commits landed).
- **Disposition:** **CHANGES_REQUESTED** — **2 reproducible bugs**: coastal patrol destination selection and Greek rumour grammar. No fixes applied.
- **Executed assertions:** **50 PASS / 2 FAIL**, across the two final Chromium suites. Firefox coverage is separately **UNVERIFIED**, not included among executed assertions.
- **Scope:** only this report is a repository deliverable. No game source, tests or other existing repository files changed. FONTS, MAP DATA and TERRAIN DATA were excluded from source inspection.

## Browser and method

- **Tested:** Chromium **158.0.8127.36**, `/usr/bin/chromium`, Linux, headless Python Playwright, 1280×720 viewport. Chromium is not branded Google Chrome; no branded-Chrome run is claimed.
- **URLs:** `file:///home/michails/Projects/mare-nostrum-1600/index.html` and the same URL with `#debug`. Browser contexts were offline, without a server or network assets.
- **Firefox:** installed Mozilla Firefox **161.0**. Both Playwright launch attempts failed before reaching a page: its expected patched `firefox-1572` executable is missing; `/usr/bin/firefox` exits without opening Playwright's Juggler transport. Both Firefox URL variants and their gameplay checks remain **UNVERIFIED**. This is a coverage limitation, not a game bug.
- Live sessions retained the real animation loop and used keyboard navigation for title/new game, sailing, buying/selling, tavern/hiring, log, debug duel, encounter, cannon fire and battle escape. Console-error and uncaught-page-error listeners recorded **zero errors**.
- Controlled cases loaded the same built file in real Chromium, parked requestAnimationFrame **in memory only**, and stepped the existing update/render functions. Runtime fixtures seeded RNG, selected encounters and combat boundaries, captured actual draw calls, and inspected state/localStorage. No HTML or game data was patched on disk.
- The supplemental normal-URL boarding case used sail/rudder input and the real enemy AI, without setting either naval combatant's coordinates/heading or forcing the duel result. It boarded after **5.4 simulated seconds**, then won after **4.64 simulated seconds / 8 attacks**.
- Greek/English map and encounter screenshots, trophy/results, the normal boarding result and the Greek rumour screenshot were inspected. Temporary harnesses, JSON results and screenshots remain under `/tmp/kilo/`, not in the commit.

## Checklist results

Results below refer to **Chromium**. Firefox is UNVERIFIED throughout.

| # | Requested case | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Normal URL and #debug: title, sailing, trade, tavern, battle, duel, log; no console errors | **PASS** | Both live sessions reached MAP from the Greek title; W/W moved the ship and S/S lowered sails. Grain bought/sold 0→1→0; gold 200→182→198. Tavern hiring changed crew 30→35. J opened/closed LOG. Debug F/Enter entered battle, E fired three balls, Escape/Enter returned MAP; Shift+F entered a working bilingual practice duel. Supplemental normal-URL naval combat naturally entered a real boarding duel and returned MAP after victory. Zero console/page errors. |
| 2 | Eight unique captains; home-water patrol; gold pennant/name; bilingual encounter name/tag/bio; normal ships unlabelled | **FAIL — patrol destination branch (B1)** | All eight spawned exactly once, on water, near the configured lon/lat homes, with expected strengthened hulls. All 16 captain/language presentations drew the correct map name and encounter name/tag/bio; sampled screenshots inspected. Canvas instrumentation counted one extra gold-pennant fill for a famous ship and no name/gold fill for an isolated normal ship. A real proximity update opened the famous encounter. Two 1,200-second patrol samples stayed regionally near home (largest normalized position radius **1.57334**), but coast collisions assigned distant ordinary-port waypoints; exact repeat below. The coarse regional-containment assertion passed; the stricter home-waypoint assertion failed. |
| 3 | Tavern rumours name living captains with correct home port; defeated captains excluded | **PASS functional / FAIL Greek text (B2)** | 160 tavern openings per language produced all eight living names, correct nearest-home ports and known-port marking; lists remained capped at two with the price-rumour slot retained. After a real defeat/reload, 400 rumour-helper calls named the seven survivors and never the defeated captain. With all eight defeated, the helper returned null. The displayed Greek Wolf rumour duplicates its article. |
| 4 | Defeat bonus gold, large relations, trophy in J, permanent removal; lose/escape remains alive | **PASS** | Each of eight independent victories paid normal loot plus the exact 280–360 bonus, applied every configured reputation delta, incremented the normal deed, added one trophy and removed the ship. Each victory result and J contained the name. A real boarding-hook win also produced famous rewards. Naval LOSE, ESCAPE and Sail away retained the same living captain, with no defeated flag/trophy and cooldowns 9/7/6. Persistence checks retained removal. |
| 5 | Save/reload/Continue; trophies/defeated list; old v4 position; unchanged version | **PASS** | Actual page reload plus keyboard Continue restored Tunis's trophy/defeated flag and gold 607, leaving seven famous ships. A separate all-eight completion reload restored 8 trophies/8 defeated and zero famous ships. Old-schema **synthetic v4 fixture** (ordinary save with only the two new fields omitted) resumed exactly at **1764.4, 6909.2**, with empty new fields; this is not claimed as an archived historical-save run. Runtime/source SAVE_VERSION remains **4** at index.html:257; blame attributes that value to pre-5D commit `ea4f1f8`. |
| 6 | #debug Shift+B cycle/guard; T2 P behaviour | **PASS** | Nine debug keypresses selected all eight in table order, then Rhodes again, placing the player on water 30–36 world units away and updating the camera. The defeated captain was skipped; all-defeated Shift+B changed nothing. Without #debug, Shift+B preserved position. Debug P teleported from Candia to the next port, index 0→1, without pausing. Normal P toggled pause on/off. |
| 7 | Normal non-famous encounter and battle result unchanged | **PASS** | Normal encounter showed ship type, no famous tag/bio, normal Attack/Sail away controls and no map label. Winning paid ordinary loot only, had no famous result fields/trophy, and replaced the enemy while retaining 18 AI entries. Eighty forced-ocean-encounter calls selected no famous ship and did not relocate any famous ship. Natural normal boarding retained the existing duel-result line and Space continuation. |
| 8 | Existing systems after 5D / boarding / reload | **PASS** | After the naturally won normal boarding duel and reload/Continue: J opened LOG; grain bought 0→1 for 18 gold; tavern hiring changed crew 31→36; sailing speed reached 6.414; a new normal encounter entered BATTLE. The existing pending-promotion ceremony was acknowledged through keyboard navigation before entering the market. |

### Home-port mapping observed in rumours

| Captain id | Runtime nearest home port | English display |
| --- | --- | --- |
| rhodes_reis | rodi | Rodi |
| tunis_renegade | tunis | Tunis |
| malta_knight | malta | Malta |
| uskok_senj | segna | Segna |
| mani_chief | vitylo | Vitylo |
| algiers_reis | algeri | Algiers |
| dunkirk_privateer | dunkerque | Dunkirk |
| ligurian_wolf | savona | Savona |

Names above use the game's generated/nearest-port selection, not assumed hard-coded port ids. Trophy display intentionally caps the visible names at four while showing the 8/8 count, as specified by the plan; that cap is not a bug.

## Reproducible bugs (2 / maximum 10)

### B1 — medium: famous coast avoidance selects an unrelated port

**[index.html:6144–6147] A famous captain hitting the coast receives an ordinary random-port destination (Vuk: Senj → Zea), then sails towards it until another patrol correction occurs -> expected coast avoidance to choose another water waypoint within that captain's home ellipse, retaining its home port.**

- **Failed case:** `C-COAST-FAMOUS-HOME-TARGET`; reproduced twice with identical seed, starting state and real AI updates, without assigning AI position, heading or target.
- **Observed:** after **0.25 simulated seconds**, Vuk was at lon/lat **14.34872048, 44.77220597**, but targetPortId changed from `segna` to `zea`, target **10297.8, 13969.4**. That target is **15.43151 normalized home radii** away, not a Senj patrol point.
- The earlier famous-only destination logic at 6101–6117 does not cover the later shared collision fallback: that fallback calls `pickRandomDestPort` unconditionally. Wider patrol samples also assigned famous targets such as Passau, Christiania and Uleåborg.
- **Impact is bounded in these tests:** the outside-home guard eventually redirects the captain; no permanent global escape is claimed. Nevertheless coastal avoidance breaks the specified home-water destination selection and sends the captain towards unrelated waters between corrections.

Minimal browser-console reproduction after starting a voyage, in an isolated test profile (runtime fixture only):

```js
state.duel = null;
state.muted = true;
const originalRandom = Math.random;
let seed = 12345;
Math.random = () => ((seed = (1664525 * seed + 1013904223) >>> 0) / 4294967296);
try {
  resetNewGame("fencer");
  const ai = state.aiShips.find(s => s.famousId === "uskok_senj");
  console.log(ai.targetPortId); // segna
  for (let i = 0; i < 5; i++) updateAiShips(0.05);
  console.log(ai.targetPortId, ai.targetX, ai.targetY);
  // observed: zea, 10297.8, 13969.4
} finally {
  Math.random = originalRandom;
}
```

### B2 — low: duplicated article in Greek famous rumour

**[index.html:622; substitution at 4653–4655] The tavern displays “Λένε πως ο Ο Λύκος της Λιγουρίας …” with two consecutive articles -> expected one article, e.g. “Λένε πως ο Λύκος της Λιγουρίας …”.**

- **Failed case:** `C-GREEK-NAME-ARTICLE`; also present in the primary suite's actual generated Greek rumour text.
- Open/reopen a Greek tavern until the Wolf rumour appears, or repeatedly call the existing `openTavernScreen()` in an isolated runtime fixture. The seeded supplemental test displayed it on its first opening; screenshot `/tmp/kilo/5d-greek-rumour.png` was inspected.
- Actual line: `Λένε πως ο Ο Λύκος της Λιγουρίας εθεάθη τελευταία φορά ανοιχτά της Σαβόνα.`
- Root cause: the Greek template prepends `ο ` while the captain's unchanged specified name at 1463 already begins `Ο `. English rendering is unaffected. No undisplayed strings are counted as additional bugs.

## Commands and actual results

External diagnostics are not committed tests. Final runs:

```text
python -u /tmp/kilo/famous-5d-check.py > /tmp/kilo/famous-5d-primary-final.log
exit 0
PASS C-NORMAL-CONSOLE []
PASS C-DEBUG-CONSOLE []
PASS C-5D-CONSOLE []
SUMMARY {"PASS": 42, "FAIL": 0, "UNVERIFIED": 0} ERRORS 0

python -u /tmp/kilo/famous-5d-extra.py
exit 1 — two game assertions failed, no harness exception
PASS C-NORMAL-NATURAL-BOARDING ... seconds: 5.4
PASS C-NORMAL-FULL-DUEL ... seconds: 4.64, attacks: 8, outcome: WIN
PASS C-POST-BOARDING-RELOAD-SYSTEMS ... grain: [0,1], crew: [31,36]
FAIL C-COAST-FAMOUS-HOME-TARGET ... port: zea, targetRatio: 15.431514900866228
FAIL C-GREEK-NAME-ARTICLE ... "Λένε πως ο Ο Λύκος της Λιγουρίας ..."
PASS C-GOLD-PENNANT-NORMAL-UNLABELLED ... normal: 0, famous: 1
PASS C-FAMOUS-PROXIMITY-ENCOUNTER ... ligurian_wolf
PASS C-ALL-8-RELOAD-EMPTY-CYCLE ... 8 trophies, 8 defeated, 0 remaining
PASS C-SHIFT-B-SKIPS-DEAD ... seven unique survivors
PASS C-SUPPLEMENTAL-CONSOLE []
SUMMARY {"PASS": 8, "FAIL": 2}
```

Both Firefox commands exited **1** before game execution:

```text
p.firefox.launch(headless=True, timeout=15000)
BrowserType.launch: Executable doesn't exist at
/home/michails/.cache/ms-playwright/firefox-1572/firefox/firefox

p.firefox.launch(executable_path='/usr/bin/firefox', headless=True, timeout=15000)
BrowserType.launch: Failed to launch the browser process.
/usr/bin/firefox ... -juggler-pipe -silent
process did exit: exitCode=0
```

Source/repository checks completed with **exit 0**:

```text
git diff --check a50a560..HEAD -- index.html
git diff --numstat a50a560..HEAD -- index.html
536  16  index.html
git blame -L 257,257 -- index.html
ea4f1f8 ... SAVE_VERSION: 4
```

Initial working tree was clean. Only `docs/FAMOUS-DEBUG.md` is authorized for the report commit; game files remain unchanged. JSON evidence: `/tmp/kilo/famous-5d-results.json` and `/tmp/kilo/famous-5d-extra-results.json`. These temporary paths are local diagnostics, not durable repository artifacts.
