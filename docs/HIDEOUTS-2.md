# Pirate places, part 2 (after Step 5F)

Map data now has 405 ports. AGENTS: do not read the MAP DATA block; use window.MAP_DATA.

New in the data:
- Hideouts (`hideout:true`): Baltimore & Sherkin (West Cork, `until:1631`, sacked by Algerian
  corsairs that year), Despotiko (by Antiparos, 17th-century French pirate base).
- Porto Farina (Barbary, `from:1638`, Usta Murad's corsair harbour).
- Mykonos (Ottoman, `pirateHaven:true`).
- `pirateHaven:true` also on Dulcigno, Segna, Valona, Santa Maura, Syra, Paros, Milo.
- Zaporozhian Sich moved from Khortytsia to the Bazavluk Sich (1593-1638) where it was in 1600.

## One small Code task
1. `isPortActive(port)`: also handle `until` (inactive from that year on), like `from`.
2. `isPirateHaven(port)` = `pirateHaven` or `hideout`. Use it instead of any hard-coded Dulcigno/
   Segna list, and add all havens to the FAKE_MAP_HAVENS check.
3. In a pirateHaven tavern: an extra "Fence loot" button (sell loot without questions, -20%).
4. Pirate clans count havens as friendly; crown players lose nothing there (towns, not coves).
Done when: Baltimore is gone in 1631, Porto Farina appears in 1638, Mykonos tavern shows
"Fence loot", no console errors, PALETTE 256. Commit: "Pirate havens and dated ports".
