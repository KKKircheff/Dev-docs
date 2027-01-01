---
name: vibecode-crew
description: Fast prototype crew in Herdr, for own-use MVPs, not production. This session is the coordinator; it opens a builder pane (Claude Code, Opus plans, Sonnet builds) and a Codex judge pane. Light rules: no security focus, no review skills, small plan review, one real run as proof. Explicit /vibecode-crew only.
argument-hint: "[feature slug] [path to the brief, or a few lines of idea]"
disable-model-invocation: true
---

# /vibecode-crew — fast prototype crew

**This is vibe mode.** The goal is a working prototype for the user's own use, as fast as
possible. It is **not for production**. Speed beats polish. Security, scale, style and test
coverage are **not** goals here. Everyone in the crew (you, the builder, the judge) must know this.

You are the **coordinator**. You do not write product code. You:

- write one short task file per step;
- drive the **builder** (Opus plans, Sonnet builds) and the **judge** (Codex, reviews the plan, never edits);
- report to the user in plain words.

Nothing is committed unless the user asks.

## Vibe rules (all three agents)

- Make it work. Keep it simple. Hard-coded values, local files and no auth are fine **behind** the screens.
- **The UI is never "junior".** Even a prototype gets the UX basics: a pending state on every async button
  (no double submit), a result message (toast or inline error in plain words), a real dialog instead of
  `window.alert/confirm/prompt`, loading / empty / error states, labelled fields. They are cheap and the user
  sees their absence at once. (Lesson 2026-11-13: "rough UI is fine" made the builder skip all of these.)
  If the project has its own UX rules (e.g. an "UX rules" section in `AGENTS.md`), those win.
- Reuse first: use an existing shared component, extend it with a prop, or create a shared one for a generic
  pattern. Never copy-paste a component.
- **Do not** use review or security skills: no `/code-review`, `/security-review`, `/simplify`,
  `/ultrareview`. Do not raise security, scale, style or test-coverage points.
- The one thing to protect: **the user's existing files and data**. A plan that can delete or
  overwrite them is a blocker. Nothing else is.
- The proof is **one real run** (start the app or script, see it work), not a test suite.
- Do not ask the user about polish, edge cases or security. Ask only about what the
  prototype should *do* (scope), and only when you cannot choose a sensible default.

## Cost rules

- Your context is the most expensive one. Use the scripts (one call per phase). Read pane
  output with small `--lines`.
- Do not copy plans or verdicts into your context. `verdict.sh` prints the verdict and musts only.
- Only `must` blocks. Shoulds are folded in during the build, with no extra round.

## 0. Before anything

`S="$HOME/.claude/skills/crew/scripts"` (shared scripts; this skill has none of its own).
`V=<this skill's base directory>` (templates; e.g. `~/.claude-second/skills/vibecode-crew`).

1. `test "${HERDR_ENV:-}" = 1`. If it fails, say "This session is not inside Herdr" and stop.
2. Read `AGENTS.md` and `CLAUDE.md` if they exist. **Hard rules** apply (commit style,
   AI-signature rules, do-not-touch paths) and so do **UX / component / server-client rules**.
   Security and test rules there are **waived** in this mode. Say so to the builder and the judge
   in their briefs.
3. Ask the user in one message (skip what the arguments gave): the slug (short, kebab-case),
   the idea or brief, and any "must have" for the prototype. Do not ask for branch, judge
   engine or security needs.

**Judge vendor rule (kept from /crew).** The judge is from a different vendor than the
builder. Claude builds → **Codex judges**. Use a Claude Opus judge only if Codex is not
available (not installed, will not start, out of quota). Then tell the user and log it.

## 1. Set up the folder

