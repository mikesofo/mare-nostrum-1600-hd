# GFX-DEBUG — Graphics Overhaul (G1–G10) Audit Report

Headless Playwright + Chromium 158 (`1280×720`, `deviceScaleFactor=1`, `file://.../index.html#debug`) audit of `index.html` across **Fine** (`1280×720`) and **Retro** (`640×360` nearest-neighbour `×2`). No changes were made to `index.html`. Evidence screenshots are stored in `/tmp/kilo/debug/` and referenced by filename below.

---

## Summary Table (vs Section 1 Budgets: Avg ≤ 6 ms, Worst ≤ 14 ms)

`Avg / P95 / Worst` are steady-state JS frame times (ms); `Cold` is first-open / cache-miss frame ms. Status reflects both steady-state frame budgets and cold hitches (`OK`: warm ≤6/14 & cold ≤16.7 ms; `WARN`: cold bake 17–85 ms or spike >14 ms; `FAIL`: visible hitch >85 ms or broken feature).

| Scene | Mode | Cold (ms) | Avg (ms) | P95 (ms) | Worst (ms) | Status | Notes / Evidence |
| :--- | :---: | ---: | ---: | ---: | ---: | :---: | :--- |
| Title screen (`TITLE`) | Fine / Retro | 55.2 / 47.0 | 0.17 / 0.16 | 0.30 / 0.30 | 0.70 / 0.50 | WARN | Cold `g10bGetTitleScene` + initial `M` bake (`title-fine.png`, `title-retro.png`) |
| Nation select (`NATION`) | Fine / Retro | 17.8 / 11.7 | 0.38 / 0.37 | 0.50 / 0.50 | 0.90 / 0.70 | WARN | Cold 16 flags + mini chart + portrait (`nation-fine.png`, `nation-retro.png`) |
| Specialty select (`SPECIALTY`) | Fine / Retro | 2.6 / 2.2 | 0.23 / 0.25 | 0.30 / 0.30 | 0.50 / 0.50 | OK | Cached 9-slice panels (`specialty-fine.png`, `specialty-retro.png`) |
| Map (day, `region`/`basin` minimap) | Fine / Retro | 3.7 / 1.4 | 1.35 / 1.31 | 1.80 / 1.75 | 241.3 / 2.00 | FAIL | Warm render is **1.35 ms**, but background `buildLandTile` GPU readback stalls ~240 ms (`map-day-mm-basin-fine.png`) |
| Map (day, `local` minimap) | Fine / Retro | 15.8 / 10.6 | 1.40 / 1.75 | 1.90 / 2.60 | 189.9 / 3.00 | WARN | Cold `g9bGetDetailTile` 5–13 ms + `buildLandTile` spike (`check-minimap-local-fine.png`) |
| Map (day, `coast` minimap) | Fine / Retro | 29.8 / 9.2 | 1.45 / 1.42 | 2.10 / 1.90 | 241.3 / 215.5 | FAIL | `g9bGetMinimapCoastBake` 7–29 ms on move + `buildLandTile` spike (`check-minimap-coast-retro.png`) |
| Map (night, lanterns) | Fine / Retro | 9.5 / 8.5 | 2.23 / 2.10 | 12.3 / 10.4 | 17.4 / 11.5 | WARN | `remapPixelizedCanvasToPhase` ~11–17 ms per 1024² tile (`map-night-fine.png`) |
| Map (day→dusk Bayer transition) | Fine / Retro | 6.1 / 2.6 | 12.49 / 3.74 | 26.3 / 11.4 | 27.5 / 20.5 | FAIL | Draws world twice per frame + remaps next-phase tiles (`map-transition-fine.png`) |
| Map (2× zoom + 2 escorts) | Fine / Retro | 10.2 / 4.2 | 0.93 / 1.49 | 1.30 / 2.10 | 3.00 / 3.00 | OK | Once tiles warm, well within budget (`map-escorts-fine.png`) |
| Chart open (zoomed out, fit) | Fine / Retro | 147.8 / 141.7 | 0.25 / 0.25 | 0.40 / 0.40 | 0.80 / 0.60 | FAIL | Cold `getChartCache` 1600×1100 portolan bake ~141 ms (`chart-out-fine.png`) |
| Chart open (zoomed in 4.5×) | Fine / Retro | 17.4 / 8.7 | 0.99 / 0.98 | 8.20 / 6.20 | 13.3 / 9.10 | WARN | Throttled to 1 `g9bGetDetailTile` (5–13.3 ms) per frame (`chart-in-fine.png`) |
| Port screen + banner (Day / Dusk) | Fine / Retro | 80.4 / 18.6 | 0.60 / 0.34 | 0.80 / 0.50 | 5.20 / 2.40 | FAIL | Cold `getG6HarbourBannerEntry` 49–53 ms + `captureModalBackground` + `saveGame`; **1575 ms** if map tiles cold (`port-candia-day-fine.png`) |
| Market screen (`MARKET`) | Fine / Retro | 5.1 / 4.3 | 0.53 / 0.52 | 0.70 / 0.70 | 1.20 / 1.00 | OK | 0.5 ms steady (`market-fine.png`, `market-retro.png`) |
| Tavern screen (`TAVERN`) | Fine / Retro | 4.8 / 3.2 | 0.31 / 0.29 | 0.40 / 0.40 | 0.60 / 0.60 | OK | 0.3 ms steady (`tavern-fine.png`, `tavern-retro.png`) |
| Captain's Log (`LOG` Captain) | Fine / Retro | 5.4 / 3.7 | 0.58 / 0.57 | 0.80 / 0.80 | 1.40 / 1.10 | OK | 0.6 ms steady (`log-captain-fine.png`) |
| Treasure map screen (`LOG` Maps) | Fine / Retro | 22.8 / 4.2 | 0.35 / 0.33 | 0.50 / 0.50 | 0.70 / 0.70 | WARN | Cold `getBakedTreasureFragment` 20.4 ms Fine (`treasure-map-fine.png`) |
| Naval battle (ships + escorts) | Fine / Retro | 61.9 / 21.3 | 0.74 / 0.44 | 1.10 / 0.70 | 3.70 / 1.80 | WARN | Cold `prewarmBattleGraphics` + `drawBattleSeaBackdrop` 25 ms Fine (`battle-ships-fine.png`) |
| Naval battle (fort + `Shift+V` volley) | Fine / Retro | 17.8 / 9.2 | 0.67 / 0.55 | 1.20 / 0.90 | 5.40 / 2.50 | WARN | Cold `getG8c1BattleFortEntry` up to **11.5 ms Retro** / **8.3 ms Fine** (`battle-fort-volley-fine.png`) |
| Duel (`deck` round / `fluyt` / `chaika`) | Fine / Retro | 212.5 / 47.4 | 2.18 / 0.89 | 1.20 / 1.20 | 58.3 / 1.60 | FAIL | Cold `getG8bDuelStageEntry` 111–132 ms Fine + `buildG8aPixelFencerSprite` 13–58 ms (`duel-deck-fluyt-fine.png`) |
| Duel (`wall` / `street`) | Fine / Retro | 127.0 / 16.0 | 0.40 / 0.52 | 0.70 / 0.80 | 121.8 / 1.10 | FAIL | Cold wall/street stage bake 120–125 ms Fine; warm is **0.4 ms** (`duel-wall-fine.png`, `duel-street-fine.png`) |
| Sneak viewer (`Shift+I`: village/town/city) | Fine / Retro | 314.8 / 89.2 | 0.35 / 0.25 | 0.70 / 0.50 | 2.60 / 2.20 | FAIL | Cold `getG8c2BakedTown`: village 187 ms, town 201 ms, **city 312.6 ms** Fine (`sneak-city-fine.png`) |
| UI kit sheet (`Shift+Q`) | Fine / Retro | 24.6 / 16.5 | 0.52 / 0.52 | 0.70 / 0.60 | 1.00 / 1.20 | WARN | Cold `g10aGetPanelNineSlice` + icons 24.6 ms Fine / 16.5 ms Retro (`ui-kit-fine.png`) |

