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

## Test list
- Watch a few years pass: news events change relations; reputations react.
- Get a second letter of marque; attack legally and illegally and compare reactions.
- See a port change hands during a war; help a siege once.
- Finish one mission of each type, including one river mission.
- Pay a Rhine toll and the Sound Toll; a Cossack raid appears in the Black Sea news.

## Added with the river update
- Cossacks (Zaporozhian Sich on the Dnieper, Razdory on the Don): at war with the Ottomans and
  the Crimean Khanate, raid Black Sea coasts in light boats; neutral to Venice; can offer a
  Cossack "letter" (free raiding of Ottoman shipping in the Black Sea, but Ottoman ports refuse you).
- Swiss Confederacy (Basel): always neutral, good place to sell arms and buy cheese and cloth.
- Avignon is Papal territory inside France; Rome and Avignon share Papal States reputation.
