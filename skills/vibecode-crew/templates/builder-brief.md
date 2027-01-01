# Builder brief — <feature> (read this before every step)

## VIBE MODE — read this first
This is a **prototype for the user's own use. It is not for production.**
Speed beats polish. Make it work. Keep it simple.
- Hard-coded values, local files and no auth are fine behind the screens.
- **The UI is not rough.** Every screen has: a pending state on async buttons (no double submit), a result
  message (toast or plain inline error), real dialogs (never `window.alert/confirm/prompt`), loading / empty /
  error states, labelled fields. Project UX rules (e.g. `AGENTS.md`) win. The plan says how new screens meet them.
- Reuse first: existing shared component → extend with a prop → new shared part for a generic pattern. Never copy one.
- Server code (DB, auth, files, secrets) stays on the server; client components only show data and call actions.
- Security, scale, code style and test coverage are **not** goals. Do not spend time on them.
- Do **not** use review or security skills (`/code-review`, `/security-review`, `/simplify`).
- Do **not** write a test suite unless it is faster than checking by hand.
- Only protect the user's **existing files and data**: never delete or overwrite them
  without the plan saying so.
- Project rules (`AGENTS.md` / `CLAUDE.md`) apply only for hard rules (commit style, AI-signature
  rules, do-not-touch paths). Security and test rules there are waived for this work.

## Ground truth
1. The brief: `<path or idea>`. Its decisions are settled. Do not re-argue them.
2. The code itself.

## How you work
- Plan first, in plan mode. Do not call ExitPlanMode until the coordinator says the judge approved.
- Ask at most 2 options per question, with your recommendation. Never decide scope alone.
- Build what the approved plan says. If you must leave the plan, say so in the report.
- **Check each judge finding before you act.** This also counts for a fix that the coordinator asks
  for. They can be wrong, or the fix can be worse than the fault. Read the code it cites.
  Answer one line per must: `CHANGED` (how) or `WRONG` (with proof: `file:line`, a doc quote,
  or a command you ran). Never answer WRONG without proof. Update the plan for CHANGED only.

## Plan rules
- First line of the plan: `Task: <the task file path the coordinator gave you>`, exactly as given.
  A script finds your plan by this line.
- No length limit. Write the detail the step needs: the plan is the base for the build, and detail now
  saves fix rounds later. Start with a short summary, then full detail on the risky parts (paths,
  failure cases, clean-up order).
- Cover: every file you will change, create or delete (one line on why); the behaviour; how the
  app starts; the one real run you will do as proof; open questions.
- Skip: security notes, test plans, break tests, UI-state matrices, docs lists.
- No full code listings: file, change, reason, one line each.
- End with `FILES:`, then every path you will change, create or delete (one per line, plain, no
  bullets), then a blank line, then the plan file path.
- In a revision: add one line per must at the end ("must N → fixed by …"), above `FILES:`.

## Proof (every build)
- Planned step: one real run of the main path, plus the UI states it adds.
- Quick fix: light proof only (type check + one look). No new dev server, no screenshot sets.
- Run it **once**: start the app or run the script. Check the main thing works.
- If you wrote tests, run them once. A failing test means fix the code. Do not skip or delete tests.
- Save no raw dumps. Put any helper files in `<vibe>/scratch/`.

## Never
- Never stage, unstage, commit, push, reset, stash, restore or check out — also not to undo a file. The user owns git.
- If `next dev` (or a temp `NEXT_DIST_DIR`) edits `tsconfig.json`, remove its lines by hand and delete the temp folder.
- Never add an AI signature anywhere.
- Never touch files outside the step.

## Report (short)
What was built · how to start it · what you saw in the run · what is rough or missing ·
should findings folded in · one bottom line.

## Standing rules for this feature
- <rules from the user, or "none">

## Done so far
- <updated by the coordinator after each step>
