# Mare Nostrum 1600 — Step 8 (Music) and Step 9 (Captain story, spouse)

Order: after Step 7 and the navigation/difficulty step. Ideas only from Sid Meier's Pirates!,
no code. All new texts in STRINGS el/en, Greek default.

## Step 8. Music
- Generated in code with Web Audio (no audio files), built on the existing AUDIO section
  (ensureAudioCtx, playToneSequence). Sound: early-90s FM / sound-card style to match the
  256-colour look; 3-4 voices (melody, bass, drone or percussion).
- Music engine: tracks as note lists (pitch, length) + tempo + instrument presets; loops with
  a short cross-fade; one music volume setting + mute (existing M key mutes all; add a
  separate music on/off in the menu). Pauses with the game.
- Culture themes (port + sea of that region): venetian, ottoman, barbary, greek, iberian,
  northern (french/english/dutch may share northern with small variations).
- Situation themes: title, battle, duel, sneak-in (7H, quiet and tense), assault (7F),
  promotion, treasure found, ship sunk / defeat, wedding (Step 9).
- Melodies only from public-domain music of the period (verify each source before use):
  candidates La Folia, Greensleeves, Renaissance dances (pavane, galliard), Dutch songs of the
  time, Ottoman pieces from Ali Ufki's collection (c.1650), Cretan melodies of the
  Erotokritos era (Venetian Crete, c.1600).
- Budget: music scheduling must not add frame hitches (schedule notes ahead with the audio
  clock, not per frame).

## Step 9. Captain story, gender, spouse

### 9A. Captain: man or woman
- New game: choose MAN / WOMAN after the nation (before the specialty).
- STRINGS get gender variants where Greek (or English) needs them: e.g. "ο καπετάνιος / η
  καπετάνισσα", ranks and titles (use the female form where it exists, else the same title),
  greetings, news ("captain X sacked ..."). Helper t(key) picks KEY_F when the captain is a
  woman and KEY_F exists.
- Portraits (G7): female player portraits for every culture and specialty, c.1600 dress
  (e.g. Grace O'Malley-like Irish/English sea captain; women captains in men's sea clothes are fine).
- Gameplay identical for both.

### 9B. Background story for every starting nation
- 16 nations (CONFIG.NATION_ORDER): each gets a 2-3 page intro in an old-book page style with
  G7 portraits, el/en. Examples: Venetian privateer of Candia; Spanish; French; English;
  Dutch "Sea Beggar" in the war with Spain; Ottoman reis; Genoese; Knight (or Dame of the
  Order's household) of Malta; Tuscan Knight of St Stephen; Barbary corsair; Danish; Swedish;
  Hanseatic merchant; Polish; Maniot; Uskok of Senj.
- Each story gives one personal goal that becomes a short chain of 3 missions (uses 7D
  missions): e.g. a lost brother held captive, a rival captain who ruined the family, a family
  debt, a stolen family ship. Finishing it gives fame, gold and a unique item or ship.
- The story can be re-read in the captain's log.

### 9C. Spouse (simple)
- Marriage only, no courtship minigame and no kidnapping.
- Candidates: daughter (or son, for a woman captain) of a governor or great merchant in a
  friendly port of the player's nation or an ally. Requirements: rank >= 2 (or fame tier >= 2
  as a pirate), relation with the port >= CONFIG.MARRY_MIN_RELATION (40), gold for the wedding
  CONFIG.WEDDING_COST (500).
- Offered at the governor (port screen) as PROPOSE when the requirements are met; one spouse
  for the whole game.
- Benefits: dowry (CONFIG.DOWRY_BY_SIZE: 300 / 600 / 1000 by port size), the spouse's port
  becomes a second home port (free repairs 25% off, sailors +20%), one extra rumour per visit
  there, and a bonus in the final score at retirement.
- Spouse portrait (G7) and a short wedding page with the wedding music theme.
- Save and load the spouse (name, port, portrait seed).

### 9D. End of career: retirement, final title and score
Ideas only from Sid Meier's Pirates! (the end-of-career title ladder); own design and code.

