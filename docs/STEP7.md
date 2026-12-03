# Step 7: factions, wars and letters of marque

Rules for every part: follow AGENTS.md. Use the section markers; read only what you need.
Never read the FONTS or MAP DATA blocks. Small edits only. All tuning in CONFIG, all text in
STRINGS el/en. Save and load everything new. Check the console; do not start a server.
Commit each part: "Step 7X: ...".

Historical note for flavour (not strict rules) - the situation around 1600:
- Venice at peace with the Ottomans since 1573; its navy fights Barbary corsairs and the Uskoks.
- The Habsburg-Ottoman "Long War" (1593-1606) in Hungary; on the Danube, Buda is Ottoman while
  Esztergom, Komárom, Vienna and Pressburg are Habsburg. Michael the Brave of Wallachia has
  risen against the Ottomans and briefly united Wallachia, Transylvania and Moldavia (1600).
- Spain, Malta and Tuscany raid Ottoman shipping; Barbary corsairs raid Christian coasts.
- The Anglo-Spanish War (1585-1604) is still on; the Dutch Republic fights Spain (Eighty Years'
  War; Ostend besieged 1601-1604); Dunkirk privateers prey on Dutch and English shipping.
- France and Spain at peace since 1598 (Vervins); France and Savoy at war in 1600-1601.
- Sweden and Poland-Lithuania go to war in 1600 over Livonia (Riga, Reval, Pernau).
- Denmark-Norway charges the Sound Toll at Elsinore on every ship entering the Baltic.
The game starts from this situation and lets it change.

## 7A. Relations table and war/peace
- A RELATIONS table between every pair of factions: war, hostile, neutral, peace, alliance.
- Start values from the historical note above.
- Every few months a political event can change one pair: declaration of war, truce, peace
  treaty, alliance. Weighted by history (Spain-Ottoman stays hostile, Ragusa stays neutral,
  Venice-Ottoman peace can break). Events shown as a news panel when entering a port and
  in the captain's log (News tab).

## 7B. Letters of marque
- A letter of marque from a faction lists whom you may attack legally (its enemies at war).
- Start with the Venetian letter (corsairs and Uskoks; Ottomans only if Venice is at war).
- Other factions can offer letters in their capitals (Naples or Palermo for Spain, Malta,
  Livorno, Genoa, Tunis for Barbary): requirements by reputation; holding letters from enemies
  of each other is allowed but angers both if discovered.
- Attacking a ship you have no letter against counts as piracy: big reputation loss with
  that faction and its allies, and ports may close to you.
- Letters shown in the captain's log with what they allow.

