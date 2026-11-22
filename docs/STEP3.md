# Step 3: sea encounters and one sea battle (split into parts)

Do the parts in order. Each part: implement only that part, check the console, make sure
sailing and trading still work, commit with git ("Step 3X: ..."). Follow AGENTS.md and docs/DESIGN.md.

## 3A. Ships data
Add a SHIPS object at the top of the script: fusta, galiot, brigantine, merchant round ship
(nave), Ottoman galley. Each with el/en name, speed, turning, hull points, cannons per side,
max crew, cargo space, and whether it has oars (galleys move a little even against the wind).
Give the player a brigantine. Show ship type, hull and crew on the HUD.

## 3B. Encounters on the map
While sailing, other ships appear now and then: merchants, Ottoman galleys, corsairs, Maniots,
Knights of Malta. Each has a faction flag and sails on its own route. Near Ottoman ports more
Ottoman ships; near Mani more Maniots. When the player gets close, show a small panel:
ship type, flag, and choices Attack / Sail away. No battle yet: Attack just shows a placeholder.

## 3C. Battle screen: movement
Attack opens a separate battle screen in the cartoon/arcade style: open sea, the two ships,
a wind arrow. The player steers as on the map (turn, sail up/down), speed depends on the wind,
galleys can row. The enemy ship moves with a simple AI: it tries to get alongside if stronger,
runs away downwind if weaker. Leaving the edge of the screen ends the battle (escape).

## 3D. Battle: cannons and damage
Broadside cannons: Q fires left, E fires right (only works when the enemy is roughly to that
side). Reload time with a visible bar. Cannonballs fly with a splash or a hit effect. Hits damage
hull and crew. The enemy fires back the same way. Sound effects for shots, splashes and hits.

## 3E. Battle result
When the enemy's hull or crew is low, or ships touch, the battle ends:
- Win: capture part of the enemy's gold and cargo (only up to free cargo space), some crew may join.
- Lose: lose part of your gold, cargo and crew, ship badly damaged, the game continues.
- Escape: nothing gained or lost.
Faction relations change: attacking Ottomans or corsairs pleases Venice; attacking Venetian or
neutral merchants angers Venice. Damaged hull is repaired for gold in a port (add a Shipyard
button to the port screen).
