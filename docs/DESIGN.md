# Design brief: prototype (Aegean, c. 1600)

## Goal of the prototype
Prove the core loop feels good: sail -> arrive in port -> trade -> fight -> get richer/famous.
NOT in the prototype: duels, land combat, romance, ageing, full diplomacy, the rest of Europe.

## Player
Starts as a Venetian privateer in Candia (Crete), 1600, with a small ship (a fusta or brigantine),
a crew of ~30, some gold, and a Venetian letter of marque against the Ottomans and corsairs.

## Map
- The Aegean: Crete in the south to the Dardanelles in the north, Peloponnese/Euboea in the west,
  Anatolian coast in the east.
- Top-down map drawn in code (canvas): sea, coastlines, islands as polygons, ports as dots.
- Simple fog or "known ports" list is optional.

## Sailing
- Wind with direction and strength that changes slowly. Speed depends on angle to the wind
  (fast on a broad reach, slow upwind).
- Ship types differ in speed, cargo space, cannons, crew.
- Time passes while sailing (days), costing food/wages.

## Ports (about 30)
Each port: name (period name + modern name), x/y, owner faction, size, prosperity,
goods produced (cheap) and wanted (expensive), garrison strength.
Owners below are from memory and MUST be checked (Ask mode can verify) before final use.

| Period name | Modern | Owner c.1600 |
|---|---|---|
| Candia | Heraklion | Venice |
| Canea | Chania | Venice |
| Retimo | Rethymno | Venice |
| Sitia | Sitia | Venice |
| Tine | Tinos | Venice |
| Cerigo | Kythira | Venice |
| Constantinople | Istanbul | Ottoman |
| Gallipoli | Gelibolu | Ottoman |
| Smyrna | Izmir | Ottoman |
| Scio | Chios | Ottoman |
| Rodi | Rhodes | Ottoman |
| Stanchio | Kos | Ottoman |
| Samo | Samos | Ottoman |
| Metelino | Mytilene (Lesbos) | Ottoman |
| Stalimene | Lemnos | Ottoman |
| Salonichi | Thessaloniki | Ottoman |
| Negroponte | Chalkida | Ottoman |
| Porto Leone | Piraeus/Athens | Ottoman |
| Napoli di Romania | Nafplio | Ottoman |
| Malvasia | Monemvasia | Ottoman |
| Nasso | Naxos | Ottoman |
| Andro | Andros | Ottoman |
| Milo | Milos | Ottoman (pirate haven) |
| Paros | Paros | Ottoman |
| Santorini | Thira | Ottoman |
| Vitylo | Oitylo (Mani) | Maniots (independent) |
| Patmos | Patmos | Ottoman (monastery) |
| Tenedo | Bozcaada | Ottoman |
| Cavala | Kavala | Ottoman |
| Volo | Volos | Ottoman |
| Scarpanto | Karpathos | Ottoman |

## Factions in the prototype
Venice, Ottoman Empire, Barbary/independent corsairs, Knights of Malta (raiders passing through),
Maniots. Relations: a simple number per faction (-100..100) that changes with your actions.

## Trade
Goods: grain, wine, olive oil, cheese, silk, spices, timber, cotton, weapons, slaves-not-for-sale
(we do not let the player trade slaves; ransoming captives can come later).
Prices: base price x port modifier x supply/demand, recovering slowly over time.

## Sea battle (one type)
Real-time, top-down: two ships, wind matters, cannons on the sides (broadside), reload time,
hull and crew damage. Win -> capture cargo/gold; lose -> lose cargo and crew, keep the game going.
Encounters: random ships while sailing (merchants, Ottoman galleys, corsairs), flagged by faction.

## Look and sound (decided)
- Look: Cartoon/arcade style with a 256-colour feel, like early-90s VGA arcade games, drawn in code:
  - 1280x720 canvas (720p), scaled to fit the window, keeping 16:9.
  - One fixed 256-colour PALETTE array; all drawing uses only these colours.
  - Bright saturated colours, thick dark outlines, chunky rounded shapes.
  - System sans-serif text with Greek and Latin support (e.g. "DejaVu Sans", sans-serif); no web fonts or external files.
  - Short arcade sound effects with the Web Audio API (sail up/down, arriving at a port), with a mute key (M).
- Language: Greek and English, with a toggle (key L and a menu option), remembered in localStorage.
  - All in-game text in one STRINGS object: STRINGS.el and STRINGS.en. No hard-coded text in logic.
  - Port names: period name plus modern Greek name where one exists (e.g. Candia / Ηράκλειο).
  - Default language: Greek.
