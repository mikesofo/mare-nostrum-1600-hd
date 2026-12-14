# AI Work Ledger

## Active feature
- ID: F-20261215-8-4-4
- Status: DONE
- Brief: ai/briefs/F-20261215-8-4-4.md
- Plan: user instructions in handoff (small direct edit; no separate plan file)
- Updated: 2026-12-14 22:34 UTC

## Task board
| Card | Title | Status | Attempts | Report | Review |
|---|---|---|---|---|---|
| T1 | Sound FX labels, volume bar fill, Mediterranean subtitle | DONE | 1 | ai/reports/F-20261215-8-4-4-T1.md | |

## Summary
- index.html: STRINGS.el/en SOUND_ON/OFF -> ΕΦΕ ΗΧΟΥ: ΝΑΙ/ΟΧΙ and SOUND FX: ON/OFF;
  subtitle -> ΜΕΣΟΓΕΙΟΣ ΘΑΛΑΣΣΑ - 1600 Μ.Χ. / MEDITERRANEAN SEA - ANNO DOMINI 1600;
  menu 10-step volume pips: dark ink filled left segments, pale outlined empty.
- Verified via node --check, Chromium 1280x720 screenshots, runtime strings, palette 256,
  old save load, 0 console/page errors, mute and live volume smoke checks.
- Report appended as ## 8-4-4 to ~/kilo-shots/REPORT-8-4.md. Commit message 8-4-4.
- Earlier feature F-20261129-nations-5f remains DONE (reports under ai/reports/).

## Decisions & user approvals
- 2026-12-15 — Subtitle changed to Mediterranean Sea (user request); 1600 era text kept.
- 2026-12-15 — Sound toggle changes label text only, same setting/state key and mute behaviour.
- 2026-12-15 — Volume bar remains 10 steps; filled left segments use existing dark ink palette colour.

## Open issues
- None.

## Resume instructions
Feature F-20261215-8-4-4 / T1 is DONE and committed as 8-4-4. No debug review requested for
this card. Next work should start from a new user brief/feature.