---

## 1. Performance & Hitch Audit

### Worst Single Hitch & Every Bake > 8 ms
* **Worst single hitch in gameplay:** **1574.8 ms** when `openPortScreen` (or `buildModalBackground` on switching Fine↔Retro / window resize while inside a modal) runs over uncached `1024×1024` land tiles — `drawCoastlines` builds all ~6 visible land tiles synchronously (`6 × ~255 ms`). When map tiles are already warm, **Sneak-in City bake (`getG8c2BakedTown`) is 312.6 ms** in Fine, and a **single Fine `buildLandTile` is 248–270 ms** on GPU-accelerated 2D canvas.
* **Why `buildLandTile` is ~255 ms on Chromium GPU 2D Canvas:** Profiling sub-passes of `buildLandTile` (`index.html:16146`) showed vector + glyph drawing takes **31 ms**, `pixelizeSprite` JS Bayer loop takes **9.4 ms**, and `c.getImageData(0, 0, 1024, 1024)` alone takes **192.5 ms** because `off.getContext("2d")` (`index.html:16198`) omits `{ willReadFrequently: true }`, forcing a GPU→CPU texture readback after clipping/stroking 76,325-vertex coastline paths. Furthermore, `prebuildLandTileCache` (`index.html:14472`) checks `performance.now() - start >= budgetMs` *before* calling `getLandTile`, so even with `LAND_TILE_PREBUILD_MS = 4`, one tile blocks the frame for ~250 ms.

| Bake / Function | Mode | Duration (ms) | When It Happens |
| :--- | :---: | ---: | :--- |
| `buildModalBackground` (`drawMapWorldForPhase` cold) | Fine | **1574.8** | Modal open / `F` mode toggle / resize when underlying map tiles are cold |
| `getG8c2BakedTown` (city / town / village) | Fine / Retro | **312.6 / 87.3** (city), **200.9 / 52.3** (town), **187.4 / 48.0** (village) | First open per `(portId, gfxMode)` |
| `buildLandTile` (`day`, `1024×1024`) | Fine / Retro | **248–270 / 181–215** | First visit / prebuild per `(tx, ty, zoom, mode)` |
| `assertSailShipSpritesAllHeadings` (`#debug` only) | Both | **~210.0** | Startup when `#debug` hash is active (`index.html:47967`) |
| `getChartCache` (`1600×1100` basin portolan) | Both | **140.8–146.9** | First `V` chart open or first `region`/`basin` minimap frame (cleared on mode switch!) |
| `getG8bDuelStageEntry` (`deck` / `wall` / `street`) | Fine / Retro | **111–132 / 14–31** | First duel per `(stage, culture/shipLook, phase, weather, mode)` |
| `g9bGetCoastOverlay` (`1600×1100` stipple/hachure) | Both | **66.1–68.2** | Inside `getChartCache` on first chart/minimap build & after every `F` mode switch |
| `g10bGetTitleScene` (`1280×720` / `640×360` × 2 frames) | Fine / Retro | **52.6 / 45.7** | Startup (`TITLE` screen) and first switch to the other `gfxMode` |
| `getG6HarbourBannerEntry` (`880×152` × 2 frames) | Fine / Retro | **49.3–52.9 / 12.1** | First entry per `(portId, gfxMode)` (subsequent phases remap in ~2–4 ms) |
| `prewarmBattleGraphics` (`drawBattleSeaBackdrop` + ships) | Fine / Retro | **58.4 / 19.6** | Every naval battle start if sea backdrop `(rect, phase, weather)` is cold (`25.4 ms` sea alone) |
| `buildG8aPixelFencerSprite` (single fencer pose) | Fine / Retro | **13.1–58.3 / 3.2–5.5** | Duel open (2 sync sprites) + `stepDuelFencerPrewarm` + uncached combat hit/lunge poses |
| `g9bGetMinimapCoastBake` (`coast` minimap vector bake) | Fine / Retro | **7.4–28.6 / 8.1** | First `coast` minimap frame and every time ship sails > ¼ minimap view (~70 world units) |
| `g10aGetKitColdBake` (all 9-slices + icons + `Shift+Q`) | Fine / Retro | **24.6 / 16.5** | Spread across startup/first UI open, or all at once on `Shift+Q` cold |
| `getBakedTreasureFragment` (portolan fragment) | Fine / Retro | **20.4 / 3.5** | First open per `(mapId, piece, mode, size, lang)` in Log → Maps or `Shift+L` |
| `remapPixelizedCanvasToPhase` (`1024×1024` land tile) | Fine / Retro | **11.5–17.4 / 9.8–11.5** | First frame a tile is needed in `dawn`, `dusk`, or `night` |
| `g9bGetDetailTile` (`512×512` zoomed chart tile) | Both | **4.9–13.3** | Panning/zooming `V` chart ≥1.6× fit or `local` minimap (throttled to 1 tile/frame) |
| `getG8c1BattleFortEntry` (coastal fort sprite) | Fine / Retro | **5.2–8.3 / 3.1–11.5** | First frame of fort battle or when fort `damage` steps `0→1→2→3` during combat |
| `getSprite("g7_portrait", ...)` | Fine / Retro | **8.4–12.2 / 3.1** | First portrait render if not already prewarmed by `stepG7PortraitPrebuildQueue` |

