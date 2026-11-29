# Coder Report — F-20261129-nations-5f / T6b  (attempt 2)
<!-- Owner: Code mode -->

STATUS: DONE

## Scope correction (attempt 2)
Two attempt-1 changes were out of scope and have been reverted; every other perk wiring
from attempt 1 is unchanged.

1. **Livorno market tax removed.** Deleted `CONFIG.LIVORNO_TAX` (5%) and the two
   `getLivornoTaxRate(p)` multipliers in `getBuyPrice` / `getSellPrice`. `getLivornoTaxRate(port)`
   is now a documented no-op helper that returns `0`; it keeps the Tuscany `livorno_tax_free`
   perk visible as a waiver for any future tax rule, like the Sound Toll helper. Livorno
   buy/sell prices are back to the 862829e path for every non-Tuscan nation. The only
   remaining Livorno price differences are the already-approved Dutch (`buy_10`) and
   Poland (`grain_20`) price perks, which apply everywhere/by good by contract.
2. **Global start-morale nerf reverted.** `CONFIG.START_MORALE` is back to `100`, the
   862829e baseline, and `CONFIG.MANIOT_START_MORALE` was removed. Every nation now starts
   at `100` morale, byte-identical to 862829e. The Maniot `fencing_1_morale` perk keeps its
   +1 fencing and adds a measurable Maniot-only morale-gain bonus:
   `getMoraleGain(base)` returns `base * 1.25` (rounded) for Maniots and `base` for everyone
   else. 5F has no morale-gain point (only losses), so this is a documented hook like
   `getSoundTollGold`, ready for the first later step that grants morale.

## Files changed
| File | Change | Why |
|---|---|---|
| `index.html` | Removed `CONFIG.LIVORNO_TAX` and both Livorno tax price multipliers; made `getLivornoTaxRate` a documented no-op; restored `START_MORALE = 100`; removed `MANIOT_START_MORALE`; added `MANIOT_MORALE_GAIN_MULT` and `getMoraleGain`; start morale now `CONFIG.START_MORALE` for every nation; TOC updated. | T6b attempt 2 scope fix |
| `ai/state.md` | Mechanical ledger update: T6b attempt 2, still IN_PROGRESS; report path; `Updated:` refreshed. | User instruction |
| `ai/reports/F-20261129-nations-5f-T6b.md` | This report; attempt-1 evidence retained and scope correction added. | User instruction |

Commit message: `Step 5F (6b/7): nation perks (scope fix)`

