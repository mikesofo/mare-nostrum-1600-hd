# Step 6: the whole of Europe (390 ports, 36 rivers), drawn exactly like the current map

Goal: a much bigger world, but the map must LOOK THE SAME as now: same MAP_SCALE (zoom), same
land/sea/coast drawing, same colours, fonts, ship and HUD sizes. Only the world gets bigger.

Before starting (Konsole, once):
```bash
cd ~/Projects/mare-nostrum-1600
unzip -o ~/Downloads/europe-map-data.zip      # the zip already contains the docs/ folder
python3 docs/insert-map-europe.py
git add -A && git commit -m "Embed Europe map data (390 ports, 36 rivers)"
```
Look at docs/map-preview-europe.png and docs/map-preview-rivers.png.

Rules for every part: follow AGENTS.md. Use the section markers; read only what you need.
Never read the FONTS, MAP DATA or TERRAIN DATA blocks. Small edits only; never rewrite the whole file.
Check the console, frame rate and that sailing, trading, battles, tavern, treasure maps and
saving work. Do not start a server. Commit each part: "Step 6X: ...".

## The new MAP_DATA (do not read the block; this is its format)
- bbox [-12.0, 29.5, 42.5, 66.5]: Atlantic and Morocco to the Caucasus, Sahara edge to Lapland.
- projection: Mercator. pxPerDegLon = CONFIG.MAP_SCALE * 0.788.
  x = (lon - bbox[0]) * pxPerDegLon
  y = (mercY(bbox[3]) - mercY(lat)) * pxPerDegLon * 180/PI, mercY(lat) = ln(tan(PI/4 + lat*PI/360)).
  At 38N this gives exactly the current look. World at MAP_SCALE 360: about 15,500 x 16,800 px.
- coast: land polygons [[lon,lat],...] (decoded automatically when the page loads).
- rivers: {id:{en, el, pts}} 36 navigable rivers of c.1600, pts from upstream to the mouth:
  danube, danube_kilia, po, mincio (Mantua), panaro (Modena), ticino (Pavia), adige (Verona),
  brenta (Padua), arno (Pisa, Florence), tiber (Rome), rhone (Arles, Avignon, Lyon),
  guadalquivir (Seville), tagus (Santarém), ebro (Tortosa), garonne (Bordeaux, Toulouse),
  loire (Nantes, Saumur, Tours, Blois, Orléans), seine (Rouen, Paris), thames (London),
  scheldt (Antwerp, Ghent), meuse (Maastricht, Liège), rhine (Rotterdam, Nijmegen, Cologne,
  Mainz, Strasbourg, Basel), merwede (Dordrecht), main (Frankfurt), weser (Bremen),
  elbe (Hamburg, Magdeburg, Dresden), vltava (Prague), oder (Stettin, Frankfurt/Oder, Breslau),
  vistula (Toruń, Warsaw, Kraków), neman (Kaunas), dniester (Akkerman, Bender),
  dnieper (Zaporozhian Sich, Kiev), don (Azak, Razdory), evros (Edirne), bojana (Scutari),
  nile (Rosetta, Cairo), nile_damietta (Damietta).
  Tributaries (main, vltava, meuse, merwede, mincio, panaro, ticino) end ON their parent river,
  so a river can be entered from another river. All others end in open sea.
- channels: {id:{en, el, pts}} 19 water corridors counted as SEA (any ship may use them): 12 short
  estuary channels (Ferrol, Chester, Kiel, Königsberg, Stockholm, ...), the Oslofjord, and the 6 narrow
  straits (Bosporus, Dardanelles, Kerch, Messina, Øresund, Euripus) so they stay open on the 8 px grid.
  River mouths continue down their estuaries to open sea. Checked: every port reachable on the
  game's own 8 px collision grid.
- ports: 390 ports {en, el, owner, town, anchor, river?}. River ports have river = river id and
  their anchor lies on the river line.
