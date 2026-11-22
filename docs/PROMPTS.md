# Prompts to paste into Kilo, in order

## 1. Plan mode
Read AGENTS.md and docs/DESIGN.md. Write docs/PLAN.md: the prototype split into 6-8 small steps,
each one leaving the game playable and testable in the browser. For each step: what to build,
how to test it by hand, and what "done" means. Do not write game code. Keep the plan short.

## 2. Code mode (repeat for each step)
Implement step N of docs/PLAN.md in index.html, following AGENTS.md. Stop when the step works.
Commit with git. Tell me in 3-5 lines what changed and how to test it.

## 3. Debug mode (after every 2 steps, or when something breaks)
Review index.html against docs/PLAN.md steps 1..N. Open it in a browser if you can, check the
console for errors, test the main loop, and list bugs by severity. Fix the serious ones only.

## 4. Ask mode (cheap checks)
Check the port owners in docs/DESIGN.md for the year 1600 and list any that are wrong, with sources.
