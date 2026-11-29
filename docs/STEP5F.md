# Step 5F: Choose your nation and home harbour (full package)

Do this after 5E. AGENTS: do not read the FONTS, MAP DATA or TERRAIN DATA blocks; use
`window.MAP_DATA`. PALETTE stays exactly 256. Default stays Venice / Candia, Greek UI.
Bump SAVE_VERSION 4 -> 5; old saves load as Venice (migration: nation = "venice").

The map data was updated first (docs/map-data-europe.html, embed with
`python3 docs/insert-map-europe.py`): 401 ports. New: Porto Kagio and Kardamyli (Maniots),
and 9 pirate hideouts with `hideout:true` (see 5F-4). All reachable by ship (checked).

## 5F-1. Nation data (CONFIG.NATIONS)

One entry per nation: id, faction (the MAP_DATA owner string), name el/en, flag colours,
home harbours (port ids, first = default), starting ship, perk, rank ladder (5 titles el/en),
starting relations, and whether it is a crown (governor promotions) or a pirate clan.

| id | faction (owner) | Home harbours (port ids) | Start ship | Perk | Type |
|---|---|---|---|---|---|
| venice | Venice | candia, venezia, zante, corfu | brigantine (as now) | +10% prices for Venetian goods sold in Venetian ports | crown |
| spain | Spain | siviglia, barcellona, napoli, palermo | galleon (small, slow, strong hull) | +15% hull | crown |
| france | France | marsiglia, tolone, la_rochelle, saint_malo | pinnace | +1 gunnery | crown |
| england | England | londra, plymouth, bristol | pinnace (fast) | +10% speed close-hauled | crown |
| dutch | Dutch Republic | amsterdam, rotterdam, flessinga | fluyt (big cargo, few guns) | -10% buy prices everywhere | crown |
| ottoman | Ottoman | constantinople, smyrna, alessandria | galley (oars, big crew) | +20% crew limit | crown |
| genoa | Genoa | genova, bastia | galley | +10% loans/banking: start gold +50% | crown |
| malta | Knights of Malta | malta | galley | +1 fencing | crown (Order) |
| tuscany | Tuscany | livorno, portoferraio | galley | Livorno free port: no tax there | crown (Order) |
| barbary | Barbary | algeri, tunis, tripoli | fusta/galliot | +25% ransom and loot | pirate |
| denmark | Denmark-Norway | copenaghen, bergen, christiania, malmo | pinnace | no Sound Toll; collects a share in 7 | crown |
| sweden | Sweden | stoccolma, kalmar, reval, lodose | pinnace | +1 leadership | crown |
| hansa | Hanseatic League | lubecca, amburgo, rostock, stralsund | fluyt/hulk | +15% sell prices in Hansa ports | crown (city league) |
| poland | Poland-Lithuania | danzica, riga | fluyt/hulk | grain sells +20% | crown |
| maniots | Maniots | vitylo, porto_kagio, kardamyli | galliot (fast, big crew, few guns) | +1 fencing, crew morale | pirate clan |
| uskoks | Corsairs | segna | light galliot, shallow | +20% speed in the Adriatic, can hide in hideouts | pirate clan |

Use the existing ship types in CONFIG; if a type is missing (fluyt, galliot, hulk, small
galleon), add it with simple numbers next to the existing ones. Balance: no start ship may be
stronger in battle than the Venetian brigantine plus 20%.

Starting relations: own faction +50; allies of 1600 +20 (e.g. Spain-Genoa-Malta-Tuscany,
Venice-Dutch, England-Dutch, Maniots-Spain, Ottoman-Barbary, France-Ottoman); war enemies -40
(Spain-England, Spain-Dutch, Ottoman-Venice skirmish -20, Sweden-Poland, Barbary-all Christians,
Uskoks-Ottoman and Uskoks-Venice); everyone else 0. Keep it in one table in CONFIG.

## 5F-2. Rank ladders (STRINGS el/en)

