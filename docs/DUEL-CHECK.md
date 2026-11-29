# Duel polish — browser verification

Report only. No game code was changed and no commit was made.

- Date: 2026-11-29
- Page: `index.html#debug`
- Browser: Chromium 158.0.8127.36, headless, Linux, 1280x720, offline
  (`file://`), system Chromium via Playwright.
- Method: live keyboard/rAF runs for practice, costumes, famous captains and real
  boarding; a second page with `requestAnimationFrame` parked and the real
  `updateDuelSimulation` stepped in 1 ms increments for exact timer measurements.
  Boarding used real sail/rudder input from a test autopilot that only sets the
  normal `keys` state; no ship coordinates were written during the ram.
- The English toggle was used for the deterministic storyboard; live screenshots
  keep the default Greek UI.

> Sections 1–9 record the pre-fix verification. Section 10 records the post-fix
> re-measurement after the perf cache, Malta bar, guard-X and hit-tip changes.

## 1. Section 7 "done when" — verdicts

| # | Item | Verdict |
|---|------|---------|
| 1 | A stranger can read one exchange: who attacks, which line, blades met, who got hit | **PASS** — sequence: enemy HIGH telegraph → player high parry → 8-spark clash at the true blade crossing → player riposte, enemy white flash and `-19` chip. |
| 2 | No console errors; Shift+F practice and boarding duels both use the new look | **PASS** — 0 page errors and 0 console errors/warnings across all runs; practice and boarding screenshots both show the same deck, fencers, HUD and costumes. |
| 3 | Duel frame time stays under 8 ms of JS work | **FAIL (strict worst-case)** — average 1.58–1.92 ms and p95 2.1–7.1 ms, but p99 7.5–9.4 ms and worst 11.2–11.9 ms; 2 of 580, 14 of 564 and 2 of 567 frames exceeded 8 ms. Typical frames pass; the literal "stays under 8 ms" does not. |

## 2. Timings — measured vs spec

The doc's figures (140 ms wind-up, 320 ms parry, 580 ms telegraph, 220 ms
recovery) are the **unscaled** values. The duel divides player attack phases by
`fencer.speed` and scales the parry window by speed. The default fencer
specialty has fencing 6, so player speed is `0.7 + 6*0.1 = 1.3`; the enemy has
fencing 4, so speed is `1.1`.

| Timing | Spec | Measured, default fencer (speed 1.3) | Measured, neutral speed 1.0 |
|---|---|---|---|
| Player wind-up, high | 140 ms | **108 ms** | **140 ms** |
| Player wind-up, middle | 140 ms | **108 ms** | **140 ms** |
| Player wind-up, low | 140 ms | **108 ms** | **140 ms** |
| Player strike | 90 ms | 90 ms (resolves at 198 ms) | 90 ms (resolves at 230 ms) |
| Player recovery | 220 ms | 169 ms timer (`0.22/1.3`); 250 ms wall after a landed hit (+80 ms hit-stop) | 220 ms timer; 300 ms wall after a landed hit (+80 ms hit-stop) |
| Enemy telegraph wind-up, each line | 580 ms | **528 ms** (`0.58/1.1`) | 580 ms at speed 1.0 |
| Parry active window | 320 ms (120 snap + 200 hold) | **344 ms** (120 + 224) | **320 ms** (120 + 200) |
| Input buffer | 120 ms | **120.0 ms expiry** | same |
| Hit-stop on a landed hit | 80 ms | **80 ms**; `animClock` advanced 0 ms during freeze | same |
| Hit-stop on a parry clash | 50 ms | **50 ms** | same |
| White flash on struck fighter | 60 ms | **60 ms** | same |

Values are in simulation time. Hit-stop freezes the fencer tick and the input
buffer clock, so a landed hit adds the 80 ms freeze to the wall-clock time until
the fencer is free; the recovery timer itself is still 169/220 ms.

Input-buffer boundary behaviour:

- A key queued 61 ms before the fencer became free started the next action
  (within window).
- A key queued 150 ms before the fencer became free expired at 120.0 ms and did
  not start an action.
