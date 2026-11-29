# Duel polish: make the fencing look and feel real

Problem: the duel looks like two crude stick men waving wands that never touch.
Goal: cartoon/arcade fencing in the same 256-colour, thick-outline style as the ships,
where blades really meet, hits really land, and every action reads clearly.
Gameplay rules (keys, stamina, rail push, results) stay as they are; this is about
drawing, animation, timing and feedback. Only the DUEL section of index.html changes.

Rules: follow AGENTS.md. Never read the FONTS, MAP DATA or TERRAIN DATA blocks.
PALETTE stays 256 (reuse entries; replace near-duplicates only if a new colour is needed).
All tuning in CONFIG.DUEL_*. Text in STRINGS el/en. Deterministic drawing (no Math.random
per frame for shapes; randomness only for sparks/particles).

## 1. Fighters: real bodies, not sticks
- Side view, each fighter about 300 px tall on the 1280x720 screen, feet on the deck.
- A simple skeleton per fighter: hips, chest, neck, head; front arm (shoulder, elbow, wrist)
  holding the sword; back arm (raised behind for balance, classic fencing pose); two legs
  (hip, knee, ankle) with a wide fencing stance.
- Body parts are filled shapes (rounded polygons/ellipses), NOT lines: torso as a tapered
  doublet, puffed sleeves, breeches, boots with cuffs, a head with nose, beard or moustache.
  Thick dark outline (3 px) and two-tone cel shading (light side toward the sky).
- Costumes:
  - Player (Venetian): red or crimson doublet, white ruff collar, dark breeches, tall boots,
    wide-brimmed hat with a feather.
  - Enemy by faction: Ottoman / Barbary reis (kaftan, sash, turban, curved sword: scimitar);
    Uskok / Maniot (vest, fur cap, short coat); Maltese knight (black surcoat with white cross);
    English / Dutch (doublet, flat cap or morion); generic corsair (shirt, headscarf).
  - Colours from existing PALETTE entries.
- Arm pose solved with 2-bone IK from the shoulder to the sword hilt target, so the arm
  bends naturally.

## 2. The sword
- A real blade: about 110 px long, 4 px wide tapering to a point, light steel with a 1 px
  highlight; crossguard and grip; the scimitar is curved.
- Blade angle comes from the pose (high / middle / low guard and attack lines).
- Motion trail: during a strike, draw the last 4-5 blade positions as a fading smear arc.

## 3. Animation: every action has anticipation, strike and recovery

All timings below are quoted at fencing speed 1.0 (fencing skill 3). Attack wind-up
and recovery, and the parry window, scale with fencing skill (`DUEL_FENCE_SPEED_BASE`
plus 0.1 per point); the enemy's telegraph scales with its own fencing skill. A
skill-6 fencer therefore has a 1.3x speed factor: shorter wind-up/recovery and a
slightly longer parry window than the quoted figures.

Use a small state machine per fighter with keyframed poses, interpolated with easing.
- Idle: guard at the current height; slight breathing (chest up/down), knees bob, sword tip
  makes a small circle. Footwork shuffle every few seconds.
- Attack (high/middle/low): wind-up 140 ms (arm pulls back, body leans back), strike 90 ms
  (lunge: front foot steps forward, arm fully extends, body leans in), recovery 220 ms
  (back to guard). The enemy's wind-up is clearly visible so the player can read it
  (this is the "telegraph"; CONFIG.DUEL_TELEGRAPH_MS).
- Parry (high/middle/low): 120 ms snap of the blade across the matching line, held 200 ms.
- Hit reaction: head snaps back, body staggers backward one step, arm drops; 300 ms.
- Blocked: attacker's arm recoils, both slide back a few pixels.
- Pushed toward the rail: real stepping backwards (feet move), not sliding.
- Win / loss: winner raises the sword, loser falls over the rail (with a splash) or drops
  to one knee from exhaustion.

## 4. Contact: blades meet, hits land
- Spacing: fighters stand at a distance where the lunge tip reaches the opponent's body
  (CONFIG.DUEL_REACH). Attacks only connect at the end of the strike phase.
- Parry: compute the point where the two blades cross and draw the clash there: a burst of
  6-10 sparks (small yellow/white streaks, short life), a 50 ms hit-stop (both freeze),
  2-3 px screen shake, clang sound.
- Hit: the sword tip touches the torso: white flash on the struck fighter for 60 ms, a short
  red cloth-tear mark on the doublet that fades (no blood), 80 ms hit-stop, 4 px shake,
  thud sound, a small number or stamina chip floating up.
- Miss (wrong timing): blade whooshes past, small air streak, no contact effects.

## 5. Stage
- Deck in perspective: planks with seams, a rail with balusters at both ends, a mast with
  ropes and a furled sail; the other ship's rail at the back.
- Background: sky gradient, sea with moving waves (reuse the map wave style), gentle roll
  of the whole scene (deck tilts +/- 1.5 degrees slowly).
- Crew silhouettes at both sides cheering (arms go up on hits); muskets and smoke puffs.
- HUD: stamina as parchment-framed bars with the captains' names and faction flags; key
  hints small at the bottom in the old-book style.

## 6. Feel and timing
- 60 fps animation independent of game logic ticks (interpolate poses by real time).
- Input buffer 120 ms (a key pressed slightly early still counts).
- Clear rhythm: the player must see the enemy's wind-up, react with the right parry, and
  counter-attack in the short opening after a successful block (CONFIG.DUEL_RIPOSTE_MS,
  extra damage if you strike during it).

## 7. Done when
- In a screenshot sequence of one exchange, a stranger can tell: who attacks, which line,
  that the blades met, and who got hit.
- No console errors; Shift+F practice and boarding duels both use the new look.
- Duel frame time: average under 4 ms, p99 under 8 ms, no frame over 16 ms (60 fps budget).

## Suggested split for Code sessions
1. Skeleton, IK, costumes and sword drawing (static poses for guard high/mid/low).
2. Pose state machine with keyframes, easing, footwork, attack/parry/hit animations.
3. Contact geometry, sparks, hit-stop, shake, flashes, sounds, trails.
4. Stage (deck, rail, mast, sea, roll, crew) and HUD polish.
5. Debug report-only: screenshot sequence of a high attack parried, a low attack that hits,
   a win by rail and a loss by exhaustion; check timings and frame cost.