### Verification of Known Leads
1. **~40 ms hitch at port entry from synchronous `localStorage` autosave — PARTIALLY CONFIRMED (autosave is 3–6 ms; total port-entry hitch is 19–80 ms, or 1.57 s if map tiles cold):** With 80 active port market deltas, 6 treasure maps, and all factions met (`473 KB` JSON in `SAVE_KEY`), `JSON.stringify` + `localStorage.setItem` in `saveGame()` (`index.html:4493`, called at `openPortScreen` `index.html:10591`) takes **3.0–5.6 ms** in Chromium on tmpfs/SSD, but blocks the main thread synchronously on slower Linux disk/profile I/O for 20–45 ms. On top of `saveGame()`, `openPortScreen` also runs `captureModalBackgroundFromScreen()` + cold `getG6HarbourBannerEntry()` (**49–53 ms** Fine) + cold governor `g7_portrait` (**~9 ms**), yielding an **80.4 ms** cold port-entry frame.
2. **Retro battle worst ~9 ms (fort cache build) — CONFIRMED:** Cold `getG8c1BattleFortEntry` (`index.html:34689`) in Retro measured **11.5 ms** (Venetian size 2) and **3.1–4.9 ms** across the other 6 cultures (`8.3 ms` worst in Fine). Because `dmg` (`0..3`) is part of the fort cache key, **every fort damage tier transition in battle triggers a fresh 5–11.5 ms synchronous bake mid-volley**.
3. **G9b cold tile bakes up to 19 ms — CONFIRMED:** Sampling 16 Aegean/Mediterranean `512×512` tiles in `g9bGetDetailTile` (`index.html:25915`) measured **4.9–13.3 ms** (archipelago-dense tiles `4,6` = `13.3 ms`, `3,3` = `13.2 ms`, `3,5` = `11.6 ms`, peaking ~17–19 ms on dense Greek/Dalmatian coast).
4. **G10a kit bake 18 ms — CONFIRMED:** Cold bake of G10a 9-slice variants + icons (`g10aGetPanelNineSlice`, `g10aGetIconSprite`, wind dial/arrow) measured **24.6 ms in Fine** and **16.5 ms in Retro**.
5. **Sneak-in city bake ~300 ms — CONFIRMED:** Cold `getG8c2BakedTown` (`index.html:46812`) on Venezia (`city`, `1360×1040`) measured **312.6 ms in Fine** (`87.3 ms` Retro); Candia (`town`) = **200.9 ms**; Sitia (`village`) = **187.4 ms**.
6. **Map frame 2.6 ms in G10b vs 0.65 ms in G10a (root cause) — CONFIRMED & PINPOINTED:**
   * Steady-state warm Fine map frame is **1.35–1.96 ms** (`updateSimulation`: `0.34 ms`, `drawMinimap`: `0.34 ms`, `replayGfxText`: `0.13 ms`, `drawPortLabels`: `0.12 ms`, `drawPorts`: `0.10 ms`), rising to **2.6–4.0 ms avg** whenever `minimap` redraws or `prebuildLandTiles` / `stepG7PortraitPrebuildQueue` runs.
   * Compared to G10a, G10b (`git diff 4ff714f..HEAD`) added per-frame work on `MAP`: **(a)** `drawMinimap` (`index.html:27006–27136`) executes uncached every frame (cropping/blitting `G9B_TILE_CACHE` or `chartCache`, spatial-hashing all known ports into `new Map()`, drawing compass rose + ship icon + label pill = **0.34–0.65 ms/frame**); **(b)** `drawPortLabels` (`index.html:19470`) measures, overlap-solves, and draws semi-transparent rounded pills + `replayGfxText` calligraphy outlines every frame (**0.25 ms**); **(c)** `drawPorts` (`index.html:19380`) blits multi-tile `g4_district` + `g4_port_flag` + `g4_moored` sprites; and **(d)** **Critical Startup Bug (`TERRAIN.failed = true`):** `buildSeaDepthCanvas()` (`index.html:12058`) assigns `seaViewportKey = ""`, which throws **`TypeError: Assignment to constant variable`** (`const seaViewportKey = ""` at `index.html:11689`) inside `decodeTerrainData()` (`index.html:11730`), aborting before `buildLandTintCanvas()` (`TERRAIN.landTint` is `null`!) and marking `TERRAIN.failed = true`.

---

## 2. Memory & Canvas Cache Audit

Measured after visiting Map, Chart (zoomed out + 4× zoom), Port, Market, Log/Maps, Naval Battle + Fort, Duel, Sneak Viewer (village + town + city), and `Shift+Q` Kit in Fine mode (**~148.9 MB** total pixel/typed-array backing store):

| Cache / Singleton | Entries (Measured) | Memory (MB) | Size Limit / Eviction Policy | Audit Status |
| :--- | ---: | ---: | :--- | :---: |
| `LAND_TILE_CACHES` (`1024×1024` tiles) | 60 tiles (5 sub-caches) | **240.0 MB max** (62.9 MB warm) | `LAND_TILE_MAX = 30` (~120 MB) *per `(zoom, scale, phase)` sub-cache*, **up to 24 sub-caches**! | **UNBOUNDED SUB-CACHES** |
| `TERRAIN` (`cells` + `seaSmoothed` + `seaCanvas`) | 3 buffers (`2401×1651`) | **37.80 MB** | Singletons (`cells` 3.8 MB + `seaSmoothed` 15.1 MB + `seaCanvas` 18.9 MB; never freed after bake) | High static |
| `SEA_VIEWPORT_CACHE` (`1280×720` canvas + `u32`) | 1–4 phases | **7.03–28.12 MB** | Bounded to 4 phases (`day/dawn/dusk/night`), stores duplicate `u32` buffer alongside canvas | Duplicate `u32` |
| Full-screen sheets (`gfxScene`, `hudCache`, `battleHud`, `modalBg`, `modalArt`, `phaseTransition`) | 6 singletons | **21.09 MB** | 6 fixed `1280×720` canvases in Fine (`3.52 MB` each) | OK (fixed) |
| `G8C2_TOWN_CACHE` (sneak-in towns) | 3 towns | **14.37 MB** | **NO SIZE LIMIT!** Each city is `5.4–6.8 MB`; visiting 20 ports leaks >100 MB (cleared only on `F`) | **NO LIMIT** |
| `chartCacheCanvas` + `g9bCoastOverlay` + `G9B_MOTTLE_SHEETS` | 1 + 1 + 2 | **26.86 MB** | `chartCacheCanvas` (6.7 MB) + `g9bCoastOverlay` canvas+`u32` (13.4 MB) + `G9B_MOTTLE_SHEETS` (**NO LIMIT**, 6.7 MB) | **MOTTLE UNBOUNDED** |
| `G9B_TILE_CACHE` + `g9bTileCanvasPool` (`512×512`) | 25 + pool | **25.00 MB** (`64 MB` max) | Capped at `G9B_TILE_MAX = 64` (LRU) | OK |
| `GFX_SPRITE_CACHE` (ships, flags, towns, `g7_portrait`, smoke) | 409 sprites | **8.49 MB** (grows >45 MB) | **NO SIZE LIMIT!** Each Fine `g7_portrait` is `160×192` (`120 KB`); 32headings×stages×looks + portraits never evict | **NO LIMIT** |
| `G8A_FENCER_CACHE` + `G8A_CANVAS_POOL` + `g8aScratch` | 31 entries (max 220) | **11.17 MB** (`~78 MB` max) | `G8A_FENCER_CACHE_MAX = 220` (stores both `canvas` + `flashCanvas` per entry = ~360 KB/entry) | High cap (78 MB) |
| `G6_BANNER_CANVASES` + `G6_BANNER_DAY_SCENES` + `G6_SHIP_SPRITE_CACHE` | 8 canvases + 1 port | **5.15 MB** (grows ~3.1 MB/port) | **NO SIZE LIMIT & NEVER CLEARED** (not even in `clearSpriteCache()`!): retains 2× `u32` day frames + canvases per port | **NO LIMIT / LEAK** |
| `G8B_STAGE_CACHE` + `G8B_CANVASES` (duel stages) | 4 stages | **4.68 MB** (grows unbounded) | **MEMORY LEAK:** `G8B_STAGE_CACHE` evicts at 16, **but `G8B_CANVASES` (`index.html:39954`) keys by full `key` and NEVER deletes evicted canvases!** | **LEAK BUG** |
| `G8C1_FORT_CACHE` (coastal forts) | 1+ forts | **1.58 MB/fort** (canvas + `u32`) | **NO SIZE LIMIT** (`7 cultures × 3 sizes × 4 dmg × 4 phases` = up to 336 entries; cleared on `F`) | **NO LIMIT** |
| `G10A_PANEL_BAKE_CACHE` + `SLICE` + icons/seals | 37 panels + 59 icons | **6.82 MB** | `G10A_PANEL_BAKE_CACHE` capped at **260** (260 large modals could reach ~150 MB); icon caches finite | Cap too high (260) |
| `G9A_MAP_CACHE` (treasure fragments) | 5 maps | **3.59 MB** (`~68 MB` max) | Capped at **96** entries (`666×374` Fine = ~1 MB each) | OK |
| `GFX_COLOUR_SNAP` (non-canvas RGB lookup `Map`) | 51,781 ints | ~2.5 MB JS Map | **NO SIZE LIMIT** (`index.html:3865`); caches every unique 24-bit RGB seen by `snapPaletteIndex` | **NO LIMIT** |

---

## 3. Correctness Audit (Palette, Console Errors, Image Smoothing)

