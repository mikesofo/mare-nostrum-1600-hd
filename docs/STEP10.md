# Step 10. Navigation, difficulty and markets

Own design, ideas only (no code from Sid Meier's Pirates!). Four prompts: 10-1 markets (+ leftovers),
10-2 dead reckoning and land fixes, 10-3 instruments and the noon-sun minigame, 10-4 difficulty
hooks and the duel AI retune. All tuning in CONFIG, all text in STRINGS el + en.

## 10-0. Leftovers from 7I-2
- Hunter name label on the map ("Ρομπέρ Φάλκο") uses a big orange outlined font: use the same
  old-book label style as the other map labels, with a small hunter mark.
- Captured commander: no double titles ("Ο Καπουδάν Μπέης Μεχμέτ Ρέις"). Name + one title.
- Amnesty line in the captured-commander modal: el "Ανταλλαγή: οι Οθωμανοί σβήνουν την
  επικήρυξή σου και οι σχέσεις ανεβαίνουν τουλάχιστον στο -29." (faction forms from the helpers).

## 10A. Markets: each port sells its own goods (10-1)
- Today every market lists all 21 goods (Smyrna shows caviar, books, amber with stock 11).
- New rule per port:
  - produced goods: high stock, low price;
  - wanted goods: low or no stock, high price when selling;
  - regional goods: a few goods of nearby producers (same region / trade route), medium stock;
  - trade hubs stock most goods (Venice, Constantinople, Smyrna, Alexandria, Genoa, Livorno,
    Marseille, Seville, Lisbon, Amsterdam, Antwerp, London, Hamburg, Lübeck, Danzig; check ids);
  - goods not stocked can still be SOLD anywhere (lower price if not wanted), but not bought.
- Market and smuggler share the same list (getPortMarketGoods).
- Missions that need a good must pick a port where it can be bought.
- Keep the arbitrage rule. Re-measure the profit of a good trade voyage (was ~350-400 gold for a
  brigantine) and the 7F sack table; keep them in the same range.

## 10B. Dead reckoning and land fixes (10-2)
- state.ship stays the true position. New state.estPos = where the captain believes he is.
- The chart and the minimap draw the ship at estPos, with an uncertainty ellipse (wider east-west:
  longitude was the hard part in 1600). The main map view is unchanged (it shows what you see).
- Drift: while no land is in sight, estPos drifts from the true position; rate by difficulty
  (EASY 0, NORMAL 1, HARD 2, HARDEST 3 x CONFIG.NAV_DRIFT_BASE), by wind/current strength and
  storms (x3), halved for the navigator specialty and by the navigation skill. Latitude error
  grows at ~1/3 of the longitude error.
- Land fix: when coast, a landmark (MAP_LANDMARKS: lighthouses, windmills, fortresses) or a port
  is in sight (daylight range; shorter at night and in fog), estPos snaps to the truth with a log
  line ("Αναγνώρισες το ακρωτήριο ..." / "You recognise the cape ...").
- Port entry always fixes. Saving keeps estPos and the error.
- On EASY nothing changes for the player (no ellipse).

## 10C. Instruments and the noon sun (10-3)
- Instruments (bought in ports, one owned at a time, upgrade by selling the old one):
  - mariner's astrolabe (start; all Mediterranean ports): error +-1.5 deg;
  - cross-staff / Jacob's staff (Iberian, Italian, Dutch ports): +-1.0 deg, harder against glare;
  - backstaff / Davis quadrant (invented 1594; English and Dutch ports): +-0.5 deg, no glare.
- Noon sight: around noon (day phase) a free key starts a short minigame: the sun rises on its arc;
  the player keeps the instrument's sight on the sun and presses at the highest point. Timing error
  + instrument error + skill give the measured altitude; latitude = 90 - altitude + declination
  (show a small "Regimiento" declination line for the day). The result corrects estPos latitude
  only (never longitude). Not possible with heavy cloud, fog or storm; once per day.
- Navigator specialty: smaller error and a second try.

## 10D. Difficulty hooks and duel AI retune (10-4)
- getDifficulty() hooks (CONFIG tables per level):
  - battles: enemy reload and accuracy;
  - prices: buy/sell spread;
  - storms: frequency and damage;
  - crew: morale loss and food use;
  - patrols/hunters (7I): spawn rate and skill.
- Duel AI retune (from STEP7 notes): DUEL_AI_READ_BASE 0.80 -> 0.45-0.55, compensate with fatigue
  (DUEL_CHAIN_*) and DUEL_BLOCKED_OPEN_MS, scale DUEL_AI_SKILL by difficulty. Re-run duelSimRun.
  Targets on NORMAL: spam <= 25%, mixed 60-75% vs normal captains, 40-55% vs famous, 80-90% vs
  merchants; 7I hunters about famous. Print the table for all 4 levels.
