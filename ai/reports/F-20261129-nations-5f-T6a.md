# Coder Report — F-20261129-nations-5f / T6a  (attempt 1)
<!-- Owner: Code mode -->

STATUS: DONE

## Files changed
| File | Change | Why |
|---|---|---|
| `index.html` | Nation helpers `getNationName`, `getPlayerFactionId`, `getNationIdForFaction`, `getNationFlagPalette`, `getFactionFlagColour`, `getPlayerHomePort`, `getPromotionCeremony`, `getLetterOfMarqueText`, `cycleDebugNation`; nation-aware attack relations (`applyAttackRelations`); nation pennant/battle/duel/port/ceremony flags; per-type ceremony strings; own-faction famous captains filtered from target rumours; `candiaPort` player fallbacks replaced; `Shift+O` debug cycle and debug title nation name; TOC updated. | T6a / 5F-5 |
| `ai/state.md` | Mechanical ledger update: T5 DONE + report path; T6a IN_PROGRESS (attempt 1); `Updated:` refreshed. | User instruction before task |
| `ai/reports/F-20261129-nations-5f-T5.md` | Staged untracked T5 report (documentation only). | User instruction |

## Verification (real output only)
```
$ node --check /tmp/kilo/nations-game.js
                                                                      (exit 0)

$ node /tmp/kilo/nations-t6a-check.js
PASS Maniot start relations follow NATION_RELATIONS — {"maniots":50,"spain":20,"venice":0,"ottoman":0}
PASS Dutch start relations follow NATION_RELATIONS — {"dutch":50,"venice":20,"england":20,"spain":-40}
PASS Venice start relations unchanged — {"venice":50,"ottoman":-20,"corsairs":-40}
PASS Dutch crown ceremony names the nation and rank — A LETTER OF HONOUR | DUTCH REPUBLIC raises you to the rank of Kapitein.
PASS Order ceremony uses the order template — The Order of KNIGHTS OF MALTA receives you as Capitano Generale.
PASS City-league ceremony uses the council template — The council of HANSEATIC LEAGUE grants you the title of Ratsherr.
PASS Pirate ceremony uses the captains template — The captains of MANIOTS salute you as Kapetanios.
PASS Venice keeps the original Signoria letter — LETTER FROM THE SIGNORIA | Venice raises you to the rank of SOPRACOMITO.
PASS own-faction famous captain is never offered as a target — sawOwn=false
PASS Dutch attacking neutral Venice angers the Dutch and Venice — delta=-8 dutch=42 venice=6
PASS Dutch attacking hostile Spain pleases the Dutch — delta=8 dutch=58 spain=-52
PASS Dutch attacking a Dutch ship costs 18 own relation and disgrace — delta=-18 dutch=32 disgrace=2
PASS startSeaBattle stores the own-faction relation delta — delta=8 dutch=58 screen=BATTLE
PASS Shift+O helper cycles all 16 nations in order — spain,france,england,dutch,ottoman,genoa,malta,tuscany,barbary,denmark,sweden,hansa,poland,maniots,uskoks,venice
PASS no Venetian/Candia wording for any non-Venice nation — none
PASS PALETTE is exactly 256 colours — length=256
PASS TOC lists the new helpers — all present

RESULT: PASS (0 failing checks)                                        (exit 0)

$ python3 /tmp/kilo/nations-t6a-browser.py
PASS normal URL starts on TITLE with Venice/Candia — {"screen": "TITLE", ...}
PASS Shift+O does nothing in normal mode on TITLE — {"nation": "venice", "home": "candia"}
PASS Shift+O does nothing in normal mode on MAP — {"nation": "venice", "home": "candia"}
PASS debug title shows the selected nation name — ['DEBUG: ΒΕΝΕΤΙΑ']
PASS Shift+O on debug TITLE selects Spain / Seville — {"nation": "spain", "home": "siviglia"}
PASS 16 x Shift+O cycles back to Venice / Candia — {"nation": "venice", "home": "candia"}
PASS Shift+O does nothing on the NATION screen — {"screen": "NATION", "nation": "venice"}
PASS Maniot pennant/HUD palette uses the Maniot flag indices — {"field": "#FF8000", "band": "#08090C", "emblem": "#FFFFFF"}
PASS Maniot HUD shows the Maniot rank, not a Venetian one — ['ΒΑΘΜΟΣ: Λεβέντης']
PASS Maniot ceremony uses the pirate template with the Maniot name — ['ΓΡΑΜΜΑ ΤΙΜΗΣ', 'Οι καπετάνιοι σου, ΜΑΝΙΑΤΕΣ, σε χαιρετούν ως Καπετάνιος.', ...]
PASS Maniot pirate log shows no letter of marque and no Venetian wording — ['ΧΩΡΙΣ ΓΡΑΜΜΑ ΠΕΡΑΤΕΙΑΣ']
PASS Dutch pennant/HUD palette uses the Dutch flag indices — {"field": "#FF0000", "band": "#FFFFFF", "emblem": "#000080"}
PASS Dutch HUD shows the Dutch rank, not a Venetian one — ['ΒΑΘΜΟΣ: Σχίπερ']
PASS Dutch ceremony names the Dutch Republic and has no Venetian wording — ['ΓΡΑΜΜΑ ΤΙΜΗΣ', 'Η πατρίδα σου, ΟΛΛΑΝΔΙΚΗ ΔΗΜΟΚΡΑΤΙΑ, ...']
PASS Dutch English ceremony names the Dutch Republic — ['A LETTER OF HONOUR', 'DUTCH REPUBLIC raises you to the rank of Kapitein.', ...]
PASS Dutch log letter names the Dutch Republic — ['LETTER OF MARQUE: DUTCH REPUBLIC']
PASS Venice HUD, ceremony and letter keep their original wording — {'hud': ['ΒΑΘΜΟΣ: ΠΑΤΡΩΝ'], 'promo': ['ΓΡΑΜΜΑ ΤΗΣ ΓΕΡΟΥΣΙΑΣ', 'Η Βενετία σε υψώνει στον βαθμό του ΣΟΠΡΑΚΟΜΙΤΟΣ.', ...], 'log': ['ΓΡΑΜΜΑ ΠΕΡΑΤΕΙΑΣ ΒΕΝΕΤΙΑΣ'], ...}
PASS player ship draws for both nations without page errors — []
CONSOLE_ERRORS []

RESULT: PASS (0 failing checks)                                        (exit 0)

$ python3 /tmp/kilo/treasure-static.py
PALETTE static: 256 entries, 256 unique; unchanged: True
DUPLICATE_FUNCTION_NAMES []
862829e DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
INDEX_BLOB 3444b1e19302578cd13e1217c3d9400f8fef881e
                                                                      (exit 0)
```