## Attempt 2 verification (real output only)
```
$ node --check /tmp/kilo/nations-game.js
                                                                      (exit 0)

$ node /tmp/kilo/nations-t6b-check.js
PASS hasPerk maps exactly one perk per nation — []
PASS Dutch buy x0.90 — {"base":48,"perk":43,"expected":43}
PASS Ottoman crew limit x1.20 — {"base":75,"perk":90,"again":90}
PASS Spain max hull x1.15 (stable over resets) — {"base":135,"hulls":[155,155,155]}
PASS Genoa start gold x1.50 — {"base":200,"perk":300}
PASS Barbary ransom/loot x1.25 — {"multiplier":[1,1.25],"ransom":[100,125],"loot":[80,100]}
PASS England close-hauled speed x1.10 — {"beam":1,"close":1.1,"veniceClose":1}
PASS Uskok Adriatic speed x1.20 and no leak — {"segna":1.2,"atlantic":1,"veniceAtSegna":1}
PASS Hansa sell x1.15 — {"base":49,"perk":56,"ratio":1.1429}
PASS Poland grain x1.20 — {"base":16,"perk":19,"ratio":1.1875}
PASS Venice +10% only for Venetian goods in Venetian ports — {"good":"silk","nonVenetianGood":"pitch","base":37,"perk":41,"ratio":1.1081,"nonVenetianPort":1,"other":1,"baseNon":12,"perkNon":12}
PASS Denmark pays no Sound Toll — {"base":50,"perk":0}
PASS Tuscany Livorno perk is a documented no-op (no tax for anyone) — {"rate":[0,0],"sell":[65,65],"buy":[73,73]}
PASS Skill perks: France gunnery, Malta/Maniots fencing, Sweden leadership +1 — {"gunnery":[3,4],"fencing":[3,4,4],"leadership":[3,4]}
PASS Maniot morale perk measurable, start morale unchanged — {"start":[100,100,100],"gain":[10,8,8]}
PASS Maniot/Uskok hideout access still works — {"hideout":"crookhaven","uskokOk":true,"maniotOk":true,"opened":true,"screen":"PORT"}
PASS No perk leaks across the 16 nations — []
PASS Save/reload keeps the Dutch perk — {"loaded":true,"nation":"dutch","before":43,"after":43}
PASS Save/reload keeps the Spanish hull perk — {"hullBefore":155,"after":155,"nation":"spain"}
PASS Repeated calls/resets do not stack perks — {"buy":[43,43],"crew":[90,90],"gunnery":[4,4],"hull":[155,155]}
PASS Non-Tuscan Livorno prices equal 862829e (no tax; only own price perks differ) — []
PASS Livorno price changes are only the documented Dutch/Poland perks — []
PASS All non-Maniot start morale equals 862829e — []
PASS Maniot morale perk has a measurable effect — {"maniots":10,"venice":8,"tuscany":8}
PASS PALETTE is exactly 256 colours — {"length":256}
PASS Speed target calls getPlayerSpeedPerkFactor
PASS Battle loot calls getRansomLootMultiplier
PASS No new Livorno tax constant or price path
PASS START_MORALE is the 862829e baseline of 100
PASS TOC lists the new helpers

RESULT: PASS (30 passing, 0 failing)                                 (exit 0)

$ python3 /tmp/kilo/treasure-static.py
PALETTE static: 256 entries, 256 unique; unchanged: True
SAVE_VERSION static: ['5'] baseline: ['4']
UNCHANGED_BODY drawMinimap False
UNCHANGED_BODY drawChartScreen False
UNCHANGED_BODY updateSimulation False
UNCHANGED_BODY startDuel False
UNCHANGED_BODY updateDuelSimulation True
UNCHANGED_BODY tradeGood False
DUPLICATE_FUNCTION_NAMES []
TREASURE_FOUND_PLAIN total references 2 (two locale definitions, no uses)
...
862829e DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
8e6f57d DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
INDEX_BLOB 65abcfce047c856b2d98eb3a53b7c7cc1ff13688
                                                                      (exit 0)
```

### Baseline checks against 862829e
The harness now loads `/tmp/kilo/nations-game-862829e.js` plus the 862829e map block in a
second VM context and repeats `resetNewGame` for each nation with the same trading skill.
- (a) For every non-Tuscan nation and every good, Livorno buy/sell prices were compared with
  862829e. Neutral nations match exactly; Dutch buy and Poland grain sell differ only by
  their documented perk multipliers (within one integer-rounding step). No tax term exists.
- (b) All 15 non-Maniot nations start at morale `100`, equal to 862829e. Maniots also start
  at `100` (the system cap), so no nation's start morale was lowered.
- (c) The Maniot morale perk is measurable: `getMoraleGain(8)` is `10` for Maniots and `8`
  for Venice/Tuscany; repeated calls do not stack.