- A key queued during an attack cleared at 120.0 ms.

Contact / effects checks:

- Parry clash: one burst with **8 spark rays**, crossing point
  `(141.77, 101.84)`, `crossed = true`; both blade segments contain the point.
  2.5 px shake; attacker stamina -9 (4 attack + 5 clash), defender -4
  (2 parry + 2 clash); riposte window 420 ms.
- Landed riposte: 80 ms hit-stop, 60 ms flash, 4 px shake, one `-19` chip, one
  cloth tear, advantage +0.25.
- Landed normal low attack: 80 ms hit-stop, 60 ms flash, 4 px shake, one `-13`
  chip, one tear, advantage +0.15.
- Wrong-line parry: 0 sparks; the attack lands (80 ms hit-stop, 60 ms flash,
  one chip). Only the matching line blocks.

At 60 fps these timers are quantised to whole frames: 80 ms hit-stop displays
for about 5 frames, 50 ms for about 3 frames, 60 ms flash for about 4 frames.
The timer values themselves match the config.

## 3. Frame cost of the duel (JS per frame, 10 s)

Measured by wrapping the real `loop()` and timing `updateSimulation` +
`prebuildLandTiles` + `render`. The duel was kept alive for the full window;
the active run also exercised attacks, parries and clashes.

| Run | Frames | Avg | p50 | p95 | p99 | Worst | > 8 ms |
|---|---|---|---|---|---|---|---|
| Active, basic wrapper | 580 / 10.21 s | **1.75 ms** | 1.30 | 7.00 | 7.50 | **11.20 ms** | 2 |
| Active, phase-split wrapper | 564 / 10.22 s | **1.92 ms** | 1.30 | 7.10 | 9.40 | **11.90 ms** | 14 |
| Idle, no player input | 567 / 10.22 s | **1.58 ms** | 1.30 | 2.10 | 7.60 | **11.70 ms** | 2 |

Phase split (active run): `updateSimulation` **0.035 ms**, `prebuildLandTiles`
**0.0005 ms**, `render` **1.86 ms** average. The tail spikes are in `render()`,
not game logic. `drawFencer` builds a fresh large costume object via
`Object.assign` on every call, so allocation/GC is a plausible cause of the
periodic 7–12 ms tail. The headless software canvas is also a caveat; confirm on
the target machine before treating 8 ms as a hard worst-case gate.

## 4. Real boarding

- **Win:** a natural ram of `rhodes_reis` reached the duel in 4.9 s (ship
  distance 8.6 px). Duel was non-practice with `enemyFamousId = rhodes_reis`.
  Won in 4.8 s; a confirmation run captured `winner = PLAYER, reason = RAIL`
  (advantage 1.05). `BATTLE_RESULT` showed WIN, duel WON; gold
  200 → 635 (+115 loot, +320 famous), cargo 0 → 14, crew 30 → 31, hull
  100 → 100, health 100 → 97; famous defeated 1, trophy 1. ENTER returned to
  MAP with `battle`, `duel` and `battleResult` all cleared.
- **Loss, accelerated:** a natural ram of `tunis_renegade` reached the duel in
  5.1 s. To make the loss quick, the test set duel stamina to 1 and hull to 12
  at duel start (fixture only). The next enemy hit ended it by EXHAUSTED in
  0.8 s. Hull was **12 before and 12 after**; the normal 22% cap is 22, so the
  loss did not raise hull. Health 97 → 83; gold 635 → 413; crew 31 → 22.
  ENTER returned to MAP correctly.
- **Loss, organic control:** `mani_chief` was boarded in 4.9 s with no stamina
  or hull fixture. The enemy won by rail after 15.3 s. Hull **100 → 22**
  (lowered, not raised); health 100 → 86; gold 200 → 130; crew 30 → 21. ENTER
  returned to MAP.
- **Save / reload:** after the accelerated loss, `saveGame()` wrote health 83,
  hull 12/100, gold 413, crew 22, famousDefeated 1, cargo 9. Reload showed the
  title with `CONTINUE`; loading restored health 83, hull 12, gold 413, crew 22,
  famousDefeated 1, cargo 9 exactly. Health is sane (0–100) and matches the
  save. No battle or duel state persisted.