How the career ends (the game asks, old-book page):
- RETIRE (voluntary): at any friendly port, button ΣΥΝΤΑΞΗ / RETIRE at the governor or tavern.
- STOP: from the menu (ΤΕΛΟΣ ΚΑΡΙΕΡΑΣ / END CAREER), same final screen.
- FORCED: health 0, age >= CONFIG.RETIRE_FORCED_AGE (72), or ruin (no ship and gold < the
  cheapest ship for 60 days), or a death sentence when captured as a wanted pirate (7I).
  A forced end still gives a title, but with CONFIG.FORCED_END_SCORE_MULT 0.85 (ruin 0.6).

Where the captain settles (the game asks):
- Choices: the home nation if relation >= CONFIG.RETIRE_HOME_MIN (20); the nation with the best
  relation (if different and >= 20); any other nation with relation >= 50.
- No nation >= 20: exile. Title capped at tier 4 of the best nation's ladder.
- Foreigners (settling outside the home nation) have a tier cap per nation (historical):
  Venice 8, Genoa 8, Hansa 8, Malta 6 (only Catholic nobles took the habit), Poland 9,
  Spain 9, France 9, England 9, Dutch 9, Denmark 9, Sweden 9, Tuscany 9, Uskoks 9, Maniots 9,
  Ottoman 10 and Barbary 10 (converts often rose to the top: Uluç Ali, Murat Reis).

Score (all in CONFIG):
- land: every estate (the ESTATES of the captain's log) counts on its own, by size and the
  value of its port region; estates in the nation where the captain settles count in full,
  estates in other friendly nations x0.5, estates in hostile nations x0 (confiscated); a bonus
  for 3+ estates (a landed family). Land also helps tiers 8-10 (nobility came with land).
- wealth (gold + ships), rank and promotions, fame (deeds, famous captains beaten,
  towns captured/sacked), best relation, personal story goal (9B) done, spouse (9C), health and
  age at the end, years at sea.
- x difficulty multiplier: EASY 0.5, NORMAL 1.0, HARD 1.5, HARDEST 2.0. If the difficulty was
  changed during the game, the time-weighted average multiplier is used (shown on the screen).
- Final screen: portrait, title, a short epitaph (el/en), score breakdown, multiplier,
  local high-score table (top 10, saved apart from save games).

Title ladder (10 tiers). Tiers 1-6 are the same for every nation (local wording only);
tiers 7-10 are national.
1. Ζητιάνος / Beggar
2. Λιμενεργάτης / Dock porter
3. Ψαράς / Fisherman
4. Ταβερνιάρης / Tavern keeper
5. Έμπορος / Merchant
6. Πλοιοκτήτης / Shipowner
Tiers 7-10 by nation:
- Venice: 7 Cittadino, Guardian Grande of a Scuola | 8 Patrician in the Libro d'Oro (nobility was
  sold during the Candia war, 1646) | 9 Procurator of San Marco | 10 Doge of Venice.
- Spain: 7 Regidor of Seville | 8 Caballero de Santiago | 9 Marqués (Título de Castilla) |
  10 Grandee of Spain and Viceroy of Naples.
- France: 7 Échevin of Marseille | 8 ennobled, Chevalier | 9 Lieutenant-General of the naval
  armies | 10 Duc et pair de France.
- England: 7 Alderman of London, Master of Trinity House | 8 Knight | 9 Baronet and Vice-Admiral |
  10 Earl, Lord High Admiral.
- Dutch: 7 member of the vroedschap (city council) | 8 Burgomaster of Amsterdam |
  9 Lieutenant-Admiral of Holland | 10 Lieutenant-Admiral-General (as de Ruyter).
- Ottoman: 7 Ağa with a timar | 8 Sancak beyi | 9 Kapudan Pasha | 10 Grand Vizier.
- Genoa: 7 member of an albergo, Minor Council | 8 noble in the Libro d'Oro of Genoa |
  9 Senator (Collegi) | 10 Doge of Genoa.
- Malta: 7 Knight of Justice with a commandery (Commendatore) | 8 Bailiff Grand Cross |
  9 Admiral of the Order | 10 Grand Master.