## Acceptance criteria
- [x] Numeric checks — Dutch buy `48 -> 43` (x0.90); Ottoman crew `75 -> 90` (x1.20); Spain hull `135 -> 155` (x1.15); Genoa gold `200 -> 300` (x1.50); Barbary ransom `100 -> 125` and loot `80 -> 100` (x1.25); England close-hauled `1.00 -> 1.10`; Uskok Adriatic `1.00 -> 1.20`; Hansa sell `49 -> 56` (exact perk multiplier 1.15, price ratio 1.1429 from integer flooring); Poland grain `16 -> 19` (exact multiplier 1.20, price ratio 1.1875). All printed by the harness above.
- [x] Skill perks — France gunnery `3 -> 4`; Malta fencing `3 -> 4`; Sweden leadership `3 -> 4`; Maniots fencing `3 -> 4`. Maniot morale gain `8 -> 10` via `getMoraleGain`.
- [x] Denmark pays no Sound Toll (`getSoundTollGold(50)` = `0` for Denmark, `50` otherwise); Tuscany's Livorno waiver is a no-op because no Livorno tax exists; Venice gets +10% only in a Venetian port for a Venetian good (`37 -> 41`, ratio 1.1081; non-Venetian good `12 -> 12`; non-Venetian port multiplier `1`).
- [x] Maniot/Uskok hideout access still works (T5): Uskok and Maniot are pirate clans, `isPirateFriendlyPort` true, and `openPortScreen(crookhaven)` returned `true` with `state.screen === "PORT"`. No perk leaks: the 16-nation matrix check returned `[]`.
- [x] No double application: repeated price/crew/skill calls and repeated Spain resets produced identical values (`buy 43/43`, `crew 90/90`, `gunnery 4/4`, `hull 155/155`); save/reload preserved Dutch buy (`43`) and Spanish hull (`155`) with `state.nation` restored.
- [x] `PALETTE.length === 256`; no colour literals; no data-block hunks; TOC updated with every new helper. `SAVE_VERSION` unchanged (5).
- [x] **Scope correction (a):** no `CONFIG.LIVORNO_TAX` and no Livorno tax price path remain; non-Tuscan Livorno prices match 862829e except each nation's own documented price perk. No non-Tuscan player gained a new tax or a tax-driven price change.
- [x] **Scope correction (b):** every non-Maniot nation starts at morale `100`, byte-identical to 862829e; Maniots also start at the existing cap of `100`, so no nation was lowered.
- [x] **Scope correction (c):** the Maniot morale perk remains measurable through `getMoraleGain` (`8 -> 10`), alongside its existing +1 fencing.

## Deviations from plan / notes
- **Livorno tax never existed in 862829e.** The attempt-1 5% tax was new and has been removed. `getLivornoTaxRate(port)` now returns `0` for everyone as a documented no-op waiver; the Tuscany perk therefore changes no prices, and non-Tuscan Livorno prices are back on the 862829e path.
- **Maniot morale uses a morale-gain hook, not a higher start value.** Starting morale is already at the system cap (`100`) for every nation in 862829e, so a higher Maniot start value would be clamped away on load. `getMoraleGain(base)` grants Maniots +25% morale gains (8 -> 10) and is tested; 5F has no morale-gain point yet (only losses), so this is a documented hook like the Sound Toll.
- **Sound Toll has no collection point in 5F.** `docs/STEP7.md` assigns the Øresund toll to Step 7; no toll code exists yet. The Denmark perk is exposed as `getSoundTollGold(base)` (0 for Denmark, base otherwise) and verified, ready for Step 7 to call at the crossing.
- **“Ransom” has no dedicated mechanic.** Mapped to the famous captain’s reward (`applyFamousCaptainDefeat`) and “loot” to battle loot gold (`resolveSeaBattle`).
- **Spain hull is derived on load.** `loadGame` recomputes max hull from the saved ship type and nation instead of trusting the saved value. Safe today because the player’s max hull is always the ship spec, and it prevents a second +15% on reload.
- **Venetian goods** are defined as goods produced by any Venetian port (union), not only the local port, so a Venetian port that wants a good still pays the perk if Venice produces it elsewhere.

## Attempt 1 evidence (historical; superseded by the scope correction above)
The attempt-1 harness passed the same perk wiring before the two out-of-scope changes were
removed. Its recorded output was:

