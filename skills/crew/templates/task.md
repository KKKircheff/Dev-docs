# Task — step <NN>: <title> (PLAN ONLY first)

Read `<crew>/builder-brief.md` first (plan rules, proof budget). <Earlier steps> are done.

## Why
<the goal in 2–4 plain sentences; link the brief section>

## Acceptance criteria
1. <testable result>
2. <testable result>

## Rules for this step
- <security, data, structure, UI rules that matter here>
- No new route / stored data / dependency unless the plan justifies it.

## Proof for this step
- <what to measure, if anything, and at which boundary>
- <critical guards that need a proof (test first, or break and restore), if any>
- Tests: <behaviours that need a new test; existing tests the brief allows to change, or "none">
- Checks: <project checks>.

## Now
Plan in plan mode, with the detail the step needs (no length limit). First line `Task: <this file's path>`. Do not call
ExitPlanMode yet. End with `FILES:`, the file list, and the plan file path.
After building: do not stage, do not commit. Short report.
