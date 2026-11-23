# Polish plan: Mare Nostrum 1600

Order: setup -> 1 fonts -> 2 ships -> 3 map -> 4 the rest. No new game features in this pass.

## Working rules (all parts)
- New Kilo session for each part. Code mode = Gemini, low or medium. Debug mode = DeepSeek Flash.
- Paste one prompt, wait, then open index.html in Firefox and test before the next one.
- After each part run `git log --oneline`. If Kilo's commit is missing, commit by hand:
  `git add -A && git commit -m "Polish: <part>"`.
- If Kilo says "hit its output limit while reasoning": lower the variant (/variant) or split the prompt.
- Debug only reports bugs (max 10). Paste its list into Code mode to fix.
- At the end of the day: `kilo stats --models --project ""` to check the cost.

---

## Setup (Konsole, once, about 5 minutes)

Put the two downloaded zips in ~/Downloads, then:

```bash
cd ~/Projects/mare-nostrum-1600
unzip -o ~/Downloads/old-book-fonts.zip -d docs
unzip -o ~/Downloads/aegean-map-data.zip -d docs
python3 docs/insert-fonts.py
python3 docs/insert-map.py
git add -A && git commit -m "Embed EB Garamond font and real Aegean map data"
```

Add this to the end of AGENTS.md:

```text
## Reading the code (saves credits)
- index.html is large. Use grep to find the section you need and read only that part.
- Keep the table-of-contents comment at the top of the script up to date.
- Never read or edit the FONTS block in index.html. Use font-family "EBG".
- Never read or edit the MAP DATA block in index.html. Use window.MAP_DATA (coast, ports, bbox, lonScale).
- Debug mode: report bugs only (max 10, with line numbers). Code mode does the fixes.
```

Check `.kilo/kilo.jsonc` has Debug on `deepseek/deepseek-flash`, variant `high`.

### Step 0: table of contents (recommended, Code mode, medium)
Makes every later part cheaper because agents stop reading the whole file.

```text
Following AGENTS.md: add a table-of-contents comment at the top of the main script with section
markers (// === SECTION: DATA ===, STRINGS, CONFIG, MAP, SAILING, PORTS, TRADE, ENCOUNTERS, BATTLE,
UI, AUDIO, MAIN LOOP). Move code so each section is in one place. No behaviour changes.
Skip the FONTS and MAP DATA blocks entirely. Check the console, commit.
```

---

## Part 1: fonts and text colours

### 1A. Old-book text and colours (Code mode, medium)
```text
Restyle all text and UI panels to look like a book or chart from about 1600, following AGENTS.md.
Read only the UI, STRINGS and MAP-label sections. Do not read the FONTS block.

Font:
- Use font-family "EBG" (embedded EB Garamond) for all text, with serif as fallback.
- Italic for titles, screen headings and port names; regular for body text and numbers.
- Before the first draw, wait for the fonts: document.fonts.load('italic 32px EBG') and
  document.fonts.load('20px EBG').
- Slightly larger sizes than now, as Garamond is small for its size.

Colours (add them to PALETTE):
- parchment #F3E9D2, aged paper #E6D5B0, ink brown #3B2F2A, sepia #6B4A2B,
  faded red #8B3A3A, indigo ink #2F3E5C, muted gold #A8874E.
- Panels: parchment background with a soft darker edge (like aged paper), thin sepia border,
  a small ornament or double line under headings. No bright colours or thick black outlines.
- Text: ink brown; headings sepia; highlights and warnings faded red; selected item indigo.
- Map labels: ink brown italic on a faint parchment halo so they stay readable over the sea.
- Gold amounts in muted gold.

Keep the map and ships as they are for now. Check both languages fit their boxes.
Check the console, then commit.
```

### 1B. Port names on/off (Code mode, low)
```text
Add a key N that toggles port name labels on/off on the map, following AGENTS.md.
Read only the sections you need. Remember the setting in localStorage, add it to the
controls hint, and add the strings to STRINGS.el / STRINGS.en. Ports still show their name
when the ship is next to one, even with labels off. Commit.
```

Test: all screens readable, Greek accents correct, nothing cut off, N works and is remembered.

---

## Part 2: smaller ships (Code mode, low)
```text
Make all ship sprites smaller, following AGENTS.md. Read only the ship-drawing and battle sections.
Add CONFIG.SHIP_SCALE (map, start 0.5 of current size) and CONFIG.BATTLE_SHIP_SCALE (start 0.7).
Scale collision and hit radii, wake, and cannonball sizes with them. Keep ships clearly visible
and the player's ship easy to spot (small flag or outline). Commit.
```

Test: ships smaller but clear, battles still hit correctly, the player's ship easy to find.
Change the two CONFIG numbers yourself if you want them bigger or smaller.

---

## Part 3: map and waves

