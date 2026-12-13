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
- Debug (#debug): a free Shift+key (Shift+Y and Shift+Z are taken since FIX-2; check with rg) jumps the game year +10 to check growth (Smyrna, Amsterdam,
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
- Graphics follow-up (from G8c1): once the assault is playable, one detail pass on the battle
  fortresses (fuller courtyards and buildings, bigger fires, bigger white flag at damage 3).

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
- Debug (#debug): Shift+I already opens the G8c2 art viewer; 7H turns it into the real scene.
- Town layout (from G8c2): replace the straight grid with an organic c.1600 layout: winding
  narrow alleys, irregular blocks, dead ends, steps, small squares, arches/covered passages;
  hiding spots (dark doorways, carts, barrels) placed along patrol routes. Tune it together
  with the detection rules. Bake the town during a short "landing at night" transition
  (bake measured at 125 ms village / 205 ms town / 300 ms city) so it never shows as a
  freeze; for cities pre-bake when the ship approaches the port at night.
- Guard sight cone visibility follows difficulty (G8C2_CONE_VIS from G8c2 fix 3):
  easy 1.0, normal 0.6, hard 0.25, hardest 0 (no cone, only the guard's lantern pool and
  the alert "?" / "!" icon). Hook it to the real difficulty setting.
- Duel AI retune with difficulty (DUEL-AI commits 30dbba9, 8d3ed22): DUEL_AI_READ_BASE was
  raised to 0.80 to hit the spam targets, so changing height barely helps, and famous captains
  (66%) feel almost like normal ones (68%). When difficulty is built: lower READ_BASE to
  0.45-0.55, compensate with fatigue (DUEL_CHAIN_*) and DUEL_BLOCKED_OPEN_MS, and scale
  DUEL_AI_SKILL by difficulty. Re-run duelSimRun; targets on normal: spam <= 25%,
  mixed 60-75% vs normal, 40-55% vs famous, 80-90% vs merchant. 7I bounty hunters get
  their own aiSkill (about famous).

- Difficulty setting (built in 7H-2): EASY / NORMAL / HARD / HARDEST, chosen at new game and
  changeable later (in port), saved. Score multiplier 0.5 / 1.0 / 1.5 / 2.0 (time-weighted
  average if changed; used by the end-of-career score in 9D). 7H-2 hooks the guard cone and
  detection to it; the later difficulty step hooks the duel AI, battles, prices and storms.

## 7I. Bounty, state fleets and hunters
Consequences for attacking a nation's ships and towns. Builds on 7A (relations), 7B (letters of
marque), 7F (assaults), 7G (player fleet), 7H (sneaking in) and the existing escorts in battle.

### Bounty per nation
- Each nation keeps `bounty[playerId]` in gold. Added on: attacking its ship +100 x ship size,
  sinking +200 x size, capturing +150 x size, sacking a town 40 x pop(k), capturing a town
  x2 of that, attacking its fleet (see below) +500 per warship. Letter of marque from an enemy
  of that nation halves the gain (it is "legal" war), but never to zero.
- Bounty is active when relation <= -30 or bounty >= 500. Announced in taverns of that nation
  and its allies: "Η Ισπανία επικηρύσσει τον καπετάνιο σου για 2.000 δουκάτα" (STRINGS el/en).
- Decay: -10% per year without new offences. Amnesty: the governor of that nation removes it
  for 50% of the bounty (needs relation > -60, otherwise only through 7H secret letters/bribe).
  A peace treaty between your nation and theirs (7A) cuts the bounty by 75%.
- Effects in that nation's ports: guards recognise you (7H detection +25% per 1,000, max +75%),
  harbour fees x2, and with bounty >= 2,000 a bounty hunter may challenge you in the tavern
  (duel, 7H guard duel rules, win = his purse 10% of the bounty).
- The player can also claim bounties: famous pirates/captains of other nations carry a
  bounty; sinking or capturing them pays it at any port of the nation that set it.

### State fleets (historical, c.1600)
Each nation has a navy strength 0-100 (warships available), regrowing +5/year, lost warships
reduce it. Nations with 0 send no patrols, only hunters. Patrol = 1-3 warships (+ escorts as
in G8c1), led by a named commander; the main fleet (5-8 warships) only for bounty >= 5,000 and
only for the big navies. Commanders use the historical title; the named people below appear
in the years shown, after that a generated name with the same title.

| Nation | Fleet / command (c.1600) | Base | Ships | Strength |
| :--- | :--- | :--- | :--- | ---: |
| Venice | Capitano del Golfo (7-12 galleys, Ionian/Adriatic patrol, based at Corfu); Capitano contro Uscocchi (2 light galleys + fuste, N Adriatic, hunts Uskoks); Provveditore Generale da Mar for the main fleet | Corfu, Venice, Candia | galleys, fuste, galeass (main fleet) | 85 |
| Ottoman | Kapudan Pasha (Kaptan-ı Derya), imperial fleet sails each spring from the Tersane-i Amire, Istanbul; Cigalazade Yusuf Sinan Pasha 1599-1604, Derviş Pasha from 1604 | Istanbul, Gallipoli, Rhodes | galleys, galliots, mahonas | 95 |
| Spain | Squadrons: Galleys of Spain, Naples, Sicily (and Genoa under contract), Captain General of the Sea Gian Andrea Doria until 1601 (then vacant); Count of Santa Gadea, captain general of the Galleys of Spain c.1600; Atlantic: Armada del Mar Océano | Cartagena, Naples, Messina, Cádiz/Lisbon | galleys; galleons in the Atlantic | 90 |
| Genoa | Galleys of Genoa (Doria, Carlo Doria contractor in 1602) serving Spain | Genoa | galleys | 35 |
| Knights of Malta | General of the Galleys (elected, changed every 2 years); flagship "Capitana" + Padrona + San Giovanni etc., 5 galleys (4-7) | Malta | galleys, black Capitana after 1625 | 30 |
| Tuscany | Galleys of the Order of St Stephen, admiral Jacopo Inghirami (raids 1605 Preveza, 1607 Bona); 1604: 6 galleys, 3 bertoni, 1 galleon, 1 galleass | Livorno | galleys, bertoni | 30 |
| France | Galleys of France, Général des galères (check name for 1600) | Marseille, Toulon | galleys | 40 |
| England | Navy Royal, Lord High Admiral Charles Howard, Earl of Nottingham (1585-1619) | Chatham, Plymouth | galleons, pinnaces | 60 |
| Dutch Republic | States Navy, 5 admiralties: Maas (Rotterdam), Amsterdam, Zeeland (Middelburg), Noorderkwartier (Hoorn/Enkhuizen), Friesland (Dokkum) | per admiralty | warships, armed fluyts | 65 |
| Denmark-Norway | Royal navy of Christian IV (Sound toll guard) | Copenhagen | warships | 45 |
| Sweden | Royal Swedish navy | Stockholm | warships | 35 |
| Hansa | "Friedeschiffe" (peace ships) / convoy ships from Lübeck | Lübeck, Danzig | armed hulks, bojers | 20 |
| Poland-Lithuania | almost none in 1600 (royal fleet only from the 1620s) | Danzig | - | 5 |
| Barbary states | Ta'ifa of the Raïs, led by the Kapudan Raïs ("General of the galleys of Algiers"); also Tunis, Tripoli | Algiers, Tunis, Tripoli | galliots, xebecs; tall ships after c.1607 (Simon Danser) | 60 |
| Maniots | none (raiders), only hunters | - | - | 0 |
| Uskoks | none (raiders), only hunters | - | - | 0 |

### Campaign season
- Galley fleets (Mediterranean) sail spring to autumn (April-October); in winter they stay in
  port, patrols drop to 20%. Sailing fleets (Atlantic, North Sea, Baltic) patrol all year but
  less in winter storms. Barbary raïs: all year, peak in summer.
- The Ottoman main fleet leaves Istanbul each spring and tours the Aegean (collects taxes,
  hunts corsairs): with bounty >= 5,000 it heads for your last known area.

### How they find you
- No omniscience: patrols move toward "last seen" points (port visits, battles, sightings by
  merchants, tavern rumours), with 1-3 days delay. A sighting decays after ~10 days.
- Hunters (private, named, with portrait): spawned when bounty >= 1,000, 1 per 2,000 (max 3
  per nation), better ship and crew than average, scale with bounty and your rank. They go
  where the navy cannot (other nations' waters, hideouts).
- Win vs warships: fame + loot, their navy strength drops, bounty x1.5. Capturing a fleet
  commander is a big event (ransom 2,000-5,000 or exchange for amnesty).

### Debug and tests
- #debug: Shift+key (free one, check with rg) adds +1,000 bounty for the nation of the nearest
  port; another shows patrol routes/last-seen points on the chart.
- Tests: bounty never negative; amnesty price correct; patrols stay in port in winter (galleys);
  no patrol spawns for nations with strength 0; hunters never spawn inside a port; navy
  regrowth capped at 100.

Sources for the fleet names: Captain of the Gulf (https://en.wikipedia.org/wiki/Captain_of_the_Gulf),
Adriatic squadrons (https://hrcak.srce.hr/file/167349), Kapudan Pashas
(https://en.wikipedia.org/wiki/List_of_Kapudan_Pashas), Spanish galley squadrons and Doria
(https://brill.com/display/book/9789004413290/BP000002.xml), Malta General of the Galleys
(https://www.um.edu.mt/library/oar/bitstream/123456789/37977/1/5.pdf), Order of St Stephen
(https://en.wikipedia.org/wiki/Grand_Duchy_of_Tuscany), Dutch admiralties
(https://en.wikipedia.org/wiki/Dutch_States_Navy), Ta'ifa of the Raïs
(https://en.wikipedia.org/wiki/Corsairs_of_Algiers).

## Balance bug found in G10b (FIXED in 58ba62c, keep the test)
- Market arbitrage: with the Merchant specialty the sell price can be higher than the buy
  price for the same good in the same port (seen in Candia, day 1: grain buy 17 / sell 18,
  oil 15 / 16, silk 67 / 70). Buy and sell at once = free gold. Rule: after all modifiers
  (specialty, relation, rank, demand), sell price must stay at least 1 (or ~5%) below the
  buy price in the same port. Add a check in the test list.

## Test list
- Watch a few years pass: news events change relations; reputations react.
- Get a second letter of marque; attack legally and illegally and compare reactions.
- See a port change hands during a war; help a siege once.
- Finish one mission of each type, including one river mission.
- Pay a Rhine toll and the Sound Toll; a Cossack raid appears in the Black Sea news.
- Jump to 1640 with the year-jump debug key: Smyrna and Amsterdam are much bigger, Venice smaller after the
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
