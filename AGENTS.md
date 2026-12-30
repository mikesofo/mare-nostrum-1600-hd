# Project rules: Mare Nostrum 1600 (working title)

An ORIGINAL Pirates!-inspired sailing and trading game set around 1600.
No code, text, graphics or music from Sid Meier's Pirates! or any other game. Ideas only.

## Hard rules
- One file: `index.html` (HTML + CSS + JS inline). No external libraries, fonts, CDNs or images.
  Only exception (Step O0): the optional folder `oil/` next to `index.html` holds the painted pictures
  of the Oil display mode. The game must start and play without it (Fine and Retro).
- Must run by double-clicking index.html in Firefox/Chrome on Linux, offline.
- Game data (ports, goods, factions) lives in clearly marked JS objects near the top of the script,
  so it can be edited without touching game logic.
- Save/load via localStorage.
- Keep it playable after every step. Never leave the game broken at the end of a task.
- Small, focused changes. Explain what changed in 3-5 lines when done.
- Commit to git after each working step with a clear message.

## Workflow
- Plan mode: writes/updates docs/PLAN.md only. Does not write game code.
- Code mode: implements one step of docs/PLAN.md at a time.
- Debug mode: tests in the browser, reviews code, lists bugs and fixes them.
- Ask mode: cheap questions, explanations, data checks.

## Style
- Code comments in English. In-game text: see docs/DESIGN.md (language setting).
- Historical flavour matters, but fun beats accuracy.

## Look and language (decided)
- Cartoon/arcade style with a 256-colour feel, like early-90s VGA arcade games, drawn in code.
- 1280x720 canvas (720p), scaled to fit the window, keeping 16:9.
- One fixed 256-colour PALETTE array; all drawing uses only these colours, EXCEPT (Step J6): large areas (sea, land tint, sky, water, backgrounds, panel paper) may use in-between colours in Fine (`gfxSmoothEnabled()`); sprites, ships, buildings, portraits, glyphs, icons and text still use PALETTE only; `PALETTE.length` stays 256; Retro does not change at all.
- Bright saturated colours, thick dark outlines, chunky rounded shapes.
- Bilingual Greek/English with a toggle (key L); all text in STRINGS.el / STRINGS.en; Greek is the default.
## Reading the code (saves credits)
- index.html is large. Use grep to find the section you need and read only that part.
- Keep the table-of-contents comment at the top of the script up to date.
- Never read or edit the FONTS block in index.html. Use font-family "EBG".
- Never read or edit the MAP DATA block in index.html. Use window.MAP_DATA (coast, ports, bbox, lonScale).
- Debug mode: report bugs only (max 10, with line numbers). Code mode does the fixes.

## Embedded data blocks (never read them)
- index.html contains big generated blocks: FONTS, MAP DATA and TERRAIN DATA, each between
  `<!-- === NAME ... === -->` and `<!-- === END NAME === -->`. Never read, grep the inside of,
  or edit these blocks. Use window.MAP_DATA / window.TERRAIN_DATA and the helper functions.
- They are replaced only by the scripts in docs/ (insert-fonts.py, update-fonts.py, insert-map*.py, insert-terrain.py).
- FONTS (Step LG1): EB Garamond with Latin, Latin Extended-A (Polish, Turkish) and Greek; rebuilt by
  `python3 docs/update-fonts.py <dir with the EB Garamond TTFs>`. Cyrillic (LG9a) and the hint arrows (LG13) are in it too; Chinese and Arabic are not (they use the system font).
- Extra languages: `LOCALE_EXTRA.<lang>` (keyed by the English text) + `locEn(en)` translate the { el, en } data; person and port names stay as they are. Arabic: `isRtlLang()` gives rtl bidi in `drawText`, screens are not mirrored.

## Music audio files (Step 8-3 / 8-4)
- Roles are defined in `CONFIG.MUSIC_FILE_ROLES` (`title`, culture ids, `battle_european` / `battle_mehter` + `:1..3`, `duel`, `sneak`, `assault`, `promotion`, `treasure`, `defeat`, `wedding`).
- Style variants: a role may have a `@style` suffix (`"role@style"`, e.g. `"battle_european@metal"`, `"duel@metal"`, `"title@epic"`). Lookup order: `"role@style"` (with `:layer` / `:variant` if applicable) -> `"role"` -> synth fallback.
- `settings.musicFiles[role] = { url | fileHandleId, loopStart, loopEnd, gain }` lives in `settings` (`localStorage` `mn1600_music_files`), never in game saves (`settings.musicStyle` lives in `mn1600_music_style`).
- When `settings.musicSource === "files"`, tracks load & decode via `fetch`/`decodeAudioData` into cached `AudioBuffer`s with loop points and bypass the synth reverb by default; missing or failed files fall back to the synth (warning in `#debug`).
- Supported formats: `.mp3`, `.ogg`, `.wav` (all modern Chromium/Firefox support MP3 & WAV; Ogg Vorbis/Opus works natively on Firefox & Chromium). Under `#debug`, `window.debugMusicFiles` exposes `pick(role)` (`<input type="file">`), `loadBuffer(role, ab, opts)`, `setUrl(role, url, opts)`, and `remove(role)`.

