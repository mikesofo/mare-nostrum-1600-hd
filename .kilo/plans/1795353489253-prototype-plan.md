# PLAN: prototype (Aegean, c. 1600)

> Intended location: `docs/PLAN.md`. First implementation action: copy this file there unchanged and commit it.

Source: docs/DESIGN.md. Rules: AGENTS.md (one `index.html`, offline, data at the top, localStorage, commit per step).

## Applies to every step
- Open `index.html` by double-click in Firefox and Chrome: no console errors, game reaches the title screen.
- All new text goes into `STRINGS.el` and `STRINGS.en`. Press L to check both languages.
- New game data goes in the marked DATA block at the top of the script, not in logic.
- Commit with a clear message once the step works.
- Debug keys (only when the URL ends in `#debug`): +1000 gold, jump to next port, force encounter. Each step adds the keys it needs.

## Decisions made in this plan
- Screen: 320x200 canvas, scaled by whole numbers, `image-rendering: pixelated`, CPC palette (max 16 colours).
- Font: 8x8 bitmap drawn in code. All text shown in UPPERCASE (Latin + Greek capitals, no accents needed).
  This keeps the glyph set small and matches the CPC style.
- Map: the Aegean is a world larger than the screen; the camera follows the ship. The map is drawn from
  polygon data (coasts, islands) with port dots.
- Screens are a simple state machine: TITLE, MAP, PORT, ENCOUNTER, BATTLE.

---

## Step 1: Skeleton, screen, font, language
Build: `index.html` with scaled 320x200 canvas, CPC palette, 8x8 font (A-Z, 0-9, punctuation, Greek capitals),
`STRINGS` object, title screen (New game / Language / Sound), L toggles language (saved in localStorage),
M toggles mute, a square-wave beep on menu moves, empty DATA block with section headers.
Test: open file; title is crisp, not blurry; L switches Greek <-> English and stays after reload; M mutes the beep.
Done: title screen works in both languages, setting persists, no console errors.

## Step 2: Map and ports
Build: DATA for FACTIONS (5, with colours) and PORTS (30: period name, modern Greek name, x/y, owner, size,
prosperity, produces, wants, garrison). Coastline and island polygons for the Aegean. MAP screen with a
camera you can scroll with arrow keys, port dots in owner colour, names shown near the camera centre.
Test: New game opens the map at Candia. Scroll to the Dardanelles, Nafplio, Rhodes; every port sits on a coast;
names read correctly in both languages.
Done: whole Aegean visible by scrolling, 30 ports placed and labelled, recognisable coastline.

## Step 3: Sailing, wind, time
Build: player ship (DATA: SHIP_TYPES with speed, cargo, cannons, crew; start in a brigantine with ~30 crew).
Left/right turn, up/down sail up/down. Wind with direction and strength that drifts slowly; speed depends on
angle to wind (best on a broad reach, near zero upwind). Ship cannot cross land. Days pass while sailing;
food and wages are used up. HUD: day, gold, food, crew, wind arrow. Camera follows the ship.
Test: sail Candia -> Santorini; heading into the wind is slow, broad reach is fast; ship stops at coasts;
day counter rises and food falls; with no food, crew starts to drop (message shown).
Done: you can sail anywhere at sea and sailing feels different by wind angle.

## Step 4: Ports and trade
Build: sail close to a port and press Enter to enter. PORT screen: name, owner, market, tavern (hire crew,
buy food), leave. DATA: GOODS (9 tradeable, base prices). Price = base x port modifier (produces cheap,
wants dear) x supply/demand; buying raises price, selling lowers it; prices drift back over days.
Cargo limited by ship. Ports of a hostile faction (relation < -50) refuse entry.
Test: buy wine cheap where it is produced, sell where it is wanted, gold goes up; sell 20 units in one go and
see the price drop; come back days later and it has recovered; cargo full blocks buying.
Done: a full trade run Candia -> other port -> back makes a profit and the numbers make sense.

## Step 5: Save and load
Build: save the whole game state to localStorage (auto-save on entering a port, plus a Save option in port).
Title screen gets "Continue" when a save exists. Save has a version number; a bad or old save is ignored
with a message, not a crash.
Test: trade, leave port, reload page, Continue -> same port, gold, cargo, day, prices. Corrupt the save in
DevTools (`localStorage`) and reload: game starts normally with a message.
Done: progress survives reload; a broken save never breaks the game.

## Step 6: Encounters and relations
Build: other ships sail on the map (merchants, Ottoman galleys, corsairs, Maltese, Maniots), flagged by
faction colour. Touching one opens ENCOUNTER: shows faction and ship type; options Attack / Hail / Sail on.
For now Attack is resolved instantly (strength roll) so the loop works. Relations per faction (-100..100)
change: attacking Ottomans pleases Venice (letter of marque), attacking Venetians angers Venice, etc.
Test: meet ships of several factions; attack an Ottoman merchant -> loot gold/cargo, Venice relation up,
Ottoman relation down; attack enough Ottomans and Ottoman ports refuse entry.
Done: encounters happen regularly, choices have visible effects on gold and relations.

## Step 7: Sea battle
Build: BATTLE screen replaces the instant resolve. Top-down, two ships, same wind model as sailing.
Fire left/right broadside (keys), reload timer, shots hit hull or crew; simple enemy AI (closes in, turns
to fire, flees when weak). Win (enemy hull 0 or crew broken) -> take cargo/gold. Lose -> lose cargo and
part of crew, wake up in nearest friendly port; game continues. Beeps for cannon and hits.
Test: win a fight against a merchant; lose on purpose to a galley and check you respawn without crash;
sailing upwind in battle is slow just like on the map.
Done: a battle is winnable with skill, losing is survivable, result feeds back into gold/cargo/relations.

## Step 8: Progress and polish
Build: fame score and a rank title (from deeds and gold), shown on HUD and in port. Shipyard in port:
repair hull, buy a bigger ship type (fusta, brigantine, galleon...). Venetian ports pay a bounty for
Ottoman/corsair prizes. Balance pass on prices, wages, encounter rate. Sound pass (port bell, wind).
Test: play 20+ in-game days from a new game: earn money, buy a better ship, raise fame, see rank change,
save and reload mid-way.
Done: the core loop sail -> port -> trade -> fight -> richer/famous works start to finish with no dead ends.

---

## Open items (not blocking)
- Port owners in DESIGN.md are unchecked: run the Ask-mode check before or during Step 2 and fix the data.
- Out of scope for the prototype: duels, land combat, romance, ageing, full diplomacy, rest of Europe,
  slave trade (ransom maybe later).
