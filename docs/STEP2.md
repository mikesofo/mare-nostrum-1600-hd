# Step 2: ports and trading (split into parts)

Do the parts in order. Each part: implement only that part, check the console, make sure
sailing still works, commit with git ("Step 2X: ..."). Follow AGENTS.md and docs/DESIGN.md.

## 2A. Port screen
When the ship is next to a port and the player presses Enter (or E), pause sailing and open a
cartoon-style port screen: port name (both languages via STRINGS), owner faction flag and colour,
size and short flavour text. Buttons: Market, Tavern (placeholder), Leave. Leave returns to
sailing next to the port. Only build the screen and the buttons.

## 2B. Goods and prices data
Add a GOODS object at the top of the script: grain, wine, olive oil, cheese, honey, pitch,
timber, cotton, silk, spices, cloth, weapons, each with an el/en name and a base price.
Give every port in PORTS lists of goods it produces (cheap) and wants (expensive), using
docs/DESIGN.md where given. Write a getPrice(port, good) function: base price x produces/wants
modifier x small random daily variation. No UI yet.

## 2C. Market screen: buying and selling
Make the Market button open a market screen: a list of goods with buy and sell price, the
player's gold, cargo held and free cargo space. Click or arrow keys plus Enter to buy or sell
one unit; Shift buys or sells 10. Block buying with too little gold or no space.
Use the cartoon/arcade style and STRINGS for all text.

## 2D. Supply and demand
Make prices react: buying raises that good's price in that port, selling lowers it. Prices
slowly return to normal as days pass. Store each port's current stock and price changes in the
game state. Keep it simple and balanced: a good trade route should earn money, but repeating
the same trade many times in a row should earn less each time.

## 2E. Costs of sailing
Add daily costs while sailing: crew wages and food, taken from gold each day. Show them on the
HUD. If gold runs out, crew morale drops (show a warning; no mutiny yet). Add a Provisions item
in the market to buy food.