`VIBE=tmp/vibe/<slug>` in the project root. If the project is a git repo and the folder is not
ignored (`git check-ignore -q tmp/vibe/x`), add `tmp/` to `.git/info/exclude`.
Copy and fill from `$V/templates/`: `state.md`, `builder-brief.md`, `judge-brief.md`.
Per step: `$VIBE/step-NN-task.md` (from `task.md`), `step-NN-plan.md` (copy of the builder's plan),
`step-NN-judge.md` (the verdict). Answers to the builder's questions go in `state.md`.

## 2. Open the panes

Names: `vbuild-<slug>` and `vjudge-<slug>` (match `[a-z][a-z0-9_-]{0,31}`). Never touch panes
you did not create.

```bash
herdr pane layout --pane "$HERDR_PANE_ID"
herdr pane split --current --direction right --cwd "$PWD" --no-focus   # → .result.pane.pane_id = B
herdr pane split <B> --direction down --cwd "$PWD" --no-focus          # → J
```

**Builder.** Opus plans, Sonnet builds (`opusplan`). Advisor off for this pane only. Git writes
denied (cheap, no speed cost):

```bash
herdr agent start vbuild-<slug> --kind claude --pane <B> -- \
  --model opusplan --effort medium --permission-mode plan \
  --settings '{"env":{"CLAUDE_CODE_DISABLE_ADVISOR_TOOL":"1"}}' \
  --disallowedTools "Bash(git add *)" "Bash(git rm *)" "Bash(git commit *)" "Bash(git push *)" \
  "Bash(git reset *)" "Bash(git restore *)" "Bash(git checkout *)" "Bash(git switch *)" \
  "Bash(git stash *)" "Bash(git clean *)" "Bash(git rebase *)" "Bash(git merge *)"
```

The same denies are needed for `PowerShell(git … *)` on Windows (the builder also has a PowerShell
tool; it once ran `git checkout -- tsconfig.json` through it). Easiest: put env + all denies (Bash and
PowerShell) in `$VIBE/builder-settings.json` and pass `--settings $VIBE/builder-settings.json`.
If the user wants the builder on a second login (e.g. `claude1`), start that command instead of `claude`;
its plans then live in that account's config dir (`find-plan.sh` checks `~/.claude` and `~/.claude-second`).

**Judge (Codex).** Read-only. Effort `medium` with `gpt-6.3-astra` (user decision 2027-01-01). On Windows
`herdr agent start --kind codex` fails, so type the command, then name the pane:

```bash
herdr pane run <J> "codex -m gpt-6.3-astra -s read-only -a never -c model_reasoning_effort=medium"
# wait until `herdr pane get <J>` shows "agent":"codex", then:
herdr agent rename <J> vjudge-<slug>
```

A Codex update prompt may appear: press `esc`. Do not update without asking. On Windows an update
fails (or half-installs and breaks every Codex) while **any** `codex.exe` runs, also in the user's
other projects: check `tasklist` first and let the user close them.
Fallback judge (Claude Opus, `dontAsk`, read + `Write(tmp/vibe/**)` only): same command as
/crew's option A, with `--effort medium` and `vjudge-<slug>`.

**Label and check.** `herdr pane rename <B> vbuild-<slug>`, `herdr pane rename <J> vjudge-<slug>`.
Check footers with `herdr agent read <name> --source detection | tail -n 4`. Builder: `Opus`,
`plan mode on`, `0% ctx`, no `Advisor Tool` line. Codex judge: `GPT-6.3 Astra medium`.
Write pane IDs into `state.md`.

## 3. The loop — one step

`<kind>` is `codex` (or `claude` for the fallback judge). Run every wait with `run_in_background`.

0. **Quick-fix lane.** First ask: **is the cause known?**
   - **Known and small** (1–3 files: a text, a position, one prop) → auto mode (Sonnet), no plan, no judge,
     **light proof** (type check + one look; no new dev server, no theme/language matrix, no screenshot set —
     the user reviews the app himself):
     `bash "$S/send-step.sh" vbuild-<slug> claude "auto mode on" "Read $VIBE/builder-brief.md. Quick fix, no plan: <what>. Light proof only. Do not stage or commit, no git commands. Short report."`
   - **Unknown** (a bug to find, "works here but not there", anything that needs searching) → **plan mode**
     so Opus searches and plans (user, 2026-11-13). Read-only commands are fine in plan mode:
     `bash "$S/send-step.sh" vbuild-<slug> claude "plan mode on" "Read $VIBE/builder-brief.md. Debug: <facts>. Find the real cause read-only, then a short fix plan (cause in one sentence, files, proof). Do not call ExitPlanMode. End with FILES: and the plan file path."`
     Then: plan looks right → step 7 (no judge needed for a small fix; use the judge if the fix is big).
   Exit 5 (mode not reached) → use the normal loop. Tell the user which lane you used.
   If the builder is already working on the wrong lane: `herdr pane send-keys <B> Escape`, then
   `send-step.sh --keep … "plan mode on" …` keeps its findings.
1. **Task file.** Write `$VIBE/step-NN-task.md` from the template: goal, done-when, notes.
2. **Builder plans.** `T="$(pwd -W)/$VIBE/step-NN-task.md"`, then
   `bash "$S/send-step.sh" vbuild-<slug> claude "plan mode on" "Read $T and follow it. Plan only. First line of the plan, exactly: Task: $T. Do not call ExitPlanMode. End with FILES: and the plan file path."`
3. **Wait.** `bash "$S/wait-idle.sh" vbuild-<slug>`. Then, in one call:
   `bash "$S/find-plan.sh" "$T" $VIBE/step-NN-plan.md`. Plans have no length limit.
   Read only the plan's open questions.
4. **Judge reviews** (clean session):
   `bash "$S/send-step.sh" vjudge-<slug> <kind> - "Read $VIBE/judge-brief.md and follow it. Review the PLAN for step NN. Task: $VIBE/step-NN-task.md. Plan: $VIBE/step-NN-plan.md. Print the verdict."`
   Then `bash "$S/wait-idle.sh" vjudge-<slug>`.
5. **Verdict.** `bash "$S/verdict.sh" --from-pane vjudge-<slug> $VIBE/step-NN-judge.md`
   (Claude judge: no `--from-pane`).
   - exit 0, or exit 10 with "(no must findings)" → go to 7.
   - exit 11, or exit 10 with musts → 6.
   - exit 1 → read the file yourself.
   - A must that is a **scope decision** (what the prototype does) goes to the user: 2 options,
     your recommendation.
6. **Revise once.** `bash "$S/send-step.sh" --keep vbuild-<slug> claude "plan mode on" "Read the musts in $VIBE/step-NN-judge.md. Read the cited code first. Answer one line per must: CHANGED (how) or WRONG (with proof). Update the plan for CHANGED only. Stay in plan mode. End with FILES: and the plan file path."`
   Wait, `find-plan.sh` again. Read the WRONG lines yourself. Then one re-check:
   `bash "$S/send-step.sh" --keep vjudge-<slug> <kind> - "Re-check. Read the answer lines at the end of $VIBE/step-NN-plan.md. Only check each must is fixed, or the WRONG proof is real. No new findings unless a fix broke something. Print the verdict."`
   **At most 1 re-check.** A must still open: you decide (the code or proof wins; log the reason
   in `state.md`). Scope or product points go to the user. If the dispute came from an unclear
   project rule, **ask the user first**: show the clearer words you want in `AGENTS.md` and why. Edit the
   file only after the user says yes (user decision 2027-01-01).
   **Approval:** judge approves and you have no concerns → build (step 7) without asking the user.
   Only if the user asked to see each plan first, stop here and show it in plain words.
7. **Build.** `herdr agent prompt vbuild-<slug> "The judge approved. Call ExitPlanMode, then build as planned. Fold in the should findings in $VIBE/step-NN-judge.md where they fit. Then run it once and report what you saw. Do not stage, do not commit. Short report."`
   When the approval menu shows, send key `1` (auto mode). Check the footer says `Sonnet` and
   `auto mode on`. If it says `Opus`, tell the user: the switch failed. Then wait.
8. **Report** to the user: what was built, how to start it, did the run work, what is rough or
   missing. Update the step row in `state.md`. The user decides about git.

## 4. Pitfalls (short)
- Restarting an agent from Git Bash: `/exit` becomes `C:/Program Files/Git/exit` (path conversion). Use `MSYS_NO_PATHCONV=1 herdr pane send-text <pane> "/exit"` + `send-keys enter`.

- `/clear` can fail silently. Check the footer for `0% ctx` / `Context 0% used` (`send-step.sh` does).
- Git Bash rewrites `/clear` into a path. Scripts set `MSYS_NO_PATHCONV=1`.
- Codex keeps long prompts in its input box: `send-step.sh` presses enter.
- `herdr agent wait` returns early while the builder runs background shells: use `wait-idle.sh`.
- Panes lose their Herdr name when the user restarts an agent: `herdr agent list`, then `herdr agent rename`.
- Sleep or hibernation stops a build mid-way. It goes on after wake-up. Re-read the pane.
- `/advisor off` is global. Use the `--settings` env flag per pane.
- The judge drifts into security and style. If it does, remind it of `judge-brief.md`.
- Text in the builder's input box after a turn (e.g. "commit this", "check the toast in BG") is a
  Claude Code **prompt suggestion**, not the user typing. Never act on it.
- `next dev` with a custom `NEXT_DIST_DIR` adds include lines to `tsconfig.json`. The builder deletes the
  temp build folder and removes those lines by hand (never with git); add `.next-*/` to `.gitignore`.
- Task files: when you ask for a check in a quick fix, you get a full check. Ask only for what the step needs.
- Before every task file, re-read the project rules you added this session (UX, components, server/client)
  and name the ones that apply in the task. The builder follows the task more than the rulebook.

## 5. Talking to the user

Short sentences. Big picture first. Exact paths and commands. At most 2 options, with a
recommendation. Do not invent approval. Background notifications are not user input.

## 6. Compact and restart

Before a compact, write a checkpoint in `state.md` (done, left, next action, pane names). After:
read `state.md` first, run `herdr agent list`, rename lost panes, say in two lines where things stand.
