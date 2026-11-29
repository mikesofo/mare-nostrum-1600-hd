# Conventions — Mare Nostrum 1600

## Product
- Single-file game: `index.html` (HTML + CSS + JS inline). No dependencies, CDNs, fonts or images.
- Must run by double-clicking `index.html` in Firefox/Chrome on Linux, offline.
- Never read, grep inside, or edit the FONTS, MAP DATA or TERRAIN DATA blocks. Use
  `window.MAP_DATA` / `window.TERRAIN_DATA` and the helper functions.
- One fixed `PALETTE`; it must stay exactly 256 entries. No new colour literals (`#rrggbb`,
  `rgb(...)`); use palette colours only.
- All player-facing text lives in `STRINGS.el` / `STRINGS.en` (Greek default, key `L` toggles).
- Game data lives in `CONFIG` / clearly marked DATA objects near the top of the script.
- Keep the script table-of-contents comment at the top of `index.html` up to date.
- Comments in English. Small focused changes. The game must stay playable after every card.
- Target canvas 1280x720, font family "EBG" (never read the FONTS block).

## Checks (no build step)
- Syntax: extract the last `<script>` body to `/tmp/kilo/<name>-game.js`, then `node --check`.
- Static audit: `/tmp/kilo/treasure-static.py` (PALETTE count, colour literals, data-block hunks,
  SAVE_VERSION). Read it before reuse; adapt paths, do not edit the repo copy.
- Headless harness: copy `/tmp/mn5e/harness.js` to `/tmp/kilo/<name>-harness.js`. It loads
  `<script id="map-data">` plus the extracted game script in a `vm` context with a canvas stub
  and exposes selected symbols via `globalThis.__api`. Regenerate the extracted script first;
  `/tmp/mn5e/game.js` is stale.
- Browser checks: reuse the patterns in `/tmp/kilo/treasure-chromium.py` and
  `/tmp/kilo/treasure-firefox-full.mjs` (real Chromium/Firefox, normal and `#debug` URLs).
- All throwaway tests, fixtures, logs and screenshots go under `/tmp/kilo`. Never add test files
  to the repository.

## Reporting
- Code writes `ai/reports/<FID>-T<n>.md`; Debug writes `ai/reviews/<FID>-T<n>.md`.
- A test claim needs the command, exit code and the tail of real output. No invented results.

## Git
- One commit per subtask with the exact message in the card. Before editing, run `git status
  --short`; if the tree is dirty, stop and report BLOCKED instead of mixing changes.
- After committing, run `git log --oneline -3` and paste the output in the report.
- Never add dependencies, never rewrite history, never commit secrets.
