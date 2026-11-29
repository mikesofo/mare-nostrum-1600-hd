# Step 5F — Final independent debug report

## Summary

- **Decision: CHANGES_REQUESTED — 2 MUST_FIX, 1 MINOR.** Report-only; no game, test,
  embedded-data or plan files changed.
- Tested the actual offline `file://` game in Chromium **158.0.8127.36** and native Firefox
  **161.0**, both normally and with `#debug`, at 1280×720. All four sessions had zero
  game console/page errors and no HTTP dependencies.
- All **47 nation/home combinations** reached MAP using real mouse/keyboard input in each
  session (188 UI starts). A separate 47-case state/collision/docking sweep also ran in
  each session. Constantinople is the only hull-clearance failure.
- Full evidence and acceptance matrix: `ai/reviews/F-20261129-nations-5f-D1.md`.

## Bugs (3 total)

### B1 — MUST_FIX — Pirate disgrace demotes fame rank and reissues its cash reward

**Location:** `index.html:5417` (`applyAttackRelations`), `index.html:3597`
(`addDisgrace`), `index.html:3726` (pirate promotion reward branch).

**Steps:**
1. Start Maniots, attain fame 40, then enter the home harbour to obtain rank index 1.
   The browser fixture seeds only fame to reach this setup; the real promotion code runs.
2. Attack one French, one English and one Dutch neutral merchant, escaping each fight.
   These factions start at reputation 0; no reputation overrides are needed.
3. Return to the home harbour without earning further fame.

**Expected:** Pirate promotion remains fame-based; attacking neutral shipping does not
apply a crown's disgrace/rank-demotion path. The same promotion reward is not paid again.

**Actual:** Each attack gives own-faction reputation −12 and adds disgrace. After three,
rank falls **1 → 0** with fame still **40**. Home entry restores **0 → 1** and pays
**400 gold again** (**600 → 1000**). The full matrix reproduced the same defect for
Maniots, Uskoks and Barbary. A supplemental probe used their natural diplomacy: Barbary
attacked Ottoman merchants at reputation 20 then 6, and a Maniot merchant at 0, with the
same result. This is an exploitable reward/re-promotion path, not a visual-only mismatch.

**Cause / handoff:** `applyAttackRelations` unconditionally calls `addDisgrace` for neutral
attacks, which demotes pirate ranks too; the home-port fame promotion branch subsequently rewards
those same ranks again. Keep pirate attack handling out of crown disgrace/demotion while
preserving appropriate victim-faction relations; add a no-duplicate-reward regression.
No fix was applied in this review.

### B2 — MUST_FIX — Pirate-friendly Dulcigno and Segna can refuse pirate entry

**Location:** `index.html:7304` (`openPortScreen`), versus the friendly-port exception at
`index.html:4039` (`isHostilePort`) and `index.html:2597` (`isPirateFriendlyPort`).

**Steps:**
1. Start Uskoks at Segna. Ottoman reputation starts at −40.
2. Attack two Ottoman ships and escape; reputation becomes **−64**.
3. Enter Dulcigno, which is explicitly pirate-friendly.

**Expected:** Pirate clans can enter their pirate-friendly havens; entry agrees with
`isHostilePort(port) === false`.

**Actual:** The port is classified friendly, but `openPortScreen` returns false and shows
`PORT_REFUSED` because −64 is below the −60 refusal threshold. A boundary fixture with
reputation −100 reproduced refusal for **all three pirate nations × both ports** in
both browsers, normal and debug.

**Cause / handoff:** The entry gate exempts hideouts only and ignores the existing
pirate-friendly-port exception. Reuse the same pirate-friendly access rule at the entry
gate without exempting crown players. No fix was applied.

### B3 — MINOR — Ottoman/Constantinople starts with its hull intersecting land

**Location:** `index.html:7997` (`resetNewGame` copies the home anchor),
`index.html:8053` (unconditional north-facing heading).

**Steps:** Start Ottoman → Constantinople → any specialty; raise sails without steering.

**Expected:** Every home starts with a collision-clear hull and can depart on its initial
heading.