```
$ node --check /tmp/kilo/nations-game.js
                                                                      (exit 0)

$ node /tmp/kilo/nations-t6b-check.js
PASS hasPerk maps exactly one perk per nation — []
PASS Dutch buy x0.90 — {"base":48,"perk":43,"expected":43}
PASS Ottoman crew limit x1.20 — {"base":75,"perk":90,"again":90}
PASS Spain max hull x1.15 (stable over resets) — {"base":135,"hulls":[155,155,155]}
PASS Genoa start gold x1.50 — {"base":200,"perk":300}
PASS Barbary ransom/loot x1.25 — {"multiplier":[1,1.25],"ransom":[100,125],"loot":[80,100]}
PASS England close-hauled speed x1.10 — {"beam":1,"close":1.1,"veniceClose":1}
PASS Uskok Adriatic speed x1.20 and no leak — {"segna":1.2,"atlantic":1,"veniceAtSegna":1}
PASS Hansa sell x1.15 — {"base":49,"perk":56,"ratio":1.1429}
PASS Poland grain x1.20 — {"base":16,"perk":19,"ratio":1.1875}
PASS Venice +10% only for Venetian goods in Venetian ports — {"good":"silk","nonVenetianGood":"pitch","base":37,"perk":41,"ratio":1.1081,"nonVenetianPort":1,"other":1,"baseNon":12,"perkNon":12}
PASS Denmark pays no Sound Toll — {"base":50,"perk":0}
PASS Tuscany pays no Livorno tax — {"rate":[0.05,0],"sell":[62,65],"buy":[77,73]}
PASS Skill perks: France gunnery, Malta/Maniots fencing, Sweden leadership +1 — {"gunnery":[3,4],"fencing":[3,4,4],"leadership":[3,4]}
PASS Maniots start with higher crew morale — {"maniots":100,"venice":90,"malta":90}
PASS Maniot/Uskok hideout access still works — {"hideout":"crookhaven","uskokOk":true,"maniotOk":true,"opened":true,"screen":"PORT"}
PASS No perk leaks across the 16 nations — []
PASS Save/reload keeps the Dutch perk — {"loaded":true,"nation":"dutch","before":43,"after":43}
PASS Save/reload keeps the Spanish hull perk — {"hullBefore":155,"after":155,"nation":"spain"}
PASS Repeated calls/resets do not stack perks — {"buy":[43,43],"crew":[90,90],"gunnery":[4,4],"hull":[155,155]}
PASS PALETTE is exactly 256 colours — {"length":256}
PASS Speed target calls getPlayerSpeedPerkFactor
PASS Battle loot calls getRansomLootMultiplier
PASS TOC lists the new helpers

RESULT: PASS (24 passing, 0 failing)                                 (exit 0)

$ python3 /tmp/kilo/treasure-static.py
PALETTE static: 256 entries, 256 unique; unchanged: True
SAVE_VERSION static: ['5'] baseline: ['4']
UNCHANGED_BODY drawMinimap False
UNCHANGED_BODY drawChartScreen False
UNCHANGED_BODY updateSimulation False
UNCHANGED_BODY startDuel False
UNCHANGED_BODY updateDuelSimulation True
UNCHANGED_BODY tradeGood False
DUPLICATE_FUNCTION_NAMES []
TREASURE_FOUND_PLAIN total references 2 (two locale definitions, no uses)
...
862829e DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
8e6f57d DATA_BLOCK_HUNKS [] NEW_COLOR_LITERALS [] SAVE_VERSION_EDIT False
INDEX_BLOB a2552911b1a52f0e3631ff83c19c9901c4c0d410
                                                                      (exit 0)
```

The old `CONFIG.LIVORNO_TAX = 0.05` path and `START_MORALE = 90` deviation shown above are
intentionally gone in attempt 2.

## Pre-existing problems noticed (not fixed)
- `treasure-static.py` reports `UNCHANGED_BODY ... False` for several functions against its 5E baseline; those predate T6b. `updateSimulation` and `tradeGood` are expected to differ now because T6b wires speed and prices.
- `SAVE_VERSION static: ['5'] baseline: ['4']` is the T2 migration, not a T6b edit.

## Follow-ups / questions
- Step 7 must call `getSoundTollGold()` when the player crosses the Øresund; the Denmark waiver is already tested.
- The first later step that grants crew morale should call `getMoraleGain(amount)`; until then the Maniot morale bonus is a tested hook with no 5F caller.

## Git
```
$ git status --short   (before commit)
 M ai/state.md
 M index.html
?? ai/reports/F-20261129-nations-5f-T6b.md

$ git log --oneline -3   (before commit)
8e6f57d Step 5F (6b/7): nation perks
862829e Step 5F (6a/7): nation-specific UI and ceremony
cb58155 Step 5F (5/7): pirate hideouts and pirate play
```