## Gendered text (Step 9A)
- `state.captain.gender` is `"m"` or `"f"` (old saves without it load as `"m"`).
- `t(key)` returns `STRINGS[lang][key]`. If the captain is female and `STRINGS[lang][key + "_F"]`
  exists, that variant is used instead (`_F` may be a string, array or object map).
- Inline tokens `{g:male|female}` inside any STRINGS string are resolved by `t(key)` according to
  the captain's gender (e.g. `"στον βαθμό {g:του|της} {rank}"`).
- `PLAYER_NATION_ADJECTIVES` (male map) and `PLAYER_NATION_ADJECTIVES_F` (female map) give the
  player-only nation adjective; use `getPlayerNationAdjective()`.
- `WORLD_NEWS` entries for player actions use `EV_SACK_F` / `EV_PLAYER_CAPTURE_F` / `EV_RAID_F`.
- Female captain names are first name + female surname: `CONFIG.CAPTAIN_FEMALE_NAMES` +
  `CONFIG.CAPTAIN_FEMALE_SURNAMES`, both read through `getPlayerCaptainName()`.

## Relics & Debug Keys (Step 9B-1)
- Permanent relics live in `state.relics = [{id, source, day}]`; sellable dig trinkets live in `state.treasureRelics = [{siteId, value, day}]` (old saves migrate automatically).
- `#debug` relic keys: `Shift+[` (`BracketLeft`) grants all relics (`grantAllRelicsDebug()`); `Shift+]` (`BracketRight`) clears all relics (`clearAllRelics()`).

## Spouse & Score Flag (Step 9C)
- Marriage state lives in `state.spouse = { name, nameEn, port, gender, culture, seed, day, status, homeLost, lastVisitDay, sponsorType, refugePort, lastLog }` (`status`: `"ok" | "waiting" | "lost"`).
- `state.spouse.homeLost` is `true` while the spouse's home port is held by a hostile faction (`status === "lost"`), and resets to `false` if the port becomes friendly again (`status === "ok"`).
- End-of-career scoring (Step 9D) awards `CONFIG.SPOUSE_SCORE_BONUS` only when `state.spouse && !state.spouse.homeLost`.

## End of Career & Debug Key (Step 9D-1)
- `#debug` career-end key: `Shift+Quote` (`'`) triggers `triggerCareerEnd("retire")` immediately to open the end-of-career settle flow.

## Open-sea battles (Step K1)
- `isBattleOpenSea(b)` distinguishes unbounded open-sea ship battles (`true`) from fort assaults (`false`, which keep the `640x400` arena, corner ornaments, edge escape, and arena radar).
- Open-sea escape triggers after `CONFIG.BATTLE_ESCAPE_SECONDS` (5 s) at separation `>= CONFIG.BATTLE_ESCAPE_DIST` (or `CONFIG.BATTLE_STALEMATE_SECONDS` = 60 s beyond `CONFIG.BATTLE_PLAYER_GUN_RANGE` without hits).
- Live battle state (`battleState`) is serialized by `serializeBattleForSave()` and restored by `restoreBattleFromSave()` alongside `pendingEncounter`.

## Baltic Sea Ice (Step K3)
- `getSeaIce(x, y, day)` returns `0..1` for Baltic water/coast (`0` during the first spring of a new career; `~15`-day smooth growth and melt from north to south and coast outwards; winter severity `"mild" | "normal" | "severe"` per career `saveSeed` + winter year via `getWinterSeverity(winterYear)`).
- `isPortFrozen(portOrId, day)` is `true` when `getPortSeaIce(portOrId, day) >= CONFIG.ICE_PORT_CLOSE_LIMIT` (`0.50`). Closed ports block entry (`openPortScreen`), exit (`leavePortToMap`), and town assault (`getAssaultBlockReason`).
- `getPortIceWindow(portOrId, day)` returns `{ portId, day, frozen, ice, limit, winterType, closeDay, openDay, nextCloseDay, nextOpenDay, daysUntilOpen, daysUntilClose }`: when open, `closeDay` / `openDay` give the next closing and opening day (`null` if port never freezes); when frozen, `openDay` is the upcoming opening day (`daysUntilOpen = openDay - day`), `closeDay` is when the current closure began, and `nextCloseDay` / `nextOpenDay` give the following cycle.
- `getWinteringQuote(portId)` returns `{ frozen, portId, days, food, gold, openDay, winterType }` using `CONFIG.ICE_WINTER_WAGE_MULT` (`0.5`); `winterInPort(portId)` advances with `advanceOneGameDay({ winter: true, inPort: true, skipAutoSave: true })` until the port opens.

