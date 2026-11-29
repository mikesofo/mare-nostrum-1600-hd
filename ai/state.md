# AI Work Ledger

## Active feature
- ID: F-20261129-nations-5f
- Status: DONE
- Brief: ai/briefs/F-20261129-nations-5f.md
- Plan: docs/PLAN-5F.md (user-approved, plan of record)
- Updated: 2026-11-29 23:45 UTC

## Task board
| Card | Title | Status | Attempts | Report | Review |
|---|---|---|---|---|---|
| T1 | Nation data and start ships | DONE | 1 | ai/reports/F-20261129-nations-5f-T1.md | |
| T2 | Save v5 and migration | DONE | 1 | ai/reports/F-20261129-nations-5f-T2.md | |
| T3 | Rank ladders and pirate fame | DONE | 1 | ai/reports/F-20261129-nations-5f-T3.md | |
| T4 | New-game nation and home screen | DONE | 1 | ai/reports/F-20261129-nations-5f-T4.md | |
| T5 | Pirate hideouts and pirate play | DONE | 1 | ai/reports/F-20261129-nations-5f-T5.md | |
| T6a | Replace hard-coded Venice (UI, ceremony, Shift+O) | DONE | 1 | ai/reports/F-20261129-nations-5f-T6a.md | |
| T6b | Wire nation perks | DONE | 2 | ai/reports/F-20261129-nations-5f-T6b.md | |
| T7 | Minimap zoom levels | DONE | 1 | ai/reports/F-20261129-nations-5f-T7.md | |
| D1 | Debug report-only -> docs/NATIONS-DEBUG.md | DONE (CHANGES_REQUESTED) | 1 | | ai/reviews/F-20261129-nations-5f-D1.md |
| F1 | Fix B1/B2/B3 (pirate rank, friendly ports, Constantinople start) | DONE | 1 | ai/reports/F-20261129-nations-5f-fix1.md | ai/reviews/F-20261129-nations-5f-D1.md |

## Decisions & user approvals
- 2026-11-29 — docs/PLAN-5F.md approved, including Tweaks: 6/7 split into 6a (hard-coded
  Venice) and 6b (perks), committed separately; minimap keys Equal/Minus/NumpadAdd/
  NumpadSubtract with no Shift (by user).
- 2026-11-29 — One commit per subtask, `git log` checked after each; final Debug is
  report-only; if it finds bugs, exactly one fix task then stop (by user).
- 2026-11-29 — Orchestrator has no file-write tool this session; ai artifacts are authored
  by the Orchestrator and persisted verbatim by a mechanical Code task.
- 2026-11-29 — Step 5F closed: D1 CHANGES_REQUESTED addressed by F1; no further review run (by user instruction).

## Open issues
- None. D1 CHANGES_REQUESTED (B1/B2 MUST_FIX, B3 MINOR) was addressed by F1; evidence
  ai/reports/F-20261129-nations-5f-fix1.md. No further debug review was run, per instruction.

## Resume instructions
Start the lowest TODO card. Read its packet in ai/handoffs/, send one Code delegation
("ROLE: code. PACKET: <path>. Load handoff-protocol."), read the report, then confirm the
commit with `git log --oneline -3`. Escalate per handoff-protocol §5. After T7, run D1
(report-only) and write docs/NATIONS-DEBUG.md. If D1 reports bugs, author one fix packet,
run it, then stop and report to the user.