## Acceptance criteria
- [x] Maniot/Porto Kagio and Dutch/Amsterdam show correct HUD/pennant colours, ceremony text and starting relations.
      Evidence: flag helper returns Maniot `#FF8000/#08090C/#FFFFFF`, Dutch `#FF0000/#FFFFFF/#000080`; Maniot relations `{maniots:50,spain:20,venice:0,ottoman:0}`, Dutch `{dutch:50,venice:20,england:20,spain:-40}`; browser dumps show `ΒΑΘΜΟΣ: Λεβέντης`, `ΒΑΘΜΟΣ: Σχίπερ`, `Οι καπετάνιοι σου, ΜΑΝΙΑΤΕΣ...` and `Η πατρίδα σου, ΟΛΛΑΝΔΙΚΗ ΔΗΜΟΚΡΑΤΙΑ...`.
- [x] No Venetian UI text or Candia fallback leaks for non-Venetian nations.
      Evidence: check `no Venetian/Candia wording for any non-Venice nation — none`; browser `leaks()` returned `[]` for every Maniot/Dutch HUD, ceremony and log dump. Remaining Venice strings are explicit Venice-only keys used behind `nation.id === "venice"` (`MENU_NEW_VENICE`, `LOG_LETTER_VENICE`, `RANK_DEMOTED_VENICE`, `PROMOTION_TITLE/RANK_UP/BODY`, `REL_VENICE`).
      Grep after the change (`grep -n "VENICE\|ΒΕΝΕΤ\|CANDIA\|ΚΑΝΤΙΑ\|SIGNORIA\|ΓΕΡΟΥΣΙΑ\|SAINT MARK\|ΑΓΙΟΥ ΜΑΡΚΟΥ" index.html`) lists only: the Venice data entry; Venice-only strings (`664, 772, 820, 822, 852, 1125, 1233, 1281, 1283, 1313, 1315`); port/owner data (`980, 1441, 1540`); internal `VENICE_RANKS` uses (`2090, 3192, 3474, 3686`); and the three guarded uses (`2565, 12650, 17747`).