Crowns promote through governors in their own home harbours (same rules as 5B: reputation
and deeds, ceremony on visit). Pirate clans have no governor: rank comes from fame (loot,
famous captains beaten, ships taken) and is granted on any visit to a home harbour.

| Nation | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Venice | (as 5B) | | | | |
| Spain | Alférez / Αλφέρεθ | Capitán de mar / Καπιτάν ντε μαρ | Almirante / Αλμιράντε | Capitán General / Γενικός Καπιτάν | Grande de España / Γκράντε της Ισπανίας |
| France | Enseigne / Ανσένιο | Capitaine / Καπιτέν | Chef d'escadre / Αρχηγός μοίρας | Lieutenant général / Αντιστράτηγος | Amiral du Levant / Ναύαρχος της Ανατολής |
| England | Master / Μάστερ | Captain / Κάπτεν | Rear-Admiral / Υποναύαρχος | Vice-Admiral / Αντιναύαρχος | Sir & Admiral / Σερ και Ναύαρχος |
| Dutch | Schipper / Σχίπερ | Kapitein / Καπιτέιν | Schout-bij-nacht / Σχάουτ-μπάι-ναχτ | Vice-admiraal / Αντιναύαρχος | Luitenant-admiraal / Λόιτεναντ-ναύαρχος |
| Ottoman | Reis / Ρεΐς | Kapudan / Καπουδάν | Sancak Beyi / Σαντζάκμπεης | Beylerbeyi / Μπεηλέρμπεης | Kapudan Pasha / Καπουδάν Πασάς |
| Genoa | Padrone / Παντρόνε | Capitano / Καπιτάνο | Governatore delle galee / Κυβερνήτης των γαλέρων | Ammiraglio / Αμιράλιο | Patrizio del Libro d'Oro / Πατρίκιος της Χρυσής Βίβλου |
| Malta | Cavaliere / Ιππότης | Capitano di galera / Καπετάνιος γαλέρας | Capitano Generale / Γενικός Καπετάνιος | Ammiraglio dell'Ordine / Ναύαρχος του Τάγματος | Gran Croce / Μεγαλόσταυρος |
| Tuscany | Milite / Μίλιτε | Cavaliere di S. Stefano / Ιππότης του Αγ. Στεφάνου | Capitano / Καπιτάνο | Ammiraglio / Αμιράλιο | Gran Priore / Μέγας Πρίορας |
| Barbary | Levend / Λεβέντης | Reis / Ρεΐς | Taifa Reisi / Ταϊφά Ρεΐσης | Kapudan / Καπουδάν | Pasha / Πασάς |
| Denmark-Norway | Skipper / Σκίπερ | Kaptajn / Κάπταϊν | Kommandør / Κομαντέρ | Admiral / Ναύαρχος | Rigsadmiral / Ναύαρχος του Βασιλείου |
| Sweden | Skeppare / Σεπάρε | Kapten / Κάπτεν | Major vid flottan / Ταγματάρχης του στόλου | Amiral / Ναύαρχος | Riksamiral / Ναύαρχος του Βασιλείου |
| Hansa | Schiffer / Σίφερ | Kapitän / Καπιτέν | Admiral der Hanse / Ναύαρχος της Χάνσας | Ratsherr / Δημοτικός σύμβουλος | Bürgermeister / Δήμαρχος |
| Poland-Lithuania | Szyper / Σίπερ | Kapitan / Καπιτάν | Admirał / Αντμίραλ | Starosta / Σταρόστας | Kasztelan / Καστελάνος |
| Maniots | Λεβέντης / Leventis | Καπετάνιος / Kapetanios | Πρωτοκαπετάνιος / Protokapetanios | Γενάρχης / Head of the clan | Μπέης της Μάνης / Bey of Mani |
| Uskoks | Uskok / Ουσκόκος | Harambaša / Χαράμπασας | Vojvoda / Βοεβόδας | Vojvoda of Senj / Βοεβόδας της Σένια | Kapetan of Senj / Καπετάνιος της Σένια |