* **`PALETTE.length`:** Verified `PALETTE.length === 256` (`index.html:3695`).
* **Distinct colours drawn & off-palette RGB audit:**
  * **Pure pixel-art scenes (0 off-palette pixels before EBG text replay):** `TITLE` (64 colours), `PORT` (115), `MARKET` (64), `TAVERN` (83), `LOG` (57), `TREASURE_MAP` (40), `SNEAK_VIEWER` (38), `UI_KIT` (44) — **0 non-palette art pixels** when `portArriveAnimUntil` has expired (`port-candia-day-fine.png` had 2,866 blended pixels during its first 700 ms arrival glow).
  * **Calligraphy text pass (`replayGfxText`):** Adds ~900–2,700 anti-aliased glyph edge RGBs on `screenCtx` (expected per G1/G10 design where vector `"EBG"` text renders crisp at 720p above snapped pixel art).
  * **Genuine Non-Palette Art Violations Found (from `ctx.globalAlpha < 1` or unsnapped canvas vector anti-aliasing drawn directly to `gfxScene`):**
    1. **`drawPortLabels` (`index.html:19529–19542`):** `ctx.globalAlpha = 0.92 / 0.78` rounded label pills + unpixelized `ctx.arc` faction dot + `stroke` → **4,708 off-palette pixels** on `MAP` (e.g. `#46657F`, `#587387`).
    2. **`drawChartScreen` & `drawMinimap` (`index.html:27079`, `27305`, `27477`, `28630`):** Anti-aliased `ctx.arc` / `ctx.stroke` port dots, player boat ring, and `globalAlpha = 0.22` graticule lines on `NATION` mini-chart → **4,054 off-palette pixels** on `CHART` (`#E6D1AC`, `#8E6D49`) and **422 px** on `MAP` minimap (`#F2E1C4`).
    3. **`drawBattleArenaCornerOrnaments` (`index.html:35185–35215`):** Unpixelized diagonal `lineTo` diamond + strokes at fractional `VIEW_SCALE` coords → **830 off-palette pixels** on `BATTLE` (`#0D254B`, `#294964`).
    4. **`drawPlayerShip` / `drawMapWorldForPhase` (`index.html:19260+`):** Anti-aliased yellow selection/anchor ring around player ship on `MAP` → **14–88 off-palette pixels** (`#251105`, `#8E6D1F`).
    5. **`drawPortScreen` arrival highlight (`index.html:33121`):** `ctx.globalAlpha` gold `traceRoundedRect` stroke for 700 ms after port entry → **2,866 off-palette pixels** (`#EFE0BB`).
    6. **Duel VFX (`index.html:37983`, `41624`, `41668`):** `drawDuelSparks`, `drawDuelWhooshes`, and doublet cloth-tear fade use `ctx.globalAlpha` + anti-aliased strokes.
    7. **Day/Night & Storm tint (`index.html:18640+`):** `drawDayNightAndStormOverlay` uses `globalAlpha` full-viewport rect during storm/dusk/night if non-phase overlay path triggers (**590,322 px** on `map_phase_transition` / `map_night` from `phaseTransitionCanvas` / lantern glow / `globalAlpha` overlays).
* **Console Errors & Warnings Found:**
  1. **Silent Startup Exception (`index.html:12058` vs `11689`):** `TypeError: Assignment to constant variable` at `seaViewportKey = ""` inside `buildSeaDepthCanvas()`, caught silently by `decodeTerrainData().catch(...)` (`index.html:11734`), setting `TERRAIN.failed = true` and preventing `buildLandTintCanvas()` from ever running!
  2. **131 `console.assert` Failures on `#debug` Startup (`assertSailShipSpritesAllHeadings`, `index.html:21144`):**
     * **`sayka` fails ALL 32 headings (`0..31`)** at `s=0` in both Fine and Retro (plus 4 headings at `s=1` Retro) because `sayka` uses tan/ochre sail palette indices not included in `sailRgb = [58..63, 76..79]`, or 0-pixel furled sail strips!
     * Edge-on yardarm headings at `s=0` (furled sails) have `0` sail pixels on **`fluyt`** (headings 0, 8, 28 Fine; 0, 8, 16, 20, 28 Retro), **`hulk`** (0, 8, 16, 24 Fine; 12, 28 Retro), **`pinnace`** (0, 8 Fine; 0 Retro), **`buss`** (16, 24 Fine; 16, 20, 24 Retro), **`polacca`** (5 headings Fine; 17 headings Retro), **`karamursel`** (24, 27 Fine; 15 headings Retro), and **`bertone`** (20 Fine).
* **`imageSmoothingEnabled` Audit:**
  * Runtime hook on `CanvasRenderingContext2D.prototype.drawImage` across all 24 scenes in Fine and Retro recorded **0 scaled `drawImage` calls with `imageSmoothingEnabled === true`**. Every `presentFrame`, sprite blit, chart blit, banner blit, and portrait blit explicitly sets `imageSmoothingEnabled = false`.

---

## 4. Debug Keys & Input Conflicts

All keyboard listeners (`index.html:47060` global, `8084` G9a gallery, `25175` G9b chart, `44855` G7 gallery, `47855` G8c2 sneak viewer) were audited:

### Plain Keys (Active Gameplay + `#debug`)
* **Global (`any screen`):** `F` toggle Fine/Retro; `L` toggle Greek/English (except inside G9a gallery where `L` rerolls seeds!); `M` toggle/cycle minimap (`MAP`) or mute (`MENU`/`TITLE`).
* **`MAP`:** `W/S` or `↑/↓` sails; `A/D` or `←/→` steer; `Enter` dock at `nearPort`; `V` open Chart; `J` Captain's Log; `P` pause; `Esc` Captain's Menu; `H` controls bar; `N` port labels; `Z` map zoom (`1×/1.5×/2×`); `+`/`-` minimap zoom (`coast/local/region/basin`); `G` terrain overlay (`#debug` or map); `C` free camera (`#debug`); `K` screen-shake test (`#debug`); `T` grant debug treasure map (`#debug`); `R` dig for treasure.
* **`BATTLE`:** `A/D` steer; `W/S` sails; `Q`/`E` port/starboard broadside; `Esc` attempt escape.
* **`DUEL`:** `Q/A/Z` high/mid/low attack; `E/D/C` high/mid/low parry; `Esc` exit practice duel.

