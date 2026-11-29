# Code Handoff — F-20261129-nations-5f / T6b

## Task
Card 6b/7 (Tweaks split of 6/7) — Wire the 5F-1 nation perks where the existing systems
already support them: hull, speed, gunnery, fencing, leadership, crew limit, buy/sell
prices, start gold, ransom/loot, Sound Toll, Livorno tax, grain price, Adriatic speed and
hideout access.

## Read first (in order)
1. `ai/CONVENTIONS.md`
2. `docs/PLAN-5F.md` — section "6/7" (perk bullet) and the Tweaks split
3. `docs/STEP5F.md` — §5F-1 table "Perk" column
4. `index.html` — grep each system before editing: ship max hull, speed/close-hauled,
   gunnery/fencing/leadership stats, crew limit, buy/sell price computation, start gold,
   ransom/loot, Sound Toll, Livorno tax, grain price, Adriatic speed/region check. Read
   only needed ranges; never read the data blocks.

## Scope
- Edit: `index.html` only.
- May create: `/tmp/kilo/nations-game.js`, `/tmp/kilo/nations-t6b-check.js`,
  `ai/reports/F-20261129-nations-5f-T6b.md`.
- Do not edit: anything else, including this packet. Do not change UI layout or flags.

## Contract
Add `hasPerk(perkId)` (and if useful `getNationPerk()`), derived from `state.nation`, and
apply exactly these effects at the existing computation points (no save changes; no
double application):

| nation | perk id | effect |
|---|---|---|
| venice | `venice_goods` | +10% sell price in Venetian ports for goods Venice produces |
| spain | `hull_15` | +15% max hull of the player's ship |
| france | `gunnery_1` | +1 gunnery at start |
| england | `closehaul_10` | +10% speed when close-hauled |
| dutch | `buy_10` | -10% buy prices everywhere |
| ottoman | `crew_20` | +20% crew limit |
| genoa | `start_gold_50` | +50% start gold (single implementation with T4) |
| malta | `fencing_1` | +1 fencing at start |
| tuscany | `livorno_tax_free` | no Livorno tax |
| barbary | `ransom_25` | +25% ransom and loot |
| denmark | `sound_toll_free` | no Sound Toll |
| sweden | `leadership_1` | +1 leadership at start |
| hansa | `hansa_sell_15` | +15% sell prices in Hansa ports |
| poland | `grain_20` | grain sells +20% |
| maniots | `fencing_1_morale` | +1 fencing at start, higher starting crew morale |
| uskoks | `adriatic_20` | +20% speed in the Adriatic; hideout access |

Perks apply only to the player, only for the matching nation, and must not stack with
themselves (no repeated multipliers per frame or per call).

## Acceptance criteria
- [ ] Numeric checks: Dutch buy x0.90, Ottoman crew limit x1.20, Spain max hull x1.15,
      Genoa start gold x1.50, Barbary ransom/loot x1.25, England close-hauled speed x1.10,
      Uskok Adriatic speed x1.20, Hansa sell x1.15, Poland grain x1.20.
- [ ] Skill perks: France gunnery +1, Malta fencing +1, Sweden leadership +1, Maniots
      fencing +1 and higher start morale.
- [ ] Denmark pays no Sound Toll; Tuscany pays no Livorno tax; Venice gets +10% only in
      Venetian ports for Venetian goods; other nations are unaffected.
- [ ] Maniot/Uskok hideout access still works (T5) and no perk leaks to other nations.
- [ ] No double application after repeated calls/frames; save/reload keeps the nation's
      perks (derived from `state.nation`).
- [ ] `PALETTE.length === 256`; no colour literals; no data-block hunks; TOC updated.

## Verify with
```
node --check /tmp/kilo/nations-game.js
node /tmp/kilo/nations-t6b-check.js
python3 /tmp/kilo/treasure-static.py
```
Print a PASS/FAIL table with base vs perk numbers for every row above.

## Commit
`git status --short` first (dirty -> BLOCKED). Commit with message:
`Step 5F (6b/7): nation perks`. Then `git log --oneline -3` into the report.

## Return
Write `ai/reports/F-20261129-nations-5f-T6b.md` and reply with the Return Envelope.
