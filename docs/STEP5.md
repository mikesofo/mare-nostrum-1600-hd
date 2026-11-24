# Step 5: Pirates! features (ranks, ageing, duels, famous captains, treasure maps)

Rules for every part: follow AGENTS.md. Use the section markers; read only what you need.
Never read the FONTS, MAP DATA or TERRAIN DATA blocks. Small, targeted edits only. Reuse existing systems
(CONFIG, STRINGS el/en, HUD_SCALE, old-book style, reputation, captain's log, tavern, save/load).
New state must be saved and loaded (bump SAVE_VERSION once in 5A). Check the console and that
sailing, trading, battles, tavern and saving still work. Do not start a server.
Commit each part: "Step 5X: ...". One line per part: what to test.
All new tuning numbers go into CONFIG; all new text into STRINGS (el and en).

## 5A. Captain: age, health, skills
- The captain starts in 1600 at age 25. Each 365 game days the captain ages one year.
- Health 0-100: drops from wounds (duels, lost battles), recovers slowly in port.
- Skills (each 1-10): Navigation (sailing speed), Gunnery (reload, accuracy), Fencing (duels),
  Trading (better prices), Leadership (crew morale, max crew). Start with a choice of one
  specialty on New Game (title screen), then all start at 3 and the specialty at 6.
- From age 40, skills slowly decline (CONFIG.AGEING_START, CONFIG.AGEING_RATE); health recovers slower.
- Show age, health and skills in the captain's log (J).

## 5B. Ranks and rewards from Venice
- Venetian ranks (STRINGS el/en): Patron (start), Sopracomito, Capitano, Provveditore,
  Capitano Generale da Mar.
- Rank goes up with Venetian reputation and deeds: corsairs defeated, captives freed,
  enemy ships taken. Thresholds in CONFIG.
- A promotion happens when the player visits Candia (later also Venice, Corfu, Zante, Canea)
  after reaching a threshold: a short ceremony screen in the old-book style with a reward
  (gold, a better ship offered at a discount, a land grant that pays income each year).
- Rank shown in the captain's log and on the HUD (small).
- Attacking Venetian or neutral ships lowers Venetian reputation and can cost rank.

## 5C. Duels when boarding
- When ships touch in a sea battle and the player chooses to board, start a duel:
  the player's captain against the enemy captain on a ship deck.
- Simple real-time fencing: keys for high / middle / low attack and high / middle / low parry
  (e.g. Q/A/Z attack, E/D/C parry, or arrow keys + Space). Correct parry blocks; a hit pushes
  the opponent back toward the rail. Pushed off the deck or out of stamina = loss.
- Fencing skill sets speed; the crew ratio after the gun fight gives a small bonus (more crew,
  the enemy captain is tired). Age and health matter.
- Win: capture the ship, its cargo and gold, some crew may join. Lose: wounded, lose cargo share,
  the game continues (same rules as losing a battle: never repairs the player).
- Duel screen in the cartoon/arcade ship style, text in the old-book style. Sounds for clashes.

## 5D. Famous captains
- A FAMOUS_CAPTAINS list in DATA: about 8 named captains with faction, ship, home waters,
  strength, reward and a short bio (el/en). Mix historical figures of the time as flavour
  (e.g. an Ottoman reis based at Rhodes, an English renegade sailing from Tunis, a Maltese
  knight, an Uskok captain of Senj, a Maniot chief) with invented ones. Treat them as legends;
  no exact historical claims in the bios.
- They sail their home waters and appear as special encounters (flag + name).
- Tavern rumours sometimes say where one was last seen (true rumours point roughly right).
- Defeating one gives a big reputation change and a trophy listed in the captain's log.
- Defeated captains are gone for good (saved).

## 5E. Treasure maps
- Treasure sites: about 20 hidden sites chosen at New Game on real coastline points from
  window.MAP_DATA.coast (small islands and quiet bays preferred, not inside ports).
  Store sites as lon/lat (never pixels), so saves and maps keep working after the Step 6
  Europe map. Use projectLonLat / worldToLonLat for all conversions.
- A map can be FOUND (captured ships, a defeated famous captain, a rare tavern event) or
  BOUGHT in a tavern from a shady figure. Some bought maps are fakes (CONFIG.FAKE_MAP_CHANCE,
  higher in pirate havens like Milo and Vitylo).
- Each map is drawn as a torn parchment fragment: the real coastline around the site taken
  from MAP_DATA.coast, in sepia ink, with a compass rose, an X, a hint line ("two days east
  of Rodi", "behind the island shaped like a boot") and no port names. Maps can be partial
  (two pieces of one map make it clearer).
- The player keeps maps in the captain's log (a Maps tab) and can view them at sea (key T).
  Check first that T and D are free on the sailing map (D is also a duel parry key, which is
  fine because duels have their own screen); if taken, pick free keys and add them to the help text.
- Digging: sail close to the site and press D: send a landing party (takes half a day,
  small risk of a fight if hostile ports are near). Right spot = treasure (gold, a relic
  with a trade value, sometimes a clue to another map); wrong spot or a fake = nothing.
- The minimap does NOT show treasure sites.

## Test list
- New game with a chosen specialty; skills in the log; age goes up after a year; decline after 40.
- Get promoted in Candia; reward received; rank on the HUD and in the log.
- Board a ship, win and lose a duel; no repair on loss.
- Meet a famous captain from a rumour; defeat them; trophy in the log; they never return.
- Buy a map in Milo (may be fake), find one from a battle, view it with T, dig with D.
- Save, reload, Continue: age, skills, rank, maps, defeated captains all restored.