- [x] Own-faction famous captains are never offered as targets; they can appear as neutral rumours.
      Evidence: `own-faction famous captain is never offered as a target — sawOwn=false`; friendly path yielded `Λένε πως Πέτρος ο Μανιάτης, δικός σου καπετάνιος...`; with all other captains defeated the own captain still returns as the friendly rumour only.
- [x] `Shift+O` cycles all 16 nations under `#debug` on TITLE, resets the home selection, and does nothing in normal mode or on other screens.
      Evidence: browser `normal URL ... Shift+O does nothing on TITLE/MAP`; debug `Venice -> Spain/Seville`, 16 presses `-> Venice/Candia`; `Shift+O does nothing on the NATION screen`; harness helper order `spain,france,...,venice`.
- [x] Existing Venice game looks and reads as before.
      Evidence: Venice keeps `ΓΡΑΜΜΑ ΤΗΣ ΓΕΡΟΥΣΙΑΣ`, `Η Βενετία σε υψώνει...`, `Αγίου Μάρκου`, `ΓΡΑΜΜΑ ΠΕΡΑΤΕΙΑΣ ΒΕΝΕΤΙΑΣ`, `ΝΕΟ ΤΑΞΙΔΙ (ΚΑΝΤΙΑ / ΗΡΑΚΛΕΙΟ)` and `ΒΑΘΜΟΣ: ΠΑΤΡΩΝ`; Venice flags use the same palette slots as before.
- [x] `PALETTE.length === 256`; no colour literals; no data-block hunks; TOC updated.
      Evidence: static audit `PALETTE static: 256`, `NEW_COLOR_LITERALS []`, `DATA_BLOCK_HUNKS []`; harness TOC check PASS.

## Deviations from plan
- Venice keeps its original wording through Venice-only string keys and guarded branches, so the new generic templates never replace Venetian text in a Venice game.
- The promotion ceremony now draws the selected nation's small flag (`drawNationFlag`) to satisfy the "ceremony flag colours" contract; Venice keeps its text and palette unchanged.
- `startSeaBattle` now decides "enemy shipping" from the player's own starting relation (`<= -20`) instead of a Venice-specific enemy list. This exactly reproduces the old Venice cases at game start, but later diplomatic drift can change the outcome.

## Pre-existing problems noticed (not fixed)
- `getDuelCostume` still gives every player the Venice-style fencer costume through its `isPlayer` branch, although the duel bar flag/faction is now nation-specific. Costume art is outside T6a.
- `LOG_REPUTATION` still reads "REPUTATION IN THE AEGEAN" for every nation; it is region wording, not a Venice/Candia fallback, so it was left for the minimap/debug pass.

## Follow-ups / questions
- None.

## Git
```
$ git status --short   (before commit)
 M ai/state.md
 M index.html
?? ai/reports/F-20261129-nations-5f-T5.md

$ git log --oneline -3
862829e Step 5F (6a/7): nation-specific UI and ceremony
cb58155 Step 5F (5/7): pirate hideouts and pirate play
88335f9 Step 5F (4/7): record T4 git log
```