## 5. Shift+K costumes and Shift+B famous captains

`Shift+K` in the practice duel, five presses:

`ottoman` → `maniots` → `malta` → `europe` (England) → `corsair` → `ottoman`.

All five enemy costume kinds rendered; the player stays Venetian. No errors.
Minor visual note: the Malta stamina fill is pure white on the aged-paper bar,
so at 100% it reads almost like an empty bar (the ink outline and "100%" label
are the only strong cues).

`Shift+B` on MAP, eight presses: all eight living famous captains were visited;
the player was placed 22.9–43.0 world units from the target ship, `debugFamousIndex`
cycled 1…7 then 0, screen stayed MAP, and no errors were logged.

All eight famous captains also rendered in a controlled duel start with the
expected costume kind:

| Famous captain | Faction | Costume kind | Curved blade |
|---|---|---|---|
| rhodes_reis | ottoman | ottoman | yes |
| tunis_renegade | corsairs | corsair | no |
| malta_knight | malta | malta | no |
| uskok_senj | corsairs | maniots (famousId override) | no |
| mani_chief | maniots | maniots | no |
| algiers_reis | barbary | ottoman | yes |
| dunkirk_privateer | spain | europe | no |
| ligurian_wolf | corsairs | corsair | no |

## 6. Console and palette

- Page errors: **0**
- Console errors/warnings: **0**
- `PALETTE.length`: **256** on every page

## 7. Storyboard for Section 7 item 1

English UI, deterministic 1 ms stepping, same exchange:

1. **Enemy attack + line** — enemy pulls the scimitar back, body leans back;
   parchment label **HIGH** beside him. Player is idle in guard.
2. **Player parry** — player snaps the blade across the high line (120 ms snap)
   while the HIGH telegraph is still up.
3. **Blades meet** — enemy lunges; both blades cross at chest height; one burst
   of 8 yellow/white sparks sits exactly at the crossing; 2.5 px shake; 50 ms
   freeze.
4. **Who got hit** — player ripostes; enemy is a white flash silhouette with a
   `-19` chip rising above his turban; 4 px shake; 80 ms freeze.
5. **Hit reaction** — flash ends, the cloth tear and `-19` chip remain as the
   enemy's arm drops.

A separate low-attack frame shows the same read for a low line: player lunges
low, enemy flashes, `-13` chip. Separate win/loss frames show the enemy falling
over the rail with a splash and the player raising the sword, and the player
kneeling while the enemy raises the sword.

## 8. Findings and deviations

1. **The doc's timing figures assume speed 1.0.** The shipped default fencer
   (fencing 6, speed 1.3) has a 108 ms wind-up and a 344 ms parry window, not
   140/320 ms. The enemy telegraph is 528 ms, not 580 ms. The neutral-speed
   measurements match the doc exactly, so this is the intended speed scaling
   rather than a broken timer — but the doc should say so, or the scaling should
   be clamped if 140/320 ms are meant as absolutes.
2. **The strict 8 ms worst-case frame budget is not met.** Average and p95 are
   comfortably below 8 ms; the active p99 reaches 9.4 ms and the worst frame is
   11–12 ms (2/580, 14/564 and 2/567 frames over 8 ms in the three runs). The
   spikes are in `render()`. If the budget is a true worst-case gate, this needs
   a profiling pass (likely per-frame allocations in the fencer drawing path).
3. **Malta stamina-bar contrast is weak** (white fill on aged paper); cosmetic,
   not functional.
4. **No functional boarding/save bugs found.** Both win and loss returned to the
   map correctly; the low-hull loss left hull at 12 instead of raising it to 22;
   saved health/hull/gold/crew/cargo restored exactly.

## 9. Reproduction notes