## Ice Warnings & Wintering Page (Step K4)
- 15 days (`CONFIG.ICE_WARN_DAYS`) before a port freezes: one `EV_ICE_WARNING` captain's-log/news line per region+winter (`state.iceWarned` keyed `winterYear|regionId`), a tavern rumour in that region (`ICE_TAVERN_RUMOUR`), and a HUD notice when the active mission or map click target port will close before arrival.
- Port page shows `ICE_PORT_CLOSE_SOON` in the last 15 days or `ICE_PORT_OPENS` when frozen; frozen port's leave button reads `BTN_SAIL_ICE` and the `BTN_WINTER_PORT` (`ΞΕΧΕΙΜΩΝΙΑΣΜΑ` / `WINTER HERE`) button opens the `WINTER` modal (`openWinterModal` -> confirm with days/open date/food/gold/missing, then result with days/cost/date; `winterInPort` runs on YES).
- Mission deadlines extended by ice store `mission.iceExtended = { openDay, prevDeadline, day }` and show `GOV_MISSION_ICE_EXT` / `LOG_MISSION_ICE_EXT`.

## Dividing the Plunder (Step L1)
- Tuning lives in `CONFIG.PLUNDER` (`WAGE_MULT: 0.7`, `SHARES: { mean: 0.15, fair: 0.25, generous: 0.40 }`, `MORALE_GAINS: { mean: 8, fair: 20, generous: 35 }`, `LETTER_SHARE: 0.05`, `LETTER_REL_GAIN: 2`, `LETTER_REL_COOLDOWN_DAYS: 60`, `FEAST_DAYS: 3`, `FULL_GAIN_PER_MAN: 2.33`, `MIN_PER_MAN: 1.0`, `GRUMBLE_DAYS`, `GRUMBLE_WARN_DAYS: 30`, `GRUMBLE_INTERVAL_DAYS: 30`, `GRUMBLE_MORALE_DROP: 3`, `RELOAD_HIGH_MORALE: 80`, `RELOAD_HIGH_MULT: 0.92`, `RELOAD_LOW_MORALE: 40`, `RELOAD_LOW_MULT: 1.10`, `DESERT_MORALE: 25`, `DESERT_MIN_FRAC: 0.03`, `DESERT_MAX_FRAC: 0.08`, `DESERT_COOLDOWN_DAYS: 15`, `NO_LOOT_MORALE_CAP: 60`, `NO_LOOT_RECOVERY_DAYS: 10`, `NO_LOOT_RECOVERY_GAIN: 1`).
- State lives in `state.plunder = { value, sinceDay, lastWarnDay, lastGrumbleDay, lastLetterRelDay, lastDesertDay, noLootDays, lastShareDay, totalShared, totalLetterPaid }` (old saves missing it load normalized with `value: 0, sinceDay: state.day`; fleet ships track `isPrize: true` when captured).
- Helpers for Step L2 UI:
  - `addPlunder(gold)` — records loot eligible for the crew's claim (sets `sinceDay` on first loot after a share-out).
  - `getPlunderWaiting()` — returns `{ value, sinceDay, daysWaiting, perMan, minThreshold, aboveMin }`.
  - `getPlunderGrumbleInfo()` — returns `{ active, warning, firstGrumbleDays, warnAtDays, daysWaiting, daysUntilGrumble }`.
  - `getPlunderPortBlockReason(port)` — returns `null` when allowed (incl. hideouts), else `"NO_PORT" | "ICE_CLOSED" | "BESIEGED" | "WHITE_FLAG" | "HOSTILE"`.
  - `getPlunderLetterIssuer(port)` — picks the port's faction if holding its letter, else held letter issuer with highest relation, else `null`.
  - `getPlunderMissionExpiryInfo(days)` — returns `{ willExpire, days, deadlineDay, afterDay, missionId, missionType }`.
  - `getPlunderQuote(choice, port)` / `getAllPlunderQuotes(port)` — returns `{ choice, pot, crew, shareFrac, crewShare, letterIssuer, letterShare, letterRelGain, totalCost, valuePerMan, potScale, baseMorale, moraleGain, feastDays, missionExpiry, allowed, reason, reasonKey }`.
  - `divideThePlunder(choice, opts)` — deducts `totalCost`, pays issuer relation (`+2` / 60 d), boosts morale via `getMoraleGain()` (capped at 100), resets counter, logs `EV_PLUNDER_SHARED`, and runs `FEAST_DAYS` (3) via `advanceOneGameDay` unless `opts.skipFeast`.
  - `getMoraleReloadMultiplier(morale)` — returns `0.92` (`>=80`), `1.0` (`40..79`), or `1.10` (`<40`).
  - `getMoraleLevel(morale)` — returns `{ id, label, morale }` for `"ECSTATIC" | "GOOD" | "STEADY" | "GRUMBLING" | "DESERTING"`.