**Actual:** At **(11620.6, 12745.6)**, heading **−π/2**, the centre is water but
`isHullOnLand(...)` and `isHullBlockedForPlayer(...)` are true. A controlled five-second
real-simulation probe (AI removed only from test state to avoid incidental encounters)
moved **0** and raised the land warning. Steering right for five seconds allowed movement
(about 9–14 world units in the final four runs), so this is **not a permanent soft lock**.
The other 46 home starts were collision-clear and all 47 could dock.

**Cause / handoff:** New-game placement trusts the harbour coordinate and a fixed heading
without validating the resulting hull. Choose/validate a safe initial heading or nearby
position in normal game logic; do not edit generated map data in place.

## What passed

- Exact 16-nation order, all 47 configured homes, intended starting ship, home/initial
  relations, year 1600, rank/fame zero, Genoa 300 gold versus 200 for others; fresh default
  is Greek, Venice/Candia. Keyboard and mouse selection, specialty flow, Esc navigation
  and L language toggle work.
- An independently constructed **version-4-shaped save fixture** migrated to Venice/Candia
  while preserving ship position, day, gold and Venetian reputation. Version 5 preserved
  nation, home, rank, fame and minimap zoom, including a real document reload and Continue.
  No archived historical version-4 save was available; the fixture is not presented as one.
- `PALETTE.length === 256`; no game errors on title, new game, normal port, hideout,
  promotion, chart/minimap or save/load paths.
- All nine hideouts start unknown. Runtime canvas probes show an unknown hideout absent
  and a known one present at every minimap zoom and on the chart. Real rumour generation
  and proximity sighting reveal hideouts; Mamora is inactive/invisible/undockable in 1600
  and active/visible/dockable in 1604.
- Four hideout actions work through the actual keyboard menu: discounted fence buying
  and selling; +5 crew/−15 gold/−8 morale recruiting; repairs capped at 60% with no repeat
  charge at the cap; and rumours without normal tavern hiring. No governor, shipyard or
  normal-market port action. Crown visit costs own reputation five; pirate visits do not.
- All five rank titles for Venice, England, Ottoman and Maniots match in Greek/English.
  Debug Shift+P stages and accepts the correct top title for all eight nation/language
  cases. Normal mode does not enable it. Pirate fame promotion itself works and grants
  no usable letter of marque; B1 concerns later attack/demotion/reward handling.
- Dutch buying ×0.90; Ottoman crew ×1.20; Spain hull ×1.15 without repeated-reset
  stacking; Denmark toll hook 50→0; Tuscany/no Livorno tax for **all 16 nations**;
  Barbary famous reward 100→125 and actual battle gold loot 80→100. Denmark collection
  itself remains the expressly deferred Step 7 system, not something this review verified.
- Shift+O changes nation only on a `#debug` TITLE (repeat ignored; 16 cycles wrap), not on
  NATION or MAP; Shift+U still grants a fake chart in debug and is disabled normally.
- Minimap keys/numpad/wheel, hidden-map and pointer-location gates, chart-scale separation,
  known-only non-overlapping port dots at all levels, and no treasure markers. Separate,
  frame-paced warm-cache runs measured **120 frames × 4 levels × 4 sessions**, all below
  **2 ms** (maximum Chromium 0.70 ms, Firefox 1.24 ms). Unpaced burst probes had outliers;
  those are recorded separately in the review rather than called frame measurements.
- Refreshed and visually inspected **`/tmp/kilo/newgame.png`** and
  **`/tmp/kilo/hideout.png`**, both real 1280×720 PNGs. Additional Firefox and bilingual
  promotion captures are retained under `/tmp/kilo/5f-d1-*.png`.

## History / audit note (not a game bug)

`git log --oneline -10` was actually run. It does **not** contain coverage of all numbered
steps 1–7: the current Step 1 implementation is 12th (`944a692`), because split/retry and
ledger commits occupy the window. `git log --oneline -12` does contain all numbered steps.
The requested report-only commit will move older entries farther out of the ten-entry
window. No history rewriting was attempted. The worktree product file remains unchanged.