### 3A. Detailed real map (Code mode, medium)
```text
Replace the hand-drawn map with window.MAP_DATA, following AGENTS.md. Do not read the MAP DATA block;
its format: coast = list of land polygons of [lon,lat]; ports = {id:{en,el,owner,town:[lon,lat],
anchor:[lon,lat]}}; projection x=(lon-21.0)*0.788*S, y=(41.4-lat)*S.
- Put S in CONFIG as MAP_SCALE (start at 360 px per degree). The world is bigger than the screen:
  camera follows the ship smoothly; add a minimap (key M) in the corner.
- Update PORTS to use MAP_DATA.ports positions (anchor for docking and markers, town for houses).
  Keep all other port data (goods, sizes, flavour text).
- Land collision uses the real polygons (precompute a coarse grid for speed).
- Draw detail: a light shallow-water band along every coast, foam line at the shore, sandy
  edge, land with soft hill shading and a few small hills or trees on larger land, in the
  existing palette. Draw only what is on screen; cache land to an offscreen canvas.
- Adjust sailing speed or MAP_SCALE so Candia to Rhodes takes about 3-4 game days.
Check the console and frame rate, then commit.
```
If it hits the output limit, split it: (1) data, projection, camera, collision; (2) drawing detail and minimap.

### 3B. Waves follow the wind (Code mode, medium)
```text
Make the sea waves follow the wind, following AGENTS.md. Read only the sea-drawing and wind sections.
- Wave lines are perpendicular to the wind and drift in the wind direction.
- Wind strength sets wave speed, length and size; strong wind adds small whitecaps.
- When the wind turns, the waves turn gradually (ease over a few seconds, no snapping).
- Same behaviour on the battle screen. Use one shared wave function. Keep it light on the CPU.
Commit.
```

Test: coastlines look right (compare with docs/map-preview.png), you can reach all 31 ports,
no sailing through land, smooth frame rate, waves turn with the wind.

### 3C. Debug check of parts 1-3 (Debug mode)
```text
Review polish parts 1-3 using the table of contents; read only the sections you need.
Do not read the FONTS or MAP DATA blocks. Test: fonts and colours on every screen in both
languages, N toggle, ship sizes and battle hits, the new map, docking at several ports
(Candia, Scarpanto, Constantinople, Vitylo), land collision, minimap, waves vs wind, frame rate.
Do not fix anything. List up to 10 bugs by severity with line numbers.
```
Then in Code mode: `Fix these bugs, following AGENTS.md. Read only the sections you need. Commit.` + the list.

---

## Part 4: the rest of the polish

### 4A. Controls and feel (Code mode, medium)
```text
Polish controls and feel, following AGENTS.md. Read only SAILING, UI and MAIN LOOP.
- Ship turning and acceleration smooth, not twitchy; sails take a moment to fill.
- Controls hint shown during the first minute of play, then hidden; H shows it again.
- Near a port: clear prompt "Enter: port" / "Enter: λιμάνι".
- Pause with P or Esc; nothing moves while a menu is open.
Commit.
```

### 4B. Readability and UI consistency (Code mode, medium)
```text
Polish the UI, following AGENTS.md. Read only UI and STRINGS.
- Same panel style, colours and button sizes on every screen; no overlapping text.
- Numbers formatted consistently (gold with a coin icon, days, cargo used/max).
- Buttons work with mouse and keyboard; the selected one is clearly highlighted.
Commit.
```

### 4C. Greek and English text (Code mode, low; or DeepSeek Flash in Code mode for this one)
```text
Check all text, following AGENTS.md. Read only STRINGS and any UI code that builds text.
- Every visible string comes from STRINGS.el / STRINGS.en; move any hard-coded text there.
- Greek: correct accents, natural wording, fits its boxes (Greek words are often longer).
- Port names: period + modern name, consistent in both languages.
Commit.
```

### 4D. Feedback and effects (Code mode, medium)
```text
Add feedback, following AGENTS.md. Read only UI, AUDIO, TRADE and BATTLE.
- Short sounds and small visual effects for buying, selling, gold gained/lost, cannon fire,
  hits, splashes, arriving in port, entering battle. Soft, not harsh.
- Floating "+120" / "-40" for gold changes, in the old-book style.
- Battle hits flash the ship and shake the screen slightly; add an option to turn shake off.
Commit.
```

### 4E. Performance and edge cases (Debug mode, then Code mode)
Debug:
```text
Check performance and edge cases using the table of contents; read only the sections you need.
Do not read the FONTS or MAP DATA blocks. Frame rate in Firefox; slowdowns after long play;
console errors or warnings; zero gold, full cargo, zero crew, map edge, opening and closing every
menu repeatedly. Do not fix anything. List up to 10 problems by severity with line numbers.
```
Then Code mode: `Fix these, following AGENTS.md. Read only the sections you need. Commit.` + the list.

---

## When polish is done
1. `git add -A && git commit -m "Polish pass complete"` (if anything is left).
2. `kilo stats --models --project ""` and note the cost.
3. Play 15-20 minutes and write down what still bothers you.
4. Next: docs/STEP4.md (title screen and saving, balance settings, tavern, captain's log).