- owners: 32 rulers around 1600 (new: Cossacks, Swiss Confederacy) (see 6C for how they become game factions).
- Already done in the data: every port is reachable by water from Candia (checked); the Zuiderzee
  is restored to its 1600 shape; the Bosporus, Dardanelles, Kerch, Øresund, Messina and Euripus
  straits are slightly widened so ships fit.

## 6A. Projection, world size, tiles
- Replace the old equirectangular projection with the Mercator formulas above (one shared
  lonLatToWorld / worldToLonLat pair used everywhere: map, ports, treasure sites, minimap).
- Keep MAP_SCALE, the land drawing style and all sizes exactly as now.
- Speed correction: ship speed in px per tick multiplied by cos(38deg)/cos(lat) at the ship's
  latitude, so real travel times stay right (northern seas look bigger but are not slower).
  Wind and waves unchanged.
- Tiled land cache (e.g. 1024 x 1024 px tiles) built lazily near the camera, far tiles dropped;
  land collision grid built per tile the same way. Never build the whole world at once.
- Bump SAVE_VERSION. The game still starts in Candia in 1600.
- Treasure sites (step 5E) are picked from the new coast (keep them in reachable waters).

## 6B. Rivers and channels
- Draw rivers and channels as water in the existing style (narrow, softer blue-grey, a thin
  darker bank line), on top of the land tiles. Width: CONFIG.RIVER_WIDTH_PX (start 14 px at
  MAP_SCALE 360); channels use the same width.
- Navigation: a point is water if it is sea OR within RIVER_WIDTH_PX/2 of a river/channel line.
  Add this to the collision grid when tiles are built.
- Only small ships may enter rivers (fusta, galiot, brigantine; CONFIG.RIVER_SHIPS). Bigger ships
  stop with a message (STRINGS el/en). Exception: downstream of river.seaBelow the river counts as
  sea, so any ship can reach the seaports on estuaries (Seville, Lisbon's Tagus, Bordeaux, Nantes,
  Rouen, London, Antwerp, Rotterdam, Dordrecht, Bremen, Hamburg, Stettin, Azak, Akkerman, Galați,
  Izmail, Rosetta, Damietta, Arles, Tortosa, Santarém).
- River current: CONFIG.RIVER_CURRENT (start 0.25 of normal speed): slower upstream, faster
  downstream. Wind matters less on rivers (CONFIG.RIVER_WIND_FACTOR 0.4); galleys can row.
- No sea battles on rivers; river encounters are toll posts or bandits (simple text events).
- Minimap and chart view show rivers.

## 6C. All 390 ports and the factions
- Generate PORTS from MAP_DATA.ports. Keep the hand-made data (goods, sizes, flavour) of the
  existing ports; for new ports add size, goods, garrison and a one-line flavour text (el/en)
  by region. Region goods hints:
  Atlantic Iberia: wine, salt, olive oil, wool, sugar and spices re-exported from Lisbon/Seville.
  France: wine (Bordeaux), salt (Brittany), cloth, grain. England/Scotland/Ireland: wool, cloth,
  tin, coal (Newcastle), fish, hides. Low Countries: cloth, herring, spices, books, banking
  (Amsterdam, Antwerp). Hansa and Baltic: grain (Danzig, Riga, Königsberg), timber, tar, hemp,
  furs, amber, iron and copper (Sweden). Norway: timber, stockfish (Bergen). Black Sea: grain,
  slaves-not-for-sale, hides, wax, caviar, salt. Danube: grain, cattle, wine, salt, hides.
  Po valley: silk, cheese (Parma/Piacenza), rice, cloth (Mantua), arms (Milan via Pavia).
  Rhine/Main: wine, books (Frankfurt fair), arms, cloth. Elbe/Prague: silver, glass, linen.
  Vistula/Neman/Dnieper: grain, timber, furs, wax, potash. Seine/Loire/Rhône: luxury cloth,
  wine, silk (Lyon), Papal coin (Avignon). Seville: New World silver, sugar, dyes. Cairo: spices,
  coffee, sugar, linen. Rome: relics, art, Papal favours. Florence: cloth, banking, art.
  Morocco: sugar, leather, wax, horses. Use the existing goods list; add new goods only if needed
  (e.g. herring, furs, timber/tar, amber, tin, wool, caviar) with el/en names.
