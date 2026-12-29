# OIL-DEBUG: check of the Oil display mode (Step O11, 2026-12-28)

Scope: the third display mode "Ελαιογραφία" (Oil), steps O0-O11 of `docs/PLAN-HD.md`.
All line numbers are in `index.html` at the O11 commit.

## Sizes

| Part | Size |
|---|---|
| `oil/` folder, 384 pictures + `manifest.js` (after the R6 monuments; 312 and 27.13 MB before them; 308 and 24.32 MB at O11) | 28.84 MB |
| of which: ships 11.47, portraits 5.19, ports 4.92 (66 monuments 1.15, 6 whole scenes 0.56), duel 3.39, battle 1.77, map 1.00, interiors 0.79, ui 0.25 | |
| `index.html` before O0 -> after O11 | 5.21 MB -> 5.29 MB (+72 KB of code) |
| Plan estimate for `oil/` | 31.0 MB |

Memory: if every picture were decoded at once it would take about 534 MB. `oilTrim()` (line 22042) keeps the
decoded pictures near 260 MB by forgetting those not drawn for 30 s. After a tour through all screens: 48 pictures,
about 260 MB.

## What was run

Automatic browser runs (Playwright, headless), new game each time, no saved game.

| Check | Chromium | Firefox |
|---|---|---|
| Fine and Retro: `modecheck.py` md5 of title and map unchanged after every step O0-O11 | pass | not run |
| Oil tour, 59 stops: options, help, map at zoom 0.5 / 1 / 2, dawn / dusk / night / day, chart, port, market, tavern, shipyard, governor, hideout, fence, river port, 6 sea fights, 7 forts at damage 0-3, duel with 13 costume cases and 3 stages, duel end, captain's log. Counted: page errors and console errors | 0 errors, at 1280 x 720 and at 1920 x 1080 with the doubled canvas | 0 errors, at 1920 x 1080 with the doubled canvas |
| Screenshots looked at: title, map, port, battle, fort, duel | yes | yes |
| Oil chosen but the `oil/` folder missing | starts as Fine, 0 errors, canvas untouched | not run |
| Mouse position with the doubled canvas (`getCanvasViewPoint` at the window centre gives 160, 100) | pass | not run |

Not tested: a real window with a graphics card (see fault 1), a long play session, saved games made in Fine and
continued in Oil beyond the automatic reload, the sneak mission, the storm, sea ice, the end-of-career pages.

## Faults and limits found (10)

1. Line 23285 `oilFitCanvas`: the doubled canvas (2560 x 1440) could only be timed with software drawing, where it is
   four times slower (map 12 frames per second instead of 48). Its speed on a real graphics card is unknown.
   `oilSharpWatch` (line 23318) goes back to 1280 x 720 after two slow 4-second windows, so the game should not stay
   slow, but that switch was seen working only in the software run.
2. Line 22516 `oilBuildLandTile`: the land tiles are still built at 1280 x 720 detail, so with the doubled canvas the
   land is smoother but not more detailed. Ships, towns, portraits, harbours, duel and title do gain detail.
3. Line 22260 `oilDrawShip`: on most looks some painted in-between views are turned too little, so a turning ship
   shows about 8-10 distinct views instead of 16. Views off by 10 degrees or more, measured on the furled sheets
   (`tools/view_fix.py errors <look>`; number of views / worst error): karamursel 11 / 44, hulk 9 / 30, fluyt 8 / 27,
   carrack 6 / 18, galleon 6 / 17, sayka 5 / 37, galliot 4 / 31, buss 4 / 25, polacca 4 / 25, pinnace 4 / 22,
   bertone 3 / 27, chaika 3 / 21, bracera 3 / 19, brigantine 3 / 19; galley 0 / 8. Fixed for galleass, great galleon
   and caravel (all views within 9 degrees; see "R3-1 ships, fix" in `docs/PLAN-HD.md`). The measure is the long axis
   of the furled silhouette, good to about 5 degrees; it cannot tell bow from stern, so look at the sheets too.
4. Fixed (R4-2): one painted pose per action, but the sword arm and blade are now turned at the shoulder and the hilt
   to the Fine high / mid / low line (`oilDuelArm`, arms found by `tools/duel_arms.py`, stored in the manifest).
5. Line 23041 `OIL_DUEL.SPREAD`: the painted fencers stand 1.45 times further apart than the Fine ones. The Fine
   word label of the enemy's coming attack is still placed by the Fine position and can sit on the painted figure.
6. Line 22933 `oilDrawBattleFort`: the gun barrels in the embrasures, the rising smoke column, the surf and the flag
   are still the game's pixel drawings on top of the painted fortress.
7. Fixed (R4-1): the carved lion of St Mark is now only on the Venezia and Candia landmarks; the mosques were painted
   out of the northern-large, venetian-large and greek-large skylines (`tools/port_fix.py`, list in `docs/OIL-PORTS.md`).
   Fixed (R4-6): the winged lion on the stern of the painted duel galley (`duel/deck-galley`, the enemy ship) was taken
   off the stage (`tools/duel_fix.py`: plain red panel with two gilded scrolls) and is now the small picture
   `duel/deck-galley-lion`, drawn on top only when the enemy faction is Venice (`OIL_DUEL.LION_FACTION`).
   R6 (monuments): 72 ports have their own monument. 66 are a small picture on top of the generic harbour
   (`ports/mon-<id>`, `oilPortMonument`); 6 are whole scenes (`ports/landmark-<id>`), one of them the hideout Sarakiniko.
   Limits: the monuments were painted by an image model from the description in `docs/OIL-MONUMENTS.md`, so details are
   not survey-accurate (see "Τι βγήκε διαφορετικά" there); a monument is cut out where the edited painting differs from
   the generic one, so a very faint repaint around it can remain; the whole scenes have no lion bastion, their flag flies
   from a bare pole whose top is above the banner strip (the flag is drawn at the top edge).
8. Line 23257 `oilDrawBackdrop`: the tavern and wedding pages cover most of the painted room; only its edges show.
9. Line 22834 `oilPortraitName`: the player's painted face no longer changes with specialty or age (two faces per
   culture and gender). No talking animation on any painted portrait.
10. Line 22042 `oilTrim`: a picture that was forgotten is loaded again when needed; for the few frames until it is
    decoded that item is drawn as in Fine.

## How to repeat the checks

- Fine / Retro unchanged: `python3 docs/hd-sample/oil/tools/modecheck.py index.html <dir> fine` (and `retro`).
  Expected: fine title `2007af10be91bcef2d74f076ee8c4272`, map `0067dab29a0adb5d5e9487435ff21f1c`;
  retro title `c1324358b621a3dc6105f7134f521ffb`, map `44c3027c18ec87702e0f2fe79586b5ef`.
- Ship headings: inside `docs/hd-sample/oil`, `python3 tools/view_fix.py errors <look>` prints the error of the 16 views;
  `prep`, `patch` and `mirror` repaint or mirror a single view (see the file header).
- Rebuild the pictures: `python3 docs/hd-sample/oil/tools/build_oil.py` (prints the size of every group and the total).
- Doubled canvas: `localStorage mn1600_oil_sharp` = `"0"` never, `"1"` automatic (default), `"2"` always.
- Step back: every step is one commit (`git log --oneline`, O0 ... O11); `git revert <commit>` undoes one step.
