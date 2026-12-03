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
