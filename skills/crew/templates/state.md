# Crew state — <feature slug>

Read this first after a compact or restart.

## Setup
- Brief / spec: `<path>`
- Branch: `<branch>` (from `<base>`)
- Builder: `builder-<slug>`, pane `<id>`, Claude Code, `--model opusplan --effort medium`, advisor off, git writes denied
- Judge: `judge-<slug>`, pane `<id>`, <Claude Opus high dontAsk, advisor off | Codex GPT-6.3 Astra high read-only>
- Crew folder: `tmp/crew/<slug>/`

## Process (unchanged unless the user says so)
task file → send-step (clear + 0% + plan mode + prompt) → wait → plan + FILES list →
judge (send-step) → verdict.sh → musts? builder revises (--keep) → judge re-check (--keep),
max 2 → approved → tree-check before → ExitPlanMode + key 1 (Sonnet, auto) → build within the
proof budget → tree-check after → built review only when needed → report → the user reviews
and stages → commit only when the user asks.

## Standing rules for this feature
- <for example: follow the mockup exactly; no screenshots>

## Steps
| # | Step | Status | Start | End | Plan lines | Re-checks | Built review | Builder $ | Judge cost |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | <step> | planned | | | | | | | |

Judge cost: Claude = `$ sess` change; Codex = `5h % left` before → after (a usage-limit proxy,
not cost; other sessions move it too).

## Open questions for the user
- <none>

## Log (newest last, with date and time)
Per phase write: FIRST-IDLE and DONE times from wait-idle.sh, and when you noticed.
Before each clear: the builder's ctx % (send-step prints it as BEFORE).
- <YYYY-MM-DD HH:MM> crew set up.

## Checkpoint (write before a compact)
- Commits: <hash subject>
- Done: <steps>
- Left: <steps>
- Next action: <exact next action>
