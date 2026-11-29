# Code Handoff — F-20261129-nations-5f / T6a

## Task
Card 6a/7 (Tweaks split of 6/7) — Replace hard-coded Venice in the UI and gameplay text.
Use the active nation for the HUD flag, ship pennant, port/ceremony flag colours, governor
and promotion texts, home-harbour checks, starting relations and the `candiaPort` player
fallback; one short ceremony template per nation type; own-faction famous captains become
neutral rumours; add the `Shift+O` debug nation cycle on the title screen.

## Read first (in order)
1. `ai/CONVENTIONS.md`
2. `docs/PLAN-5F.md` — "Key check" (Shift+O rules), "Fixed decisions" and section "6/7"
3. `docs/STEP5F.md` — §5F-5
4. `index.html` — grep `candiaPort|drawFlag|pennant|governor|promotion|ceremony|famous`,
   then read only needed ranges (~7994 title block, ~10581 and ~12774 pennants). Do not read
   the data blocks.

## Scope
- Edit: `index.html` only.
- May create: `/tmp/kilo/nations-game.js`, `/tmp/kilo/nations-t6a-check.js`,
  `/tmp/kilo/nations-t6a-browser.py`, `ai/reports/F-20261129-nations-5f-T6a.md`.
- Do not edit: anything else, including this packet. This card does NOT wire perks (T6b)
  and does NOT redraw flags beyond using the nation's `flag` indices.

## Contract
- Replace hard-coded Venice/Candia in player-facing UI and checks: HUD flag, ship pennant,
  port and ceremony flag colours, governor/promotion texts, home-harbour checks, starting
  relations, and the `candiaPort` player fallback. `candiaPort` may remain only as the
  last-resort legacy fallback; all normal paths use `state.homePortId` / nation homes.
- Ceremony: one short template per `type` (`crown`, `order`, `city_league`, `pirate`) in
  STRINGS.el / STRINGS.en, filled with the nation name and rank title. No Italian/Venetian
  wording for other nations.
- Famous captains whose faction equals the player's faction are excluded from target lists
  and can appear as neutral rumours instead.
- `Shift+O`: handled inside the title key block BEFORE navigation, only when
  `location.hash === '#debug'`, `state.screen === 'TITLE'` and `!e.repeat`. It cycles
  `state.newGameNation` through `CONFIG.NATION_ORDER`, resets `state.newGameHomeId` to that
  nation's first home, and shows the debug nation name on the title only under `#debug`.
  It must be impossible to trigger from sailing or any other screen.
- Use only existing PALETTE slots from the nation entries; no palette changes.

## Acceptance criteria
- [ ] A Maniot game from Porto Kagio and a Dutch game from Amsterdam show the correct HUD
      and pennant colours, ceremony text and starting relations.
- [ ] No Venetian UI text or Candia fallback leaks for non-Venetian nations (browser text
      dump + grep list in the report).
- [ ] Own-faction famous captains are never offered as targets.
- [ ] `Shift+O` cycles all 16 nations under `#debug` on TITLE, resets the home selection,
      and does nothing in normal mode or on other screens.
- [ ] Existing Venice game looks and reads as before.
- [ ] `PALETTE.length === 256`; no colour literals; no data-block hunks; TOC updated.

## Verify with
```
node --check /tmp/kilo/nations-game.js
node /tmp/kilo/nations-t6a-check.js
python3 /tmp/kilo/nations-t6a-browser.py
python3 /tmp/kilo/treasure-static.py
```
The browser script must test normal and `#debug` URLs, simulate `Shift+O`, and dump drawn
text for a Maniot and a Dutch game.

## Commit
`git status --short` first (dirty -> BLOCKED). Commit with message:
`Step 5F (6a/7): nation-specific UI and ceremony`. Then `git log --oneline -3` into the report.

## Return
Write `ai/reports/F-20261129-nations-5f-T6a.md` and reply with the Return Envelope.
