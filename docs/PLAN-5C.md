# PLAN: Step 5C - Duels when boarding

Source: `docs/STEP5.md` part 5C. Rules: `AGENTS.md`. One file (`index.html`), offline, no libraries,
all text in `STRINGS.el` / `STRINGS.en`, all tuning numbers in `CONFIG`, old-book UI style,
palette only. Never read or edit the FONTS, MAP DATA or TERRAIN DATA blocks. No server.
Each subtask below is one Code session and ends playable with the stated commit.

## Code facts used by this plan (line numbers at commit 61ce2ed)

- TOC: `index.html:91-105`; CONFIG: `111`; STRINGS: `369`; AUDIO: `1856`; BATTLE: `3009`;
  state: `2611`; keydown: `4819`; debug keys: `5183`; updateSimulation: `5523`;
  boarding contact check: `5490-5496`; UI drawing helpers: `7300+`; drawBattleScreen: `9298`;
  drawBattleResultModal: `9487`; isModalScreen: `9635`; render: `9746`; main loop: `9840`.
- `state.screen` is a plain string; `render()` has a full-screen branch for `BATTLE`
  (`9810`), a full-screen branch for `TITLE/SPECIALTY` (`9747`), and modal branches for
  `PORT/MARKET/TAVERN/ENCOUNTER/BATTLE_RESULT/LOG/PROMOTION/MENU` (`isModalScreen`, `9635`).
- Logical drawing area is 320x200 (`VIEW`, `5778`), scaled 3.6x to 1280x720.
- Existing sound effects are switches in `playArcadeSound` (`1976-2038`); helpers
  `playToneSequence`, `playSoftNoiseBurst`, `playBeep` already exist.
- Captain helpers: `getCaptainSkill` (`2360`), `getCaptainSkillFactor` (`2366`).
  Captain health/age are already saved and loaded (`saveGame` 2093-2099, `loadGame` 2166-2167),
  so no `SAVE_VERSION` bump is needed for a transient duel.
- Existing battle boarding is an instant strength roll at `5490-5496`
  (`resolveSeaBattle(pBoard >= eBoard ? "WIN" : "LOSE")`); this is what 5C replaces with a duel.
- Debug `KeyF` (no Shift) currently opens `openEncounterScreen(state.aiShips[0])` (`5197-5201`).

## Decisions (fixed for this plan)

- The duel is a full-screen `DUEL` scene (not a modal), drawn like `drawBattleScreen`, so it
  needs no modal background cache.
- Boarding trigger: the old instant roll on ship contact is replaced. Bringing the ships
  alongside (contact) is the player's choice to board; there is no extra prompt. Cannon
  victory/loss conditions at `5476-5488` stay unchanged.
- Keys in `DUEL` (one screen, so Q/E/D reuse is safe): Q/A/Z attack high/middle/low,
  E/D/C parry high/middle/low, Escape forfeits (loss in a real boarding duel; plain exit in
  the debug practice duel), Enter/Space dismisses the result banner.
- Attack/parry heights are numbered 0 high, 1 middle, 2 low. Correct parry = clash, no damage,
  small pushback. Wrong or missed parry = hit, stamina loss, pushback toward the rail.
- One `advantage` value in -1..+1 models the rail: positive pushes the enemy toward the enemy
  rail, negative pushes the player. `|advantage| >= 1` = pushed overboard. Stamina 0 = exhausted.
- Duel state lives in `state.duel` and is transient (never saved, not in `getModalBgKey`).
- Debug practice duel (Shift+F under `#debug`) applies the same wounds as a real loss/win but
  gives no gold, cargo, deeds or crew, and returns to `MAP` instead of a battle result.
- All new text is added in both languages next to the existing battle strings
  (Greek ~`479-483`, English ~`799-803`), with Greek as the default.

## Subtask 1/5 - Duel screen and debug entry

Goal: a `DUEL` screen exists and is reachable only with `#debug` via Shift+F, showing the
ship deck, the two captains, stamina placeholders and the control hint. No combat yet.

Touch:
- `CONFIG` after the battle block (~`358`): add a marked `// Duel (Step 5C)` block with screen
  layout numbers used by the drawing (deck line, rail insets, fencer home x, bar rects).
- `state` (~`2725`): add `duel: null`.
- New `// === SECTION: DUEL ===` after `escapeSeaBattle` (~`3210`) with
  `startDuel()` (debug practice setup), `exitDuel()`, `updateDuelSimulation()` (idle timers
  only for now), and `drawDuelScreen` next to `drawBattleScreen` (~`9298`).
- `window keydown`: add a `state.screen === "DUEL"` branch after the F2 debug-overlay block
  (~`4870`) and before the pause/title branches; in subtask 1 it only handles Escape.
- Debug block (~`5183`): make `KeyF` + Shift start the practice duel; keep plain `KeyF`
  opening the first encounter exactly as now.
- `updateSimulation` (~`5523`): route `DUEL` to `updateDuelSimulation(dt)` and return
  (do not run sea or battle simulation).