## 7C. Ports changing hands
- During a war, a strong side can besiege and take an enemy port (small chance each month,
  higher if the player has weakened that side's ships nearby). The port's owner, flag and
  prices change; news panel announces it.
- The player can help a siege: deliver supplies or weapons, or defeat the blockading ships,
  for a large reward and reputation.
- Capitals and great cities never change hands: Venice, Constantinople, Seville and Lisbon (for
  Madrid), Naples, Paris, London, Amsterdam, Copenhagen, Stockholm, Lübeck, Danzig, Vienna,
  Prague (Emperor Rudolf II's court in 1600), Warsaw (Polish court since 1596), Rome, Florence,
  Cairo, Edirne, Malta, Tunis, Algiers, Genoa, Livorno, Ragusa, the Zaporozhian Sich.
- River sieges: river ports can only be besieged by land armies (news events), not by ships;
  the player can still help by bringing supplies up the river.
- River tolls: CONFIG.RIVER_TOLLS. Rhine (about one toll castle per 50 km), Elbe and Danube
  charge a small fee per passage on entering a toll stretch; refusing makes that owner hostile.
- Add the Sound Toll: entering or leaving the Baltic through the Øresund near Elsinore costs a fee unless at war with Denmark-Norway (then Danish ships hunt you there).

## 7D. Missions from governors
- In friendly ports, the governor (port screen) offers one mission at a time: carry a letter
  or goods to another port by a deadline, escort a merchant, hunt a named corsair, break a
  blockade, or bring goods up a river (e.g. salt to Prague, wine to Cologne, grain from
  Warsaw to Danzig, Seville silver to Antwerp). Rewards in gold, reputation and rank progress (Venice).
- Missions use existing systems (sailing, encounters, famous captains, trade).

## 7E. Cities grow and shrink over the years
- Population is not fixed at 1600. CONFIG.POP_KEYS holds keyframes per port (thousands):
  {year: pop}. The year-1600 value is the POP1600 table from the G4a graphics step.
  Between keyframes interpolate linearly by game year; after the last keyframe keep the
  last value. Ports without keyframes keep their POP1600 value (or their tier look).
- Keyframes (sources: Chandler 1987, de Vries 1984, city histories):
  smyrna       1600: 5,  1640: 38,  1660: 65    (tiny town in 1600, boom after the
                                                  French 1619 and English 1621 consulates)
  amsterdam    1600: 48, 1650: 165              (Dutch Golden Age)
  londra       1600: 187, 1650: 410
  parigi       1600: 245, 1650: 455
  lisbona      1600: 100, 1650: 170
  rouen        1600: 65, 1610: 69, 1648: 89
  anversa      1600: 47, 1612: 54, 1620: 66, 1640: 54   (Twelve Years' Truce, then plague)
  livorno      1600: 4,  1650: 12               (free port, grows fast)
  marsiglia    1600: 38, 1650: 66
  genova       1600: 63, 1650: 90, 1656: 90, 1658: 45   (plague of 1656-57 about halved it)
  algeri       1600: 75, 1620: 100              (Moriscos arrive from 1609; corsair heyday)
  siviglia     1600: 126, 1648: 126, 1650: 60   (great plague of 1649)
  napoli       1600: 240, 1630: 300, 1656: 365, 1657: 140, 1688: 187   (plague of 1656
                                                  killed about half the city)
  venezia      1600: 151, 1624: 142, 1633: 102, 1650: 134   (plague of 1630-31)
  palermo      1600: 105, 1650: 129
  valencia     1600: 65, 1650: 52               (expulsion of the Moriscos 1609)
- Sudden drops (plague, fire, expulsion) are announced as news events in the news panel
  and the captain's log (News tab) in the year they happen, e.g. "Plague in Venice" (1630), "Plague in Naples" (1656),
  "The Moriscos expelled from Valencia", "Great fire in Salonichi" (1620).
- Graphics: the population district (houses, extra churches/mosques) is redrawn when a
  port's population changes by 10% or more since its last draw. Keep the same seed so old
  houses stay where they are and new houses are added at the edge. Invalidate only that
  port's getSprite cache entry. Cities that shrink lose houses from the edge.
- If a port changes hands (7C), its district keeps its houses; new buildings follow the
  new owner's culture style.
- Save and load the current population of every port with keyframes.
- Population drives the economy (only for ports that have POP1600 or keyframes; all other
  ports keep today's rules). Always use the CURRENT population, so growth and plague change
  the economy automatically. All numbers in CONFIG:
  - Port size: pop >= 100 -> size 3, 30-99 -> size 2, below 30 -> size 1. Replaces the
    hash/LARGE_PORT_IDS size for these ports, so every system that reads port.size follows.
  - Tavern sailors: pool max = TAVERN_POOL_BASE + round(CONFIG.TAVERN_POOL_PER_SQRT_POP *
    sqrt(pop)), TAVERN_POOL_PER_SQRT_POP: 4 (Constantinople ~114, Venice ~57, Amsterdam ~36,
    Smyrna 1600 ~17). Daily refill also scales with sqrt(pop).
  - Market depth: price change per unit bought or sold = PRICE_STEP / depth, with
    depth = clamp(sqrt(pop / 40), CONFIG.MARKET_DEPTH_MIN 0.6, CONFIG.MARKET_DEPTH_MAX 4).
    Big cities absorb large cargoes with small price moves; small towns move fast.
    Price recovery per day is faster in big cities: PRICE_RECOVERY ^ depth.
  - If markets have stock limits, multiply them by depth too.
  - Plague year in a port: tavern pool x0.5, food and grain prices +30%, and a news warning;
    for CONFIG.PLAGUE_MONTHS (12) the crew may lose a few men (small chance per visit).
  - Port screen shows the population, e.g. "Πληθυσμός: ~151.000" / "Population: ~151,000"
    (STRINGS el/en, rounded to thousands).
- Debug (#debug): Shift+Y jumps the game year +10 to check growth (Smyrna, Amsterdam,
  Livorno) and the plague drops (Venice 1631, Seville 1650).

## 7F. Assaults on towns (player)
- Sea ports only (not river ports, not pirate hideouts). In the port approach the player can
  choose ATTACK TOWN instead of entering (needs a ship with at least CONFIG.ASSAULT_MIN_GUNS 6
  guns, or crew >= half the garrison for a landing-only raid on a town without a fortress).
- Step 1, bombardment: battle screen against the fortress. The fortress is a fixed target on
  the shore that fires back. Fort guns = round(garrison / 10) + 2 * size; fort "hull" =
  garrison * CONFIG.FORT_HULL_PER_MAN (3). The player picks which fleet ship fights (7G).
  Silencing the fort (hull 0) opens the landing; retreating ends the attack (rep loss stays).
- Step 2, landing and assault: player's crew vs remaining garrison (garrison minus losses from
  the bombardment). Outcome by crew ratio with a random factor; if close (ratio 0.8-1.25) the
  assault ends in a duel with the town commander (existing duel system, commander = governor
  portrait from G7). Losing: crew losses, retreat to the ship.
- Result, the player chooses:
  - Sack: gold = CONFIG.SACK_GOLD_PER_POP (40) x population in thousands (min 150), plus part
    of the market stock. The town's population drops 10-20% for CONFIG.SACK_RECOVERY_YEARS (10)
    years (temporary 7E keyframes), owner reputation -40, its allies -15, the port refuses the
    player for 5 years; news event "X sacked by captain Y".
  - Capture: only with a letter of marque from a faction at war with the owner, and never the
    capitals and great cities listed in 7C. The port changes owner to the letter's faction
    (same rules as 7C: flag, prices, district culture), big reputation and rank progress with
    that faction, the old owner may try to retake it (7C siege chance doubled for 2 years).
- Villages (population < 15 or garrison <= 30 and no fortress): a quick raid without
  bombardment, small loot, large reputation loss with the owner (piracy if no letter).
- Debug (#debug): Shift+A opens an assault on the nearest port.

## 7G. Fleet (up to 8 ships)
- The player can own several ships. Max fleet size by rank (or by fame tier when a pirate):
  CONFIG.FLEET_MAX_BY_RANK = [2, 3, 4, 6, 8] (rank 0 .. top rank). Max 8.
- Prizes: after a victory the player chooses KEEP (needs enough crew: at least
  CONFIG.PRIZE_MIN_CREW_FRAC 1/3 of the prize's max crew taken from the fleet) or SELL (at the
  next port, CONFIG.PRIZE_SELL_FRAC 0.5 of the ship price, damaged hulls less).
- Bought ships join the fleet instead of replacing the current one (if the fleet is full,
  the shipyard asks which ship to sell first).
- On the map the fleet sails at the speed of its slowest ship; one ship sprite is shown (the
  flagship), with small escort sprites behind it at close zoom.
- Cargo, provisions and crew are shared across the fleet (capacity = sum of ships). Food use
  scales with total crew.
- Battles: before each battle (and each 7F bombardment) the player chooses which ship fights
  (default: the flagship). Only that ship fights; the others stay out of the battle. If it is
  sunk or taken, the captain escapes to another fleet ship (if any), loses that ship and
  its cargo share; with no other ship the current defeat rules apply.
- The player can set any ship as flagship in port; the flagship is the one drawn on the map.
- Upkeep: wages per crew member as now, plus CONFIG.SHIP_UPKEEP per ship per month by size
  (small 5, medium 12, large 25 ducats); repairs per ship at the shipyard.
- Port: SHIPYARD shows the fleet list (type, hull, guns, crew); actions: repair, sell, set
  flagship, leave in port (laid up: no upkeep except 2 ducats/month, collect later in the same port).
- Save and load the whole fleet.

## 7H. Sneaking into a town
- When a port refuses entry (relation <= CONFIG.HOSTILE_REFUSE_AT, a 7F sack ban, or a
  Cossack letter at an Ottoman port), the notice offers SNEAK IN / SAIL AWAY. Not in pirate
  hideouts (always open) and not in a port where the player is already jailed or wanted
  for 30 days after an alarm (see below).
- The player lands at night on a quiet beach outside the town with the captain alone.
- Stealth scene (own design, ideas only): a small top-down town at night built from the
  port's culture (streets, walls, squares; size by population tier). The captain moves with
  the arrow keys / WASD; Shift = creep (slower, harder to see). Guards walk fixed patrol
  routes with lanterns; their sight is a cone (longer in lit squares, shorter in alleys and
  shadows). Stand still in shadow = almost invisible. Doors of the TAVERN, the SMUGGLER
  (market back door) and the GOVERNOR'S house are marked; the beach is the exit.
- Detection: a meter fills while the captain is inside a guard's cone (faster when close,
  in lantern light, or running). Full meter = the guard challenges him -> duel with the
  guard (existing duel system; guard stamina and skill CONFIG.GUARD_DUEL_MOD 0.7 of a normal
  captain; after the first alarm a sergeant with full stats).
  - Win: the guard is down, ALARM +1, more guards appear. With ALARM 2 the captain must
    run for the beach (doors locked).
  - Lose: captured. Jail: pay a fine of CONFIG.SNEAK_FINE_FRAC 0.2 of the gold (min 100) and
    lose 3-7 days, or, if he cannot pay, lose 1-2 cargo shares and 10 days; reputation with
    the owner -10. The ship waits off the coast.
- Time: the night has CONFIG.SNEAK_NIGHT_HOURS 3 "hours"; every door visit costs 1. At dawn
  guards double and the doors close; the captain must reach the beach.
- Restricted options inside (sneaked in):
  - Tavern: rumours yes; hire only up to half of the sailor pool at +50% cost (dockside
    rogues); no credit; leader specialty: +25% of the pool.
  - Smuggler instead of market: max CONFIG.SNEAK_MARKET_MAX 20 units per visit (fleet cargo
    from 7G is on the ship: the smuggler sends a boat), buy at x1.3, sell at x0.7;
    merchant specialty: x1.15 / x0.8.
  - Governor: no trade, promotions or new missions; only deliver a secret letter or
    finish a 7D mission meant for this town, or (rarely) a bribe to restore relations to
    just above the refusal level for CONFIG.BRIBE_COST_PER_SIZE (300 x port size).
  - No shipyard, no repairs, no saving inside (the ship is outside the harbour).
- After an alarm the port's guards stay doubled for 30 days and sneaking in again there is
  harder (detection +50%). Fencer specialty: duels as usual (better skill); navigator: knows
  one extra hidden path on the stealth map.
- Debug (#debug): Shift+I starts a sneak-in at the nearest port (check the letter is free).

## Test list
- Watch a few years pass: news events change relations; reputations react.
- Get a second letter of marque; attack legally and illegally and compare reactions.
- See a port change hands during a war; help a siege once.
- Finish one mission of each type, including one river mission.
- Pay a Rhine toll and the Sound Toll; a Cossack raid appears in the Black Sea news.
- Jump to 1640 with Shift+Y: Smyrna and Amsterdam are much bigger, Venice smaller after the
  1630 plague; news events for the drops appeared; save, reload, same sizes.
- Sell the same large cargo in Constantinople and in Smyrna (1600): the price falls much less in
  Constantinople; its tavern has many more sailors. Jump to 1640: Smyrna's tavern and market
  have grown. Venice in 1631: fewer sailors and dearer grain.
- 7F: bombard and sack a small enemy port: fort fires back, landing, sack gold, population
  drops, reputation falls, port refuses entry; capture another one with a letter of marque
  (flag and owner change); try to attack Venice or Constantinople: capture is not offered.
  Raid a village without bombardment. River ports and hideouts show no ATTACK TOWN.
- 7G: keep two prizes, buy a third ship; the fleet slows to the slowest ship; choose a
  different ship for one battle; lose it and continue on another; lay up a ship and collect it;
  save, reload, same fleet.
- 7H: get refused at an enemy port, sneak in, reach the tavern and the smuggler, see the limited
  options; get spotted once, win the guard duel, run to the beach; get caught once and pay the
  fine; check that dawn closes the doors and that the second sneak-in after an alarm is harder.

## Added with the river update
- Cossacks (Zaporozhian Sich on the Dnieper, Razdory on the Don): at war with the Ottomans and
  the Crimean Khanate, raid Black Sea coasts in light boats; neutral to Venice; can offer a
  Cossack "letter" (free raiding of Ottoman shipping in the Black Sea, but Ottoman ports refuse you).
- Swiss Confederacy (Basel): always neutral, good place to sell arms and buy cheese and cloth.
- Avignon is Papal territory inside France; Rome and Avignon share Papal States reputation.