In Greek UI show the Greek form; in English UI the English/original form. Rewards per rank as
5B (gold, ship discount, land grant). Pirate clans: the land grant at rank 4-5 becomes a
tower house (πύργος) for the Maniots, a fortified house in Senj for the Uskoks, a palace in
Algiers/Tunis for Barbary; income each year as in 5B.

## 5F-3. New-game screen

After the title "New game": a parchment screen in the old-book style.
1. Nation list (16 entries, 2 columns, flag + name, arrow keys/mouse). A short line under each:
   type (crown / pirate clan), start ship, perk.
2. Home harbour list for that nation (1-4 entries); a small minimap dot shows where it is.
3. Captain name (keep the existing name entry if any) and "Set sail".
Defaults: Venice, Candia. Esc goes back. All texts el/en. Start year 1600 for all.

## 5F-4. Pirate hideouts and pirate play

Hideouts in MAP_DATA (`hideout:true`, owner "Corsairs"): Sarakiniko, Kleftiko and Kimolos
(Milos group), Naoussa (Paros), Nio (Ios), Leamcon and Crookhaven (West Cork), Lundy,
La Mamora (`from:1604`, absent before 1604).
- Hidden on the chart and minimap until heard of in a tavern rumour or sighted (within view).
- Docking menu: Fence loot (buy any cargo at -30%, sell loot without questions), Recruit
  (rough crew, cheap, lower morale), Basic repairs (to 60% hull max), Rumours. No governor,
  no shipyard, no market for normal trade.
- Pirate-clan players (Maniots, Uskoks, Barbary) treat hideouts as friendly; crown players
  are welcome too but lose 5 reputation with their own crown if seen there.
- Add the hideouts to CONFIG.FAKE_MAP_HAVENS (from 5E): fake treasure maps are common there.
- Dulcigno (Ottoman) and Segna (Corsairs) count as pirate-friendly ports for pirate clans.
- Pirate clans: no letters of marque from crowns (Step 7 can add Spanish letters for
  Maniots); attacking anyone is allowed; fame replaces reputation for ranks.

## 5F-5. Use the nation everywhere

Replace hard-coded Venice/Candia: HUD flag, ship flag colours, governor and ceremony texts
(one short template per nation type: crown/Order/city league/pirate clan, filled with the
nation name and rank title), "home" for promotions, starting relations, famous captains who
are your own faction become neutral rumours instead of targets. Debug: `#debug` Shift+U
cycles nation on the title screen.

## Subtasks (for Plan / Orchestrator)

1. 5F-1 data + SAVE_VERSION 5 + migration. Done when: all 16 nations load, each home port
   id exists in MAP_DATA, old save loads as Venice.
2. 5F-2 rank ladders + pirate fame. Done when: Shift+P promotes correctly for Venice, England,
   Ottoman, Maniots; titles show in el and en.
3. 5F-3 new-game screen. Done when: each nation can start in each of its harbours; default
   Venice/Candia; screenshot /tmp/kilo/newgame.png.
4. 5F-4 hideouts. Done when: hideouts hidden until rumour/sighted, Mamora absent in 1600,
   fence/recruit/repair work, screenshot of a hideout menu.
5. 5F-5 replace hard-coded Venice. Done when: a Maniot game in Porto Kagio and a Dutch game in
   Amsterdam show the right flag, ceremony text and relations; no "Venice" text leaks.
6. Debug report-only: every nation starts, no console errors, PALETTE.length 256, save/load.
Flags and ceremony art: if they look poor, one Carbon session after subtask 5 (drawing only).

## 5F-6. Minimap zoom
- 4 zoom levels for the minimap (M): coast (about 1 day of sailing), local, region, sea basin.
- Keys + / - (and mouse wheel over the minimap) change the level; the level is saved.
- Hidden hideouts and treasure sites stay hidden at every level.
Done when: all 4 levels draw without lag (under 2 ms per frame), labels stay readable,
and the level survives save/reload.