- `render()` (~`9810`): add a full-screen `DUEL` branch like the `BATTLE` branch.
- `isModalScreen` (~`9635`): do not add `DUEL`.
- TOC (~`98`/`103`): add the DUEL functions to the BATTLE/UI lines or a new DUEL line.
- STRINGS el/en: `DUEL_TITLE`, `DUEL_PLAYER`, `DUEL_ENEMY`, `DUEL_STAMINA`,
  `DUEL_HINT` (controls line), `DUEL_PRACTICE`.
- Draw with `PALETTE`/`CPC` only: plank deck, mast/sail and rail, two chunky outlined fencers
  in faction colours, two parchment stamina bars, title and bottom hint strip.

Must not change: the battle simulation and its instant boarding roll; the encounter flow and
plain-F debug behaviour; sea/trade/tavern/save logic; palette, fonts, map/terrain data;
`CONFIG.SAVE_VERSION`; no duel state is saved.

Test: open `index.html#debug`, press Shift+F at sea -> deck scene appears (Greek); L switches
all duel text; Esc returns to the same sea position; without `#debug` Shift+F does nothing;
plain F still opens an encounter.

Commit: `Step 5C (1/5): duel screen and debug entry`

## Subtask 2/5 - Real-time fencing, stamina, rail, sounds

Goal: the practice duel is playable: attacks/parries with the nine keys, an AI opponent,
clashes and hits, rail pushback, stamina exhaustion, and a result banner. No permanent effects.

Touch:
- `CONFIG` duel block: attack/parry timing and costs, hit/block stamina, regen, AI telegraph
  and gap range, push per hit/block, fencer animation lengths.
- STRINGS: `DUEL_HINT` control names, `DUEL_ATTACK_HIGH/MID/LOW`, `DUEL_PARRY_HIGH/MID/LOW`,
  `DUEL_WIN`, `DUEL_LOSE`, `DUEL_RAIL`, `DUEL_EXHAUSTED`, `DUEL_FORFEIT`,
  `DUEL_PRESS_CONTINUE`.
- AUDIO `playArcadeSound` (~`1976-2038`): add `duelClash` (short bright metallic tone plus a
  tiny noise burst) and `duelHit` (low thud). Reuse existing tone/noise helpers; no new audio
  engine.
- DUEL functions: `handleDuelKey(code)` (map Q/A/Z/E/D/C, Escape, Enter/Space),
  `updateDuelSimulation(dt)` state machine, `finishDuel(winner, reason)` and fencer animation
  helpers. Combat rules: attack has windup then resolves; parry is active only for its window;
  enemy telegraphs a height then strikes; matching active parry blocks, otherwise a hit;
  clean hits/blocked clashes move `advantage`; stamina drains and slowly regenerates;
  `|advantage| >= 1` = rail fall, stamina 0 = exhausted.
- `drawDuelScreen`: animated fencers, attack/parry poses, stamina bars, advantage-based
  positions, and an old-book parchment result panel using `drawRoundedPanel`, `drawHeadingRule`,
  `drawWrappedText`, `drawUiButton`-style text.
- Keydown DUEL branch: route all nine fighting keys; Enter/Space only in the `DONE` phase;
  Escape forfeits. Update `state.animTime` in the duel update for idle motion.

Must not change: battle cannon/reload/AI/loot code; the instant boarding roll (still live
until 4/5); captain health; gold/cargo/deeds; save format; other screens.

Test: Shift+F; every attack and parry key reacts; a matching parry clashes with no push while
a wrong parry hits and pushes; win once by rail and once by stamina, lose once; Enter or Esc
returns to the map; no console errors. The duel has no effect on gold, cargo or health yet.

Commit: `Step 5C (2/5): fencing combat and stamina`

## Subtask 3/5 - Skill, age, health and crew edge; wounds and summary

Goal: fencing skill, age, health and the crew share change the duel, and the result applies a
wound and shows a readable summary. Practice duel still gives no loot.

Touch:
- `CONFIG` duel block: `DUEL_FENCE_SPEED_BASE`, `DUEL_FENCE_SPEED_PER_POINT`,
  `DUEL_ENEMY_SKILL`, `DUEL_HEALTH_STAMINA_FLOOR`, `DUEL_OLD_STAMINA`,
  `DUEL_CREW_STAMINA_PENALTY`, `DUEL_CREW_EDGE`, `DUEL_WOUND_WIN`, `DUEL_WOUND_LOSS`.
- DUEL start: read `getCaptainSkill("fencing")` (`2360`) and `state.captain.health/age`;
  derive player max stamina from health (clamped, lower when old) and fencing speed from the
  skill (faster attacks/cooldowns, slightly wider parry window). Enemy speed uses
  `DUEL_ENEMY_SKILL`; if a real battle context exists, reduce enemy max stamina when the
  player's crew share exceeds `DUEL_CREW_EDGE` (tired captain); practice uses a 50/50 share.
- `finishDuel`: set `state.duel.phase = "DONE"`, winner/reason, apply `DUEL_WOUND_WIN` or
  `DUEL_WOUND_LOSS` to `state.captain.health` (clamp 0..100), and draw the summary lines
  (both stamina values, wound, reason, skill/condition note).