## Divide the Plunder UI (Step L2)
- Tavern button `BTN_PLUNDER` (`ΜΟΙΡΑΣΙΑ ΛΑΦΥΡΩΝ` / `DIVIDE THE PLUNDER`) shows only when `getPlunderWaiting().value > 0`; if no quote is allowed it is disabled and shows the reason from `getPlunderQuote` (`PLUNDER_ERR_*` / `PLUNDER_REASON_*`) under the tavern buttons.
- `openPlunderModal(port, "TAVERN")` opens the `PLUNDER` modal (`state.plunderUi = { portId, choice, returnScreen, errorKey, errorNeed }`; transient, reset on load/new game). It displays quote values from `getAllPlunderQuotes` (total, state share + nation, crew/captain share, per sailor, morale before -> after, feast days, mission at risk) and three choice cards (`mean` / `fair` / `generous`). `←/→`/`A/D`/`W/S` cycle, `Enter`/`Space` confirms (`divideThePlunder`), `Esc` leaves unchanged; mouse hovers/clicks cards and the confirm/leave buttons.
- Captain's log (CAPTAIN tab) adds three ruled lines: plunder waiting + days since last share-out, morale word from `MORALE_LEVELS` (Enthusiastic/Content/Calm/Restless/Angry) + current reload effect from `getMoraleReloadMultiplier`, and `getPlunderStatusNotice()` (warning, grumbling, or recent desertion; otherwise "calm").
- Help screen has a `PLUNDER` group (`HELP_GROUP_PLUNDER` / `KEY_TABLE`). Port button rects `PORT_BTN_RECTS_6` / `PORT_BTN_RECTS_7` use wider slots for the leave/ice/winter buttons so `BTN_SAIL_ICE` (`ΑΠΟΠΛΟΥΣ — ΠΑΓΟΙ`) and `BTN_WINTER_PORT` fit in full.

## Oil display mode (Step O0, docs/PLAN-HD.md)
- Three display modes: Fine, Retro and Oil (`settings.gfxMode` = `"fine" | "retro" | "oil"`, `CONFIG.GFX_MODES`). Fine and Retro must never change: every Oil branch sits behind `oilActive()` / `oilMeta(name)` / `oilImage(name)`, and no Fine / Retro drawing function is edited.
- Oil = the Fine renderer plus painted pictures where one exists. `oilMeta(name)` returns the manifest entry or `null`; `oilImage(name)` returns the decoded picture or `null` while loading / when missing. On `null` draw exactly as in Fine.
- Pictures are `oil/<name>.webp`, listed in `oil/manifest.js` (`window.OIL_MANIFEST = { version, files: { name: meta } }`), written by the tools in `docs/hd-sample/oil/tools/`. Never edit them by hand.
- Never draw an Oil picture into a canvas that is later read with `getImageData` (sprite caches, `pixelizeSprite`): a picture loaded from `file://` taints the canvas. Draw Oil pictures onto the screen only.
- Entering or leaving Oil reloads the page (`reloadIntoGfxMode`: saves settings, autosaves, reloads; `oilStartup` loads the manifest and returns into the autosave). `Shift+R` toggles Fine / Retro only.
- Check after every graphics step: `python3 docs/hd-sample/oil/tools/modecheck.py index.html <dir> fine` (and `retro`) must print the same md5 for `title` and `map` as before the step.
- Sharp canvas (Step O11): on a window larger than 1280 x 720 Oil doubles the screen canvas (`oilFitCanvas`, `OIL_SHARP.k`) and wraps the screen context's `setTransform` / `resetTransform` / `getTransform`, so all code keeps drawing in 1280 x 720 units. Never use `ctx.canvas.width` for the screen in Oil code: use `oilCanvasW()` / `oilCanvasH()`. `localStorage mn1600_oil_sharp`: `"0"` never, `"1"` automatic with a frame-rate fallback (default), `"2"` always.
- Decoded pictures are capped near 260 MB by `oilTrim()`; a picture may be loaded again later, so always handle `oilImage(name) === null`.
- Check report and known faults: `docs/OIL-DEBUG.md`.