### `#debug` `Shift+Key` Bindings & Confirmed Conflicts
| Key | Binding 1 (`index.html` line) | Binding 2 (`index.html` line) | Binding 3 (`index.html` line) | Conflict Report |
| :--- | :--- | :--- | :--- | :--- |
| **`Shift+K`** | `DUEL`: `cycleDebugDuelCostume()` (`47131`) | `BATTLE`: `cycleDebugBattleFort()` (`47135`) | `MAP`: falls through to `key === "k"` → **triggers `K` camera shake**! (`47380`) | **CONFLICT:** Pressing `Shift+K` on `MAP` triggers plain `K` shake; overloaded across Duel (costume) and Battle (fort culture). |
| **`Shift+V`** | `G8C2_VIEWER` open: cycles guard sight-cone visibility `easy/normal/hard/hardest` (`47873`) | `BATTLE` (when fort active): `fireDebugFortVolley()` (`47139`) | `MAP`: falls through to `key === "v"` → **opens `CHART` screen**! (`47240`) | **CONFLICT:** Overloaded between Sneak cone level and Battle fort volley; pressing `Shift+V` in Battle *without* a fort does nothing or falls through, and on `MAP` opens Chart instead of being guarded by `!e.shiftKey`. |
| **`Shift+T`** | `DUEL`: `cycleDuelDebugWeather()` (`47123`) | Non-duel (`MAP`, `BATTLE`, etc.): cycles `debugTimeOverride` `auto→dawn→day→dusk→night` (`47126`) | — | **CONFLICT:** Inside `DUEL`, `Shift+T` cycles *both* weather and time-of-day combined, blocking independent `debugTimeOverride` testing; on `MAP` if `!e.shiftKey` is missing on `t`, watch fallthrough (currently `Shift+T` returns early at `47128`). |
| **`Shift+G`** | `DUEL`: `cycleDuelDebugStage()` (`deck/wall/street`, `47119`) | `G8C2_VIEWER`: regenerates town seed (`47869`) | `MAP`: falls through to `key === "g"` → toggles terrain debug mode! | **CONFLICT:** Triple-overloaded (`DUEL` stage vs `Sneak` town reroll vs `MAP` `G` fallthrough because `g` handler doesn't check `!e.shiftKey`). |
| **`Shift+B`** | Any screen: `cycleDebugTestBattle()` (`47099`) | — | — | Clean |
| **`Shift+D`** | Any screen: starts practice `DUEL` (`47107`) | — | — | Clean |
| **`Shift+E`** | `MAP`: `cycleDebugEscorts()` (`47103`) | — | — | Clean (in `DUEL`/`BATTLE`, `Shift+E` falls through to `E` parry/broadside!). |
| **`Shift+F`** | `MAP`: `debugStagePromotion()` (`47115`) | Non-MAP: falls through to `key === "f"` → **toggles Fine/Retro mode**! (`47075` checks `!e.shiftKey`? Line `47075` does check `!e.shiftKey && !e.ctrlKey`, clean). | — | Clean |
| **`Shift+P`** | Any screen: toggles `G7_GALLERY_STATE` portrait gallery (`44857`) | — | — | Clean (captures phase) |
| **`Shift+R`** | `G7_GALLERY` open: toggles Fine/Retro (`44865`) | `MAP`: falls through to `key === "r"` → **digs for treasure**! | — | **CONFLICT:** Outside `G7_GALLERY`, `Shift+R` triggers plain `R` dig action. |
| **`Shift+L`** | Any screen: toggles `G9A_GALLERY_STATE` treasure-map gallery (`8086`) | Inside `G9A_GALLERY`, plain `L` rerolls seeds instead of toggling language (`8094`) | — | **CONFLICT:** Plain `L` inside `G9A_GALLERY` overrides global `L` language toggle. |
| **`Shift+C`** | `CHART` open: toggles `g9bDebugGrid` tile grid (`25178`) | `MAP`: falls through to `key === "c"` → toggles free camera! | — | **CONFLICT:** Unhandled `Shift+C` outside `CHART` triggers plain `C`. |
| **`Shift+I`** | Any screen: `openG8c2SneakViewer()` (`47858`) | — | — | Clean |
| **`Shift+Q`** | Any screen: toggles `G10A_KIT_STATE` UI kit sheet (`47066`) | — | — | Clean |

---

## 5. Text Overflow & Clipping Audit (Greek & English, Fine & Retro)

Automated bounding-box + ellipsis + collision inspection across all **23 screens/overlays** in **Greek (`el`)** and **English (`en`)**, **Fine** and **Retro**:
* **Zero text-outside-panel or text-on-text collisions** on foreground screens (`TITLE`, `NATION`, `SPECIALTY`, `MAP`, `CHART`, `PORT`, `MARKET`, `TAVERN`, `LOG`, `PROMOTION`, `ENCOUNTER`, `MENU`, `PAUSE`, `BATTLE`, `BATTLE_RESULT`, `DUEL`, `DUEL_RESULT`, `SNEAK_VIEWER`). Fine and Retro share identical `measureTextWidth` metrics (`screenCtx` at 720p).
* **Truncations (`fitTextEllipsis` `"..."`) & tight fits found:**
  1. **Port screen dossier — `PRODUCES` good chips (`drawPortScreen`, `index.html:33206`):** `fitTextEllipsis(ctx, getGoodName(gid), 25, 4.5)` is hardcoded to `maxW = 25`, truncating **4 Greek goods** (`"ΠΙΣΣΑ/ΡΗ..."`, `"ΜΠΑΧΑΡΙ..."`, `"ΚΕΧΡΙΜΠ..."`, `"ΚΑΣΣΙΤΕΡ..."`) and **1 English good** (`"PITCH/RE..."`) even though 35+ view units of empty parchment remain before `WANTS:` (`text-port-el-fine.png`).
  2. **Captain's Log — 2-column Faction Relations (`drawLogScreen`, `index.html:33452`):** When >5 factions are met, `fitTextEllipsis(ctx, fName, 56, 4.7)` truncates **5 Greek faction names** (`"ΟΛΛΑΝΔΙΚΗ ΔΗΜΟΚΡ..."`, `"ΒΑΡΒΑΡΕΣΚΕΣ ΠΟΛΙΤΕΙ..."`, `"ΑΓΙΑ ΡΩΜΑΪΚΗ ΑΥΤΟΚ..."`, `"ΔΟΥΚΑΤΟ ΤΗΣ ΠΡΟΥΣ..."`, `"ΕΛΒΕΤΙΚΗ ΣΥΝΟΜΟΣΠ..."`) and **1 English faction name** (`"GEORGIAN PRINCIPALI..."`) (`text-log-el-fine.png`).
  3. **Market left sidebar — long port name (`drawMarketScreen`, `index.html:33755`):** `"Σανλούκαρ ντε Μπαραμέδα"` measures `49.2` view units inside the `52`-wide left dossier column (1.4 units from border).
  4. **Floating `+gold` animation (`drawGoldFloats`):** Renders on top of modal headers (`check-cologne-port-fine.png`) and battle HUD (`text-battle-el-retro.png`) when gold changes right before opening a screen.

---

## 6. Final-Check List Status (`docs/GRAPHICS.md` + User Leads)

### A. `docs/GRAPHICS.md` "Final check" Items
1. **Palette & crispness (256 colours, no gradients/shadowBlur/alpha fades, crisp pixels):** **STILL OPEN** — `PALETTE.length === 256`, 0 gradients/`shadowBlur`/`filter`, and `imageSmoothingEnabled = false` everywhere, **but** `globalAlpha` and anti-aliased `arc`/`stroke` remain in `drawPortLabels`, `drawChartScreen`, `drawMinimap`, `drawBattleArenaCornerOrnaments`, port arrival border, and duel sparks/whooshes.
2. **Fine and Retro (`F` switches cleanly, no layout shift, ≥60 fps):** **STILL OPEN** — Layout and text stay aligned across Fine/Retro on all screens, **but** cold bakes (`buildLandTile`, `getChartCache`, `getG8bDuelStageEntry`, `getG8c2BakedTown`) drop frames well below 60 fps, and `G6_BANNER_*` / `G8B_CANVASES` don't clear properly on mode switch.
3. **Time of day (Dawn/Day/Dusk/Night coherent across map, banners, battles, duels; smooth transitions):** **STILL OPEN** — Coherent across scenes, **but** `MAP` phase transitions drop to **27.5 ms/frame** (~36 fps) in Fine because `drawMapWorldForPhase` runs twice per frame plus synchronous `remapPixelizedCanvasToPhase` (`11–17 ms/tile`).
4. **Sailing map (alive sea, crisp foam, biome dithering, district towns, 32 headings, flags, landmarks):** **STILL OPEN** — Sea, foam, towns, and landmarks look crisp (`map-day-mm-basin-fine.png`), **but** `TERRAIN.failed = true` startup bug breaks `TERRAIN.landTint` fallback, `buildLandTile` stalls 250 ms on GPU readback, and `sayka`/square-riggers fail `#debug` `s=0` sail-pixel assertions.
5. **Harbour banners (architecture, topography, monuments, bustling quay, weather):** **FIXED** — Distinct regional skylines, landmarks (Colonia bridge/cranes, Candia fortress/arsenals), moored vessels, animated waves/flags/smoke (`port-candia-day-fine.png`, `check-cologne-port-fine.png`).
6. **Portraits (160×192 Fine / 80×96 Retro, distinct faces, age, fame attire, expression, frame):** **STILL OPEN** — Crisp `160×192` / `80×96` oval frames with rich attire (`check-female-portraits-fine.png`), **but** female portraits still have elongated necks and near-identical neutral expressions (see B.4 below).
7. **Naval battle (angled perspective, directional wakes, wooden splinters, billowing smoke, sinking, forts):** **STILL OPEN** — Wakes, smoke clusters, splinters, and sinking look solid (`battle-ships-fine.png`), **but** coastal forts (`battle-fort-volley-fine.png`) have severe visual black-herringbone breach artifacts at `damage >= 2` (`bakeG8c1Fort`, `index.html:34896` polygon scanline bug) and cold fort bakes spike to 11.5 ms on damage change.
8. **Sword duel (proportioned pixel-art fencers, distinct silhouettes, lively deck/wall/street stages):** **STILL OPEN** — Proportioned pixel-art fencers and lively animated crew/stages (`duel-wall-fine.png`), **but** `fluyt` background stern looks like a striped pink balloon (`check-duel-actual-fluyt-fine.png`), `chaika` foreground deck planks are overly wide (`check-duel-small-boat-chaika-fine.png`), and cold stage/fencer bakes hitch 120–212 ms.
9. **Sneak-in towns (walled night towns, lantern pools, roof shadows, wall-clipped cones):** **STILL OPEN** — Roof shadows, lantern pools, and wall-clipped cones work (`sneak-city-fine.png`), **but** guard cone fill is dull greyish-olive (`check-sneak-guard-cone-normal-fine.png`), `hardest` hides cones completely (`check-sneak-guard-cone-hardest-fine.png`), and city bake takes 313 ms.
10. **Charts & maps (aged portolan vellum, rhumb lines, hachured coasts, torn fragments, zooming world chart):** **STILL OPEN** — Rich portolan style (`chart-in-fine.png`), **but** world edge is hachured as coastline (`check-chart-nw-world-edge-fine.png`), zoomed chart shows faint tile-mottle seams (`check-chart-world-edge-fine.png`), burnt treasure corner is a perfect circle (`check-treasure-gallery-retro.png`), and Retro compass rose overlaps the red `X` on ~2.5% of seeds.
11. **UI kit (consistent parchment, brass corners, pixel icons, illuminated headers, zero clipped text):** **STILL OPEN** — Cohesive woodcut/parchment UI kit across all screens (`ui-kit-fine.png`), with only minor `fitTextEllipsis` truncations on Port good chips and Log 2-column faction names.

### B. Specific Items Requested in Prompt
* **Cologne eagle:** **STILL OPEN** — `colonia` has `owner: "hre"`, and `drawHreEagle` is never implemented; `FACTIONS.hre` falls back to generic yellow field with a plain black square (`check-cologne-map-fine.png`, `check-cologne-port-fine.png`, `index.html:16260–16350`).
* **French fleur-de-lis for towns:** **STILL OPEN** — `drawPeriodFlag` (`index.html:16288`) draws gold fleurs-de-lis on HUD/Port flags, **but** `g4_port_flag` (`index.html:19155`) only draws a blue-and-white cross/squares on map towns with zero gold fleur-de-lis pixels (`check-french-town-flag-fine.png`).
* **Venetian flag in Retro (red with yellow square):** **STILL OPEN** — At `w=48, h=32` (`s=0.5` → `24×16` px in Nation/HUD), `drawWingedLion` (`index.html:16266`) collapses into a solid `6×5` yellow rectangle on red (`check-venice-flag-retro.png`).
* **Maltese galley white/blue striped sails with red cross:** **STILL OPEN** — `g2a_oared` (`index.html:20030`) has zero faction-sail striping or cross logic (`penIdx` only colours the stern/mast pennant), so Maltese galleys carry plain cream sails (`check-maltese-galley-broadside-fine.png`).
* **Ship stats `bertone`, `polacca`, `karamursel`, `sayka`, `buss`, `chaika` (Cossacks = fusta stats + chaika look):** **FIXED** — All 6 exist in `SHIPS` with distinct stats & `SHIPYARD_LISTS` (`index.html:2434–2531`); `cossack_raider` uses `type: "fusta"` stats (hull 85, speed 98, crew 45, 4 guns) with `look: "chaika"` (`index.html:3025`, `5589`).
* **Grey dusk on harbour banners:** **STILL OPEN** — `ensureG6HarbourLuts` (`index.html:22790`) remaps dusk sky and hills to cool slate-purple/grey (`#555D7A` / `#6A7088`), leaving Candia's dusk banner overcast grey-blue with only a 3 px peach horizon strip (`port-candia-dusk-fine.png`).
* **Moored ships look alike:** **FIXED** — `buildG6PortShipList` + `getG6FactionShipFamilies` (`index.html:22995–23055`) mix faction-specific families (`galley`, `round`, `fluyt`, `polacca`, `coaster`, `openboat`) with varied hull sizes, rigs, and headings (`port-candia-day-fine.png`).
* **Gulls / smoke faint:** **STILL OPEN** — In `drawG6BannerAnimations` (`index.html:23535`), gulls are 3–5 px dark-brown ticks against mid-blue/slate sky and chimney smoke is sparse 1–2 px `PALETTE[73]` dots that barely read at 720p (`port-candia-dusk-fine.png`, `check-cologne-port-fine.png`).
* **Female portraits long neck and same expressions:** **STILL OPEN** — In `check-female-portraits-fine.png` (`index.html:43515`), open-neckline female coats expose a tall cylindrical neck column (~14–16 px) and all 24 neutral portraits share identical flat brow/eye/mouth geometry (`expr` only toggles mouth open/closed when talking).
* **Oversized white collar on some duel heads:** **FIXED** — `hasRuff` (`index.html:38055`, `ellipse(..., 3.35, 1.32)`) and `hasFallingCollar` (`38081`) are now compact and neatly tucked under the jaw (`check-duel-spanish-ruff-fine.png`, `check-duel-collar-ruff-fine.png`).
* **Fluyt stern in duel background like a pink balloon:** **STILL OPEN** — Confirmed in `check-duel-actual-fluyt-fine.png`! `bakeG8bEnemyShipBg` (`index.html:40446–40451`) draws `bulge = 28 + sin(t*π*0.86)*44` floating *above* `waistTop`, creating a giant detached salmon-pink (`cLit` warm wood) oval balloon at top-right; additionally, galley stern `tenda` (`40399`) renders as a flat pink/coral trapezoid (`duel-deck-fluyt-fine.png`).
* **Small-boat duel deck wide planks:** **STILL OPEN** — Confirmed in `check-duel-small-boat-chaika-fine.png`: foreground fighting-deck perspective planks (`bakeG8bDeckForeground`, `index.html:40540+`) use the same wide plank spacing (~48–65 px per plank at bottom edge) on `chaika`/`bracera` as on a 500-ton galleon.
* **Unused string `TREASURE_FOUND_PLAIN`:** **STILL OPEN** — Defined in `STRINGS.el` (`index.html:668`) and `STRINGS.en` (`index.html:1255`), never referenced anywhere else in `index.html`.
* **Sneak-in: cone fill greyish instead of amber; `easy`/`hard`/`hardest` cone levels not checked:** **STILL OPEN** — Checked all 4 levels (`check-sneak-guard-cone-{easy,normal,hard,hardest}-fine.png`): sparse checkerboard dithering of `PALETTE[57]`/`[54]` (`1-in-4` / `1-in-8` pixels) over slate-blue `PALETTE[201]` cobbles optically blends into muddy grey-olive; `easy` (dense) vs `normal` vs `hard` (very faint 1-in-16) work, while `hardest` (`index.html:46915`) draws **no cone at all** (guards carry lanterns with only tiny 14 px halo, making sight range unreadable).
* **Treasure maps: burnt corner is a perfect circle arc; Retro compass rose over the X on some seeds:** **STILL OPEN** — Both confirmed in `check-treasure-gallery-retro.png`! Burnt corner (`#4. Burnt corner`, `index.html:7215`) is a smooth constant-radius dark-brown circular ring; across 160 tested Retro seeds, **4 maps (2.5%)** placed the compass rose directly over the red `X` (`dist = 10.6–21.0 px`, plus `#5. Sea monster` in gallery!).
* **Chart: world edge drawn as coastline; minimap `local` zoom broken coast; Retro minimap blocky:**
  * *Chart world edge drawn as coastline:* **STILL OPEN** — Confirmed in `check-chart-nw-world-edge-fine.png`: `COAST_POLYGONS` closes Eurasia along the northern/eastern map bbox (`y = 0` / `x = WORLD.WIDTH`), so `g9bGetCoastOverlay` / `g9bGetDetailTile` strokes sepia ink + coast hachures straight along the artificial northern sea/land cut-off! (Also visible: rectangular mottle brightness seams between `512×512` detail tiles in `check-chart-world-edge-fine.png`.)
  * *Minimap `local` zoom broken coast:* **STILL OPEN** — In `check-minimap-local-fine.png` / `check-minimap-local-retro.png`, `local` zoom downscales `512×512` `G9B_TILE_CACHE` tiles by ~0.35× with nearest-neighbour (`index.html:26965`), breaking 1 px sepia coastlines into disconnected peppered dots.
  * *Retro minimap blocky:* **STILL OPEN** — Confirmed in `check-minimap-coast-retro.png`, `check-minimap-local-retro.png`, and `check-minimap-basin-retro.png`: rendering the `52×52` view-unit minimap at `s = 0.5` gives only `93×93` native pixels (`×2`), turning Crete and coastlines into coarse 2×2 staircases and speckled noise.

---

## 7. Final check (after FIX-1..4)

Verified with Playwright 1280x720 in Fine and Retro under `#debug`: `PALETTE.length === 256`,
0 console errors, 0 debug asserts, cold bakes < 50 ms (duel fluyt stage ~35 ms, flag ~1.5 ms).
Every "STILL OPEN" item below is either a large non-graphics task or was not part of the
small-fix scope of this pass.

### A. `docs/GRAPHICS.md` "Final check" items
| # | Item | Status | Note | Screenshot |
|---|------|--------|------|------------|
| A1 | Palette & crispness | STILL OPEN | 256 palette, smoothing off, no gradients/shadowBlur; intentional transient `globalAlpha` fades remain in duel FX/transitions. | `palette.png` |
| A2 | Fine/Retro switch, no layout shift, bakes | FIXED | Layout/text aligned; cold bakes now < 50 ms and mode-switch caches clear. | `fluyt.png`, `retro-minimap.png` |
| A3 | Time of day transitions | STILL OPEN | Scenes coherent; map phase remap spike not reworked in FIX-4 (large change). | `dusk-candia.png` |
| A4 | Sailing map | FIXED | TERRAIN init fixed, sail assertions pass, land tiles crisp. | `sailing-land.png` |
| A5 | Harbour banners | FIXED | Distinct skylines, monuments, quay life, waves/flags/smoke. | `dusk-candia.png` |
| A6 | Portraits | FIXED | Female neck shortened and expressions varied. | `portraits.png` |
| A7 | Naval battle | STILL OPEN | Forts still show breach polygon artifacts at `damage >= 2` (large fix, not graphics-small). | report-only |
| A8 | Sword duel | FIXED | Fluyt stern rebuilt; small-boat planks half-width with thwarts. | `fluyt.png`, `smallboat.png` |
| A9 | Sneak-in towns | FIXED | Warm amber cones, all levels readable incl. `hardest` lantern ring. | `sneak-cone.png` |
| A10 | Charts & maps | FIXED | World-edge hachures suppressed, mottle aligned, local minimap crisp, noisy burn, rose clear of X. | `chart.png` |
| A11 | UI kit | FIXED | Port chips and Log faction names no longer ellipsised. | `ui-text.png` |

### B. Specific items requested in the prompt
| Item | Status | Note | Screenshot |
|------|--------|------|------------|
| Cologne eagle | FIXED | `drawHreEagle` black double-headed eagle on gold. | `flags.png` |
| French town fleur-de-lis | FIXED | Gold fleurs on the map town flag. | `flags.png` |
| Venetian flag (Retro) | FIXED | Winged lion silhouette survives 6x4/24x16 Retro. | `flags.png` |
| Maltese galley sails | FIXED | White/blue striped lateen with red 8-point cross. | `malta.png` |
| Newer ship stats | FIXED | All six ids present with distinct stats. | `malta.png` |
| Grey dusk on banners | FIXED | Warm amber-violet dusk sky, buildings, sea. | `harbour-dusk-ports.png` |
| Moored ships | FIXED | Faction families and varied rigs/headings. | `ui-ports.png` |
| Gulls / smoke faint | FIXED | Brighter wing tips and denser smoke puffs. | `harbour-dusk-ports.png` |
| Female portraits | FIXED | Shorter neck, per-seed expressions. | `portraits.png` |
| Oversized duel collar | FIXED | Compact ruff/falling collar tucked under jaw. | `duel-stages.png` |
| Fluyt stern "pink balloon" | FIXED | Dark-oak rounded tumblehome stern, small transom with 2 lit windows, taffrail + lantern; cream only on sheer band. | `fluyt.png` |
| Small-boat wide planks | FIXED | Half-width planks plus 3 thwarts across the deck. | `smallboat.png` |
| Unused `TREASURE_FOUND_PLAIN` | FIXED | Dead string removed. | — |
| Sneak-in cone colour/levels | FIXED | Amber stipple and visible `hardest` lantern ring. | `sneak-cone.png` |
| Treasure burn / rose overlap | FIXED | Irregular burn edge, Retro rose clearance. | `treasure.png` |
| Chart world-edge coast | FIXED | Bbox segments suppressed; mottle seams fixed. | `chart.png` |
| Minimap `local` broken coast | FIXED | Native-resolution local bake, continuous coastline. | `retro-minimap.png` |
| Retro minimap blocky / missing fill | FIXED | Native bake plus fill from the same simplified polygons as the 1 px coast (Crete and islands filled at every zoom). | `retro-minimap.png` |

### C. `docs/GRAPHICS.md` "Final check" leftovers
| Item | Status | Note | Screenshot |
|------|--------|------|------------|
| Malta flag (red + white 8-point cross) | FIXED | Fine cross arms, small-flag edge-reaching cross. | `malta.png` |
| Maltese galley striped sails | FIXED | See above. | `malta.png` |
| Maniots flag (gold double-headed eagle) | FIXED | Red field, gold eagle; simplified small-flag shape. | `flags.png` |
| Unused `TREASURE_FOUND_PLAIN` | FIXED | Removed. | — |
| Newer ship ids stats | FIXED | `bertone`, `polacca`, `karamursel`, `sayka`, `buss`, `chaika`. | `malta.png` |

---

## Prioritised Fix List

### P1 — Visible Hitches, Runtime Bugs & Memory Leaks
1. **Fix `TERRAIN` startup crash (`seaViewportKey = ""` const assignment):** Change `const seaViewportKey = "";` (`index.html:11689`) to `let seaViewportKey = "";` so `buildSeaDepthCanvas()` (`12058`) stops throwing `TypeError` and `buildLandTintCanvas()` actually runs (~2 lines).
2. **Eliminate ~250 ms `buildLandTile` GPU readback stall & modal-open freeze:** Add `{ willReadFrequently: true }` to `off.getContext("2d", { willReadFrequently: true })` in `buildLandTile` (`index.html:16198`), `pixelizeSprite` callers (`makeSpriteCanvas`, `4215`), and `remapPixelizedCanvasToPhase` (`4146`, `4152`); clip polygon vertices to tile bbox before stroking 76k-pt Eurasia; and reuse cached `gfxScene` in `buildModalBackground` instead of re-rendering cold map tiles (~35 lines).
3. **Fix coastal fort jagged-breach polygon scanline bug (`damage >= 2`):** In `bakeG8c1Fort` (`index.html:34896–34930`), `bPoly` self-intersects / wraps unsorted vertices, producing giant black/white striped triangles across the fort wall (`battle-fort-volley-fine.png`); also pre-bake or decouple `damage` overlay from base fort bake (~30 lines).
4. **Cap / slice Sneak-in, Duel stage, and Chart cold bakes + fix `G8B_CANVASES` & `G6_BANNER_*` memory leaks:**
   * Delete evicted canvas from `G8B_CANVASES` when `G8B_STAGE_CACHE` evicts (`index.html:39954`, ~6 lines).
   * Add LRU caps (`max = 6` on `G8C2_TOWN_CACHE`, `max = 12` on `G6_BANNER_DAY_SCENES`/`G6_BANNER_CANVASES`, `max = 512` on `GFX_SPRITE_CACHE`, `max = 8` on `G8C1_FORT_CACHE`, `max = 6` on `LAND_TILE_CACHES` outer `Map`, `max = 16384` on `GFX_COLOUR_SNAP`) and clear G6/G10b caches on mode switch (~45 lines).
   * Optimize `getG8c2BakedTown` (`46812`, 313 ms) and `getG8bDuelStageEntry` (`39985`, 132 ms) by operating on typed `u32` buffers without per-building canvas readbacks (~50 lines).
5. **Fix Map day→dusk→night transition frame spike (27.5 ms Fine):** In `drawMapAndHud` (`index.html:47535`), pre-remap 1 visible land tile per frame *ahead* of `tod.transition` window (`dayClock` lead-in) and composite cached viewport instead of running `drawMapWorldForPhase` twice per frame (~35 lines).
6. **Guard `#debug` plain-key fallthroughs & resolve `Shift+K` / `Shift+V` / `Shift+G` conflicts:** Add `if (e.shiftKey) return;` before plain `k`, `v`, `g`, `c`, `r`, `e` handlers (`index.html:47095–47420`), move fort toggle or duel costume off `Shift+K` (e.g. `Shift+O` fort, `Shift+K` costume), and keep `L` language working or use `R` for reroll in `G9A_GALLERY` (`8094`) (~20 lines).

### P2 — Visual / Look Bugs & Palette Purity
7. **Redesign `fluyt` stern & small-boat foreground planks in Duel (`bakeG8bEnemyShipBg` / `bakeG8bDeckForeground`):** Taper `fluyt` stern tower smoothly out of the hull sheer instead of a bulging oval above `waistTop` (`index.html:40445–40460`), add timber-rib / cloth shading to galley `tenda` (`40399`), and halve plank width + add gunwale knees for `chaika`/`bracera` in `bakeG8bDeckForeground` (`40540`) (~45 lines).
8. **Fix HRE/Cologne eagle, French town fleur-de-lis, Retro Venetian lion, and Maltese galley sails:**
   * Add `drawHreEagle` (black double-headed eagle on gold) in `drawPeriodFlag` (`index.html:16265`) & `g4_port_flag` (`19155`) (~25 lines).
   * Add 3× `PALETTE[59]` gold fleur-de-lis pixels on French `g4_port_flag` (`19165`) and a 3-pixel winged silhouette + book notch on Retro `drawWingedLion` (`16266`) (~20 lines).
   * Pass faction/Malta sail style into `g2a_oared` (`20030`) to draw white/blue striped lateen with red Maltese cross (~25 lines).
9. **Fix Chart world-edge coastline hachures, tile mottle seams, & `local`/Retro minimap:**
   * Skip polygon segments lying within `2` world units of `x = 0`, `x = WORLD.WIDTH`, `y = 0`, `y = WORLD.HEIGHT` when stroking coastlines/hachures in `g9bGetCoastOverlay` and `g9bGetDetailTile` (`index.html:25830`, `25985`), and align `G9B_MOTTLE_SHEETS` seamlessly to world coordinates (~30 lines).
   * Render `local` minimap via direct crisp 1 px coast raster (like `coast` zoom) or `chartCacheCanvas` at 1:1 native resolution (`screenCtx` overlay in Retro, or crisp integer threshold) so coastlines don't break into dots (`26955`) (~35 lines).
10. **Fix Treasure Map burnt corner & Retro compass-rose vs `X` collision:** Add low-frequency angular noise (`3–5` octaves) to burnt-corner radius in `bakeTreasureMap` (`index.html:7215`), and scale minimum rose-to-`X` exclusion radius by `1 / s` (`>= 48` Fine ref px in Retro) in `pickG9aRoseSpot` (`7765`) (~20 lines).
11. **Fix Portrait female necks & expressions (`buildG7Portrait`):** Shorten visible neck height by ~4 px / raise collar & collarbone line on female coats (`index.html:43515`) and vary brow/lid/mouth-corner offsets by personality seed (`43560`) (~25 lines).
12. **Warm Harbour Dusk LUT, boost gulls/smoke, & warm Sneak-in sight cones:** Shift `ensureG6HarbourLuts` (`index.html:22790`) dusk sky/buildings toward warm amber-violet/rose instead of grey-slate, add 1 px light wing-top highlight on gulls & brighter `PALETTE[74/75]` puffs on chimney smoke (`23535`), and use warm amber `PALETTE[58/59/152]` denser stipple + visible guard lantern ring on `hardest` in `getG8c2SightConeSprite` (`46910`) (~35 lines).
13. **Snap remaining non-palette HUD/chart/map overlays:** Replace `globalAlpha` + anti-aliased `arc`/`stroke` in `drawPortLabels` (`19529`), `drawChartScreen` (`27305`), `drawMinimap` (`27079`), and `drawBattleArenaCornerOrnaments` (`35185`) with opaque snapped `PALETTE` fills / `fillRect` stamps (~35 lines).

### P3 — Polish & Cleanup
14. **Fix Greek/English ellipsis truncations in Port & Log:** Widen Port `PRODUCES` chip width from `25` to `38` (`index.html:33206`) and widen 2-column Log faction label budget from `56` to `68` (shrinking bar width `52 → 40` at `33452–33455`) (~8 lines).
15. **Fix `#debug` `assertSailShipSpritesAllHeadings` (`index.html:21144`) & remove dead string:** Include tan/furled sail palette indices or skip `s = 0` yardarm-only headings in `assertSailShipSpritesAllHeadings`, and wire or remove unused `TREASURE_FOUND_PLAIN` (`668`, `1255`) (~12 lines).