- STRINGS: `DUEL_SKILL_LINE`, `DUEL_CREW_LINE`, `DUEL_WOUNDED`, `DUEL_WOUND_NONE`,
  `DUEL_SUMMARY_RAIL`, `DUEL_SUMMARY_EXHAUSTED`, both languages.
- Keep Enter/Esc exit to `MAP`; the wound is persisted by the existing captain save fields
  (`saveGame` 2093-2099 / `loadGame` 2166-2167) on the next save. Do not bump `SAVE_VERSION`.

Must not change: `getCaptainSkill`/`getCaptainSkillFactor` semantics, ageing and port health
recovery, battle loot/resolution, save format, debug practice loot-free behaviour.

Test: a fencing specialty (6) attacks visibly faster than a non-fencer (3); losing a practice
duel reduces health (check J log after exit) and winning reduces it only slightly; the result
panel shows the reason and wound in both languages; gold, cargo and deeds are unchanged.

Commit: `Step 5C (3/5): duel skill, health and crew effects`

## Subtask 4/5 - Boarding a real ship starts the duel

Goal: in a sea battle, ship contact starts the duel instead of the instant strength roll, and
the duel result feeds the existing battle resolution and player consequences.

Touch:
- `updateBattleSimulation` boarding block (`5490-5496`): replace the direct
  `resolveSeaBattle(pBoard >= eBoard ? "WIN" : "LOSE")` with `startDuel(b.enemy.ref)`.
  Keep the low-hull/crew checks (`5476-5488`) and the arena-edge escape (`5498-5503`) unchanged.
  Guard the call so one contact starts only one duel (check `state.duel` / set a transient
  `b.boardingStarted`).
- `startDuel(enemyRef)`: store the enemy ship ref, faction, ship type and crew, the player crew
  share, and `practice: false`. Do not clear `state.battle` while the duel is open, so
  `resolveSeaBattle` still has its data.
- `finishDuel`: for a real duel set `state.duel = null`, `state.screen = "BATTLE"`, then call
  `resolveSeaBattle(winner === "PLAYER" ? "WIN" : "LOSE")`. That reuses the existing loot,
  cargo, crew, deeds, enemy respawn, loss share and no-repair hull cap (`3138-3190`); do not
  duplicate them.
- Escape/forfeit in a real duel = `finishDuel("ENEMY", "FORFEIT")` (a loss). Practice still
  exits to `MAP`.
- `drawBattleResultModal` (`9487`): optional one-line `DUEL_WON` / `DUEL_LOST` note when
  `summary.duel` is set; keep the existing layout, button and all amounts.
- STRINGS: `DUEL_BOARD` ("the crew grapples the enemy ship"), `DUEL_WON`, `DUEL_LOST`.
- TOC: add the new DUEL functions under BATTLE.

Must not change: cannon fire, reload, enemy AI, wind, hull/crew damage numbers, loot and loss
percentages, battle result modal maths, ship respawn, other screens, save format.

Test: `#debug` -> F -> Attack -> sail into the enemy; on contact the duel opens; winning leads
to BATTLE_RESULT with gold/cargo/crew and a replaced enemy; repeating with a lost duel shows
the loss modal, gold/cargo/crew down, health wounded, hull at the existing 22% cap (not
repaired), and Continue returns to the map; Esc in the duel counts as a loss; no duel loop and
no console errors.

Commit: `Step 5C (4/5): boarding starts a duel`

## Subtask 5/5 - Debug report-only check

Goal: full browser check of 5C; report only, no `index.html` edits (Debug mode rules: max 10
bugs, each with line numbers). Write the report to `docs/DUEL-DEBUG.md`; fixes are a later
Code task.

Touch: none in `index.html`. Create/overwrite `docs/DUEL-DEBUG.md` with: browser/version,
date, checklist result per case, and at most 10 bugs `[line] symptom -> expected`.

Checklist:
- Firefox and Chrome, normal URL and `#debug`: no console errors, title/sailing/trade/tavern
  still work.
- Shift+F only under `#debug`; plain F still opens an encounter; L toggles duel text.
- All nine combat keys; matching parry vs wrong/missed parry; win by rail, win by stamina,
  loss by both; Esc forfeit; Enter/Space on the result banner.
- Real boarding: duel starts on contact once, win -> loot/crew/enemy respawn, loss -> loss
  share, wound, hull never repaired, Continue to map.
- Save/reload/Continue: health and captain survive; no `DUEL` screen is restored (duel is
  transient); no `SAVE_VERSION` change.
- Sailing, trading, battles, tavern and the captain's log still work after a duel.

Test: the report exists, lists only reproducible findings with line numbers, and no game file
changed.

Commit: `Step 5C (5/5): debug report-only check` (report file only)

## Acceptance (matches docs/STEP5.md)

- Board a ship and win a duel: capture loot/crew and the result modal appears.
- Board and lose: wounded, cargo/gold share lost, no repair, game continues.
- Fencing skill changes speed; age and health reduce stamina; more crew tires the enemy.
- Both languages, sounds on clash/hit, no console errors, save/load unaffected.