- Tuscany: 7 Knight of St Stephen | 8 Commendatore of the Order | 9 Admiral of the Order |
  10 Marquis and Gran Connestabile of the Order (the Grand Duke is always Grand Master).
- Barbary: 7 Reis in the taifa of the reis | 8 Kapudan of the corsair fleet | 9 Agha / Bey |
  10 Dey (Tunis from 1591, Algiers from 1671; Pasha before).
- Denmark: 7 Rådmand of Copenhagen | 8 ennobled (adel) | 9 Admiral of the Realm's fleet |
  10 Rigsadmiral and member of the Rigsråd.
- Sweden: 7 Rådman of Stockholm | 8 ennobled, seat in the Riddarhus | 9 Friherre (baron) and
  Admiral | 10 Riksamiral and Riksråd.
- Hansa: 7 Ratsherr of Lübeck | 8 Alderman of a Kontor (Bergen, London Steelyard) |
  9 Bürgermeister of Lübeck | 10 First Burgomaster of Lübeck, speaker at the Hansetag.
- Poland: 7 councillor of Danzig | 8 szlachcic (indygenat) | 9 Starosta and Admiral of the royal
  fleet (as Arend Dickmann, 1627) | 10 Senator, Voivode of Pomerania.
- Maniots: 7 Kapetanios of a tower | 8 head of a clan (kapetanios of a district) |
  9 Archon of Mani, recognised by Venice | 10 Bey of Mani (as Liberakis Gerakaris, 1670).
- Uskoks: 7 Vojvoda of the uskoks of Senj | 8 Imperial Captain of Senj | 9 Habsburg noble,
  colonel of the Military Frontier | 10 General of the Karlovac Frontier.
- Greek forms for women captains (9A) where they exist (e.g. Ζητιάνα, Ταβερνιάρισσα,
  Έμπορος stays, Πλοιοκτήτρια); otherwise the same title.
- Tiers by score thresholds CONFIG.TITLE_THRESHOLDS (10 values, tuned with a career simulator);
  tiers 9-10 also need the nation's rank ladder near the top (or fame tier for pirates).

## Final polish list (collected during Steps 7-10, do after Step 9)
Graphics:
- Dusk lighting still looks like day (map and ports).
- Battle forts: the lower half of the courtyard (sea side) is still an empty square; the small
  Ottoman fort (right position) looks sparse, mosque and minaret hard to see.
- Sneak towns: the Venice Grand Canal reads as a wide lake, not a clear S; the small canals at the
  top break into many little blue pieces; every town has the same straight sea wall with the gate
  in the middle (vary it: angles, bastions, a harbour mole).
Text:
- Sun sight: "Πάτησε SPACE όταν ο ήλιος φτάσει στο απόγειο (μεσουράνηση)!" -> "Πάτησε SPACE τη
  στιγμή της μεσουράνησης, όταν ο ήλιος φτάσει στο ψηλότερο σημείο!" (απόγειο is wrong). Title
  stays "ΜΕΣΗΜΒΡΙΝΗ ΜΕΤΡΗΣΗ ΗΛΙΟΥ".
- Instrument shop: the owned instrument is listed twice (OWNED header + [OWNED] row) and "±40 km"
  appears twice in one line.
- Backstaff name: the same Greek name everywhere: "Τεταρτημόριο του Ντέιβις (backstaff)".
Data / balance (check while playing):
- NORMAL drift is small (about 16 km after a week); raise it if the ellipse never matters.
- Candia (58k) and Rhodes (59k) look too big for 1600 (Candia city about 15-20k); check POP1600.
- Emden "produces" spices and books: replace with local goods (herring, cheese, wool, cloth).

## Final: full key list (after 7G, 7H, 7I and the astrolabe)
- One complete, grouped key list (map, port, battle, duel, menus) in el + en, generated from one
  table in the code so it never goes out of date.
- Shown in the help screen (H) and in the main menu (new button "ΠΛΗΚΤΡΑ" / "KEYS").
- #debug keys appear only when #debug is on, in a separate group.
- Includes X (attack town; χ on the Greek layout) and every key added in 7G-7I.