The exact timing harness parks `requestAnimationFrame`, starts a practice duel,
keeps the enemy AI parked, and steps `updateDuelSimulation(0.001)` while
recording clip changes, `attack.t`, `recover`, `hitStop`, `flash`, buffer age
and stamina. Boarding uses `openEncounterScreen()` on a real AI ship, ENTER to
attack, sail level 3, and an autopilot that only drives `keys.KeyA`/`keys.KeyD`
toward the enemy; the duel bot dispatches the normal Q/A/Z and E/D/C key events.

Test-only fixtures were kept explicit: the timing harness parks the enemy AI and
sets both stamina pools high; the costume captures park the enemy AI; the
frame-cost runs top up stamina and zero the advantage every 80–100 ms to keep
`FIGHT` active; the famous-captain duel renders start `startDuel()` directly and
exit with `exitDuel()`. In the boarding flow, the accelerated loss is the only
place a transient fixture was used (stamina 1, hull 12); the win and the organic
loss control used no fixtures beyond autopilot input.

## 10. Post-fix re-measurement

The fixes in this step were:

- `drawFencer` no longer builds a costume object every frame. The merged
  costume is cached on each fencer and rebuilt only when faction / player /
  famous-id changes. A wrapper counted **2 merges at duel start, then 0 over the
  next 1.2 s of frames**; Shift+K produced exactly **1** rebuild.
- The per-fencer pose object and clip/idle parameter object are reused instead
  of allocated every frame. Sky and sea gradients, cloud bands and wave-row
  data are cached too.
- Malta's stamina bar uses a pale grey-blue fill (`PALETTE[231]`) with a
  slightly heavier ink outline.
- Guard targets use steeper blade angles: all three guards now cross at an
  acute angle of **46.3–47.4°**, and the crossing stays well inside both blades
  (0.70–0.76 along the player's blade, 0.50–0.55 along the enemy's) instead of
  bunching at the player's tip.
- On a landed hit the struck arm drops immediately out of the blade line. At
  contact the defender's wrist is **3.2 / 6.2 / 8.8 px** from the attacker's
  blade for high / mid / low, and the tip is on the torso rather than the hand
  or hilt.

Frame cost was re-measured with the same harness: Chromium 158, headless,
1280x720, three fresh 10-second trials per mode. The duel was kept alive for the
whole window; active runs also exercised attacks, parries and clashes.

| Mode | Trial | Frames | Avg | p99 | Worst | > 8 ms |
|---|---|---|---|---|---|---|
| Idle | 1 | 564 | 1.62 ms | 9.70 ms | 12.70 ms | 9 |
| Idle | 2 | 580 | 1.48 ms | 7.20 ms | 10.70 ms | 1 |
| Idle | 3 | 599 | 1.32 ms | 7.00 ms | 11.80 ms | 2 |
| Active | 1 | 564 | 1.78 ms | 7.90 ms | 10.00 ms | 5 |
| Active | 2 | 554 | 1.94 ms | 10.10 ms | 11.80 ms | 16 |
| Active | 3 | 579 | 1.76 ms | 7.30 ms | 10.10 ms | 1 |

Summary (median of the three trials):

- Idle: avg **1.48 ms**, p99 **7.20 ms**, worst **10.7–12.7 ms**.
- Active: avg **1.78 ms**, p99 **7.90 ms**, worst **10.0–11.8 ms**.

Compared with the pre-fix report, the average is slightly lower idle (1.58 →
1.48 ms) and effectively unchanged active (pre-fix 1.75–1.92 ms; post-fix median
1.78 ms). The p99 is similar (7.2–7.9 ms). The tail is not eliminated: the worst
frame is still 10–12.7 ms, and individual trials still have 1–16 frames over
8 ms. The remaining spikes are in `render()`, not in game logic
(`updateSimulation` was ~0.035 ms/frame in the phase-split run); canvas work/GC
remains the likely cause.

**Post-fix Section 7 item 3 verdict: FAIL (strict worst-case).** Average and
median p99 are under 8 ms, but the literal "stays under 8 ms" is still not met
because the worst frame remains above 8 ms. Live practice and a real boarding
win were re-run after the fixes; both played normally with 0 page errors and 0
console errors, and `PALETTE.length` stayed 256.
