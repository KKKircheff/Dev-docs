# Vibe crew state — <feature slug>

Read this first after a compact or restart. **Vibe mode: prototype for own use, not production.**

## Setup
- Brief / idea: `<path or short text>`
- Builder: `vbuild-<slug>`, pane `<id>`, Claude Code, `--model opusplan --effort medium`, advisor off, git writes denied
- Judge: `vjudge-<slug>`, pane `<id>`, <Codex GPT-6.3 Astra medium read-only | Claude Opus medium dontAsk (fallback, reason: …)>
- Folder: `tmp/vibe/<slug>/`

## Process (unchanged unless the user says so)
task file → send-step (clear + plan mode + prompt) → wait → find-plan → judge (send-step) →
verdict.sh → musts? builder revises once (--keep) → judge re-check once → ExitPlanMode + key 1
(Sonnet, auto) → build + one real run → report → the user decides about git.
Quick-fix lane: small obvious fix → builder in auto mode, no plan, no judge.

## Standing rules for this feature
- <none>

## Steps
| # | Step | Status | Plan lines | Re-check | Run worked? |
| --- | --- | --- | --- | --- | --- |
| 1 | <step> | planned | | | |

## Answers and decisions
- <answers to builder questions, user decisions, with date>

## Log (newest last)
- <YYYY-MM-DD HH:MM> crew set up.

## Checkpoint (write before a compact)
- Done: <steps>
- Left: <steps>
- Next action: <exact next action>
