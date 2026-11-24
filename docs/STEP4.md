# Step 4: title screen and saving, balance, tavern, captain's log (split into parts)

Rules for every part (also in AGENTS.md):
- index.html is large. Use grep to find the section you need and read only that part.
  Do not read the whole file unless a part says so.
- Implement only the current part. Check the console, make sure sailing, trading and battles
  still work, then commit with git ("Step 4X: ...").
- Keep answers short: one line per part, what to test.
- Never read or edit the FONTS or MAP DATA blocks. Small edits only; never rewrite the whole file.
- Do not start a server or open a browser unless a part says so.

## 4A. (done in the polish pass)
The table of contents and section markers already exist. Keep them up to date in every part.

## 4B. Title screen, save and load
Title screen in the cartoon/arcade style: New game, Continue (if a save exists), Language
(Ελληνικά / English), Sound on/off. Save the whole game state (including state.debt, port sailor pools and reputation) to localStorage automatically
when entering a port, and with a Save button on the port screen. Continue loads it.
Add a version number to the save; if the version is old, start a new game with a message.

## 4C. Balance settings in one place
Collect all tuning numbers (wind change speed, ship speeds, price spreads, price recovery,
wages, food use, encounter rate, battle damage, reload time, loot share) into one CONFIG
object in the CONFIG section, with a short comment on each. Then adjust so that:
- the first good trade run (e.g. Candia -> Rhodes -> Smyrna) earns a clear but modest profit;
- an encounter happens roughly every 2-4 days of sailing;
- a battle against an equal ship lasts about 1-2 minutes.
Add a hidden debug overlay (F2) showing FPS, day, wind, and current prices at the nearest port.

## 4D. The tavern (build on the existing hiring and debt system)
Already in the game (from the polish pass): CONFIG.MIN_CREW_TO_FIGHT, CONFIG.MIN_CREW_TO_SAIL,
state.debt, getSailorHireCost(), hireSailors(), credit hiring up to the minimum crew at 0 gold,
automatic debt repayment from sales, the DEBT HUD item, and a temporary "Hire sailors" button
on the port screen. Reuse these; do not write a second hiring or debt system.

Make the Tavern button work:
- Move hiring into the tavern: the tavern screen calls hireSailors() and getSailorHireCost().
  Remove the temporary "Hire sailors" port button only after the tavern hiring works
  (keep the port screen at 4 buttons: Market, Tavern, Shipyard if present, Leave).
- Sailors available: each port has a pool of sailors that depends on port size and refills
  slowly over days; hiring takes from the pool. Store the pool in the game state.
- Credit: keep the existing rule (at 0 gold you can hire on credit up to MIN_CREW_TO_SAIL /
  MIN_CREW_TO_FIGHT). Show the current debt in the tavern; add "Repay debt" if you have gold.
  Taverns in hostile-faction ports refuse credit.
- Rumours: 1-2 short rumours per visit from a RUMOURS list in STRINGS (el/en), e.g. which port
  pays well for a good, or that Ottoman galleys were seen near an island. Some rumours are true
  and actually match current prices or encounter chances.
- Tavern screen in the old-book style, using CONFIG.HUD_SCALE rules for sizes.
Test: hire with gold, hire on credit at 0 gold, repay debt, pool empties and refills,
hostile port refuses credit, the old port button is gone, rumours show in both languages.

## 4E. Captain's log and reputation panel
A panel (key J, or a button on the port screen) showing: days at sea, gold, ship and crew,
cargo, and reputation with each faction (Venice, Ottomans, corsairs, Maniots, Knights of Malta)
as a bar from hostile to friendly. Show your Venetian letter of marque and what it allows
(attacking Ottomans and corsairs). Ports of hostile factions charge more and may refuse entry
if reputation is very low.