- Factions: keep MAP_DATA owner names as port owners, and group them into game factions
  (FACTIONS in DATA, each with a flag colour from PALETTE and an overlord if any):
  Venice; Ottoman Empire (vassals: Crimean Khanate, Wallachia-Moldavia in revolt in 1600);
  Barbary regencies; Morocco; Spain (incl. Portugal, Naples, Sicily, Sardinia, Milan, the
  Spanish Netherlands); France; England; Scotland; Dutch Republic; Holy Roman Empire and
  Habsburg Austria (one faction); Hanseatic League; Denmark-Norway; Sweden; Poland-Lithuania
  (vassal: Duchy of Prussia); Genoa; Savoy; Tuscany; Papal States; Italian duchies (Mantua,
  Parma, Modena); Ragusa; Knights of Malta; Maniots; Corsairs (Uskoks); Georgian principalities;
  Cossacks (Zaporozhian and Don: river raiders on the Black Sea, enemies of Ottomans and Crimea,
  nominally Polish/Muscovite subjects); Swiss Confederacy (neutral, trade only).
- Reputation bars and the captain's log list factions the player has met (not all 25 at once).

## 6D. Balance and navigation for a huge sea
- Sailing times (approx.): Candia to Venice 12-16 days; Candia to Alexandria 4-6; Venice to
  Lisbon 30-40; Lisbon to London 12-16; London to Danzig 15-20; Vienna to the Danube mouth by
  river 15-20. Tune with the speed constants in CONFIG, not MAP_SCALE.
- Food, wages and encounter rates tuned so long voyages need planning and port stops.
- Minimap (M) shows the area around the ship; chart view (C) shows all of Europe with zoom and
  known ports; ports become "known" when visited or heard of in rumours.
- Ship types gain a "seagoing" flag: galleys and fustas are risky in the open Atlantic and
  North Sea (storms damage them more; CONFIG.OPEN_SEA_RISK).

## Test list
- Sail Candia -> Venice -> Ferrara up the Po -> Mantua (Mincio) -> Modena (Panaro) -> back.
- Sail to the Danube mouth, go up to Belgrade, Buda and Vienna with a small ship; a big ship is
  stopped at the mouth.
- Up the Rhine to Cologne and Basel, then up the Main to Frankfurt; up the Seine to Paris; up the
  Thames to London; up the Elbe to Dresden and the Vltava to Prague; up the Guadalquivir to
  Seville; up the Tiber to Rome; up the Nile to Cairo; up the Dnieper to the Sich and Kiev.
- Sail through the Dardanelles and Bosporus to Kaffa and Azov; through Gibraltar to Lisbon,
  London, Amsterdam (Zuiderzee), Hamburg (Elbe), through the Sound to Danzig and Stockholm.
- No sailing through land anywhere; frame rate steady across tile borders.
- The old Aegean area looks exactly as before.


## Terrain (from docs/MAP-EYECANDY.md)
- TERRAIN DATA already covers the whole Europe map; keep it. Build the land tint, mountains,
  hills and vegetation per lazily built tile, exactly as for the Aegean map.
- Draw the depth-coloured SEA canvas with Mercator row strips so the bands line up with the coast.

## Note: Dnieper rapids (optional, fun)
Between Kiev and the Zaporozhian Sich lie the Dnieper rapids. Option: CONFIG.DNIEPER_RAPIDS = true
makes that stretch passable only for the smallest ships, with a small chance of hull damage.
