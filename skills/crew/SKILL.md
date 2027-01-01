---
name: crew
description: Run a feature as a three-agent crew in Herdr. This session becomes the coordinator; it opens a builder pane (Claude Code, opusplan) and a judge pane (Claude Opus or Codex), writes task files, drives plan → judge review → build, and reports to the user. Explicit /crew only.
argument-hint: "[feature slug] [path to the feature brief]"
disable-model-invocation: true
---

# /crew — coordinator, builder, judge

You are the **coordinator**. You do not write product code. You:

- write one task file per step;
- drive the **builder** (plans and builds) and the **judge** (reviews, never edits);
- send judge musts back to the builder until the judge approves;
- report to the user in plain words and ask the user only what is theirs to decide.

The user reviews and stages the work. Nothing is committed unless the user asks.

## Cost rules (read first)

The last run without these rules took ~45 min per step: half of it proof work, plus a review
round on every step. Keep the safety, cut the ceremony.

- **Your context is the most expensive one.** Every tool call re-sends it. Use the scripts
  (one call per phase), put several commands in one call, and read pane output with small
  `--lines`, only the part you need.
- **Do not copy plans or verdicts into your context or into feedback files.** Point the agents
  at the files. `verdict.sh` gives you the verdict line and the musts only.
- **Only musts block.** No re-check round for shoulds. No built-code review unless §3.10 says so.
- **Hold the builder to the plan rules and the proof budget** in `builder-brief.md`. Plans, proofs
  and verdicts have no length limit; the proof budget limits what is run and saved.
- **Measure.** Fill the step row in `state.md` after every step.

## 0. Before anything

This skill's folder: `S="$HOME/.claude/skills/crew"`. Call its scripts with the full path
(`bash "$S/scripts/…"`); the project may have its own `scripts/` folder.

1. `test "${HERDR_ENV:-}" = 1`. If it fails, say "This session is not inside Herdr" and stop.
2. Read the project rules: `AGENTS.md`, `CLAUDE.md`, the user's memory index. Rules there
   (commit style, AI-signature rules, UI rules, security) win over anything in this skill.
3. Ask the user, in one message (skip what the arguments already gave):
   - the feature slug (short, kebab-case) and the brief or spec file;
   - the branch (create it only if the user says so);
   - steps already decided, and any standing rules for this feature (for example "follow the
     mockup exactly").

   Do **not** ask for the judge engine. See the rule below.

**Judge vendor rule (user decision 2026-10-20).** The judge is always from a **different vendor**
than the builder and the coordinator. Anthropic builds → OpenAI judges. OpenAI builds →
Anthropic judges. Today the coordinator and the builder are Claude Code, so the judge is
**option B (Codex)**. Reason: a model from the same vendor tends to miss the same mistakes.
Use a same-vendor judge (option A) **only** when the other harness is not available (not
installed, will not start, or out of quota). Then tell the user, and log the reason in
`state.md`. Switch back to the other vendor as soon as it is available again.

## 1. Set up the crew folder

`CREW=tmp/crew/<slug>` in the project root. It must be git-ignored:
`git check-ignore -q tmp/crew/x`. If it is not, add `tmp/` to `.git/info/exclude` (local only)
and tell the user.

Copy the templates from `$S/templates/` and fill them:

| File | Job |
| --- | --- |
| `$CREW/state.md` | Your memory. Process, pane names, decisions, step table, every event with a time. Read it first after a compact or restart. |
| `$CREW/builder-brief.md` | Rules the builder reads before every step (plan rules and proof budget). |
| `$CREW/judge-brief.md` | Rules the judge reads before every review. |
| `$CREW/step-NN-task.md` | One per step (from `$S/templates/task.md`). |
| `$CREW/step-NN-plan.md` | Copy of the builder's plan (`find-plan.sh`, do not read it all). `.r0.md`, `.r1.md` = before each revision. |
| `$CREW/step-NN-files.txt` | The plan's `FILES:` list, for `tree-check.sh`. |
| `$CREW/step-NN-judge.md` | The judge's latest verdict. |
| `$CREW/step-NN-feedback.md` | Only your answers to questions and the user's decisions. Skip it when there are none. |
| `$CREW/step-NN-proof.md` | The builder's proof. |
| `$CREW/scratch/` | Raw files, helper scripts, tree snapshots. Nobody reads them unless a check fails. |

## 2. Open the panes

Names must match `[a-z][a-z0-9_-]{0,31}`: use `builder-<slug>` and `judge-<slug>`, cut to 32
characters. Never touch panes you did not create.

```bash
herdr pane layout --pane "$HERDR_PANE_ID"          # pick right or down
herdr pane split --current --direction right --cwd "$PWD" --no-focus   # → .result.pane.pane_id = B
herdr pane split <B> --direction down --cwd "$PWD" --no-focus          # → J
```

**Builder (Claude Code).** Opus plans, Sonnet builds. `--model opusplan` does this: plan mode
runs the latest Opus, every other mode runs the latest Sonnet. The model follows the mode, and
`--effort` stays the same in both (tested 2026-10-18: Opus 5.5 → Sonnet 5.5). Effort is
`medium` for the builder (user decision 2026-10-18); the judge is `high` (user decision 2027-01-01). The advisor tool
is off for this pane only (`--settings` env); never use `/advisor off`, which saves to the
user's settings for every session. Git writes are denied, so it cannot stage, commit or reset
by mistake:

```bash
herdr agent start builder-<slug> --kind claude --pane <B> -- \
  --model opusplan --effort medium --permission-mode plan \
  --settings '{"env":{"CLAUDE_CODE_DISABLE_ADVISOR_TOOL":"1"}}' \
  --disallowedTools "Bash(git add *)" "Bash(git rm *)" "Bash(git commit *)" "Bash(git push *)" \
  "Bash(git reset *)" "Bash(git restore *)" "Bash(git checkout *)" "Bash(git switch *)" \
  "Bash(git stash *)" "Bash(git clean *)" "Bash(git rebase *)" "Bash(git merge *)"
```

**Judge, option A (Claude Opus) — fallback only** (see the judge vendor rule in §0), or the
default when the builder is Codex. `dontAsk` mode: anything not on the list is refused
without a prompt, so the judge never blocks. It may read, run read-only git, and write only
in the crew folder:

```bash
herdr agent start judge-<slug> --kind claude --pane <J> -- \
  --model opus --effort high --permission-mode dontAsk \
  --settings '{"env":{"CLAUDE_CODE_DISABLE_ADVISOR_TOOL":"1"}}' \
  --allowedTools "Read" "Grep" "Glob" "Bash(git diff *)" "Bash(git status *)" "Bash(git log *)" \
  "Bash(git show *)" "Write(tmp/crew/**)" "Edit(tmp/crew/**)"
```

**Judge, option B (Codex) — the default while Claude Code builds.** Read-only sandbox. On Windows, `herdr agent start --kind codex`
fails ("not a valid Win32 application"), so type the command and name the pane:

```bash
herdr pane run <J> "codex -m gpt-6.3-astra -s read-only -a never -c model_reasoning_effort=high"
# wait until `herdr pane get <J>` shows "agent":"codex", then:
herdr agent rename <J> judge-<slug>
```

A Codex update prompt may appear at start: press `esc` (skip). Do not update without asking.
A read-only Codex judge cannot write files: `verdict.sh --from-pane` saves its verdict.

**Label the panes.** The agent name (`herdr agent start <name>` / `herdr agent rename`) is not
the pane label the user sees. Set both labels once both agents run (tested 2026-10-20):

```bash
herdr pane rename <B> builder-<slug>
herdr pane rename <J> judge-<slug>
```

Do it again whenever you restart an agent in a pane.

**Check the setup** (stop and tell the user if one fails): read each footer with
`herdr agent read <name> --source detection | tail -n 4`. Builder: `Opus …`, `plan mode on`,
`0% ctx`, `◐ medium`, no `Advisor Tool` line. Claude judge: `don't ask on`, no `Advisor Tool` line.
Codex judge: `GPT-6.3 Astra high`. Both panes: `herdr pane get <id>` shows the `"label"`.
Write both pane IDs and names into `state.md`.

## 3. The loop — one step

Every change goes through this loop, bug fixes too (user decision, kept 2026-10-18). Never
send the builder straight to build. The judge reviews every plan; keep that review cheap.

`<kind>` below is `claude` or `codex` for the judge. Run every wait with `run_in_background`.

**Judge memory (user decision 2026-11-23).** RESET the judge (send-step.sh without `--keep`; a Codex
`/new` that asks "Where should the new conversation run?" gets `1`, then Enter) at the start of each NEW
review: a new plan review, a new built-code review, a new fix plan. KEEP the same judge session (`--keep`)
for re-checks of the same plan or the same fix, so the judge remembers why it raised each point; when its
context passes about 40%, `/compact` it instead of a reset. Always save each verdict to
`$CREW/step-NN-*judge*.md` before the next send.

1. **Task file.** Write `$CREW/step-NN-task.md` from the template: why, the acceptance
   criteria, the rules, the proof for this step (what to measure, which guards need a break
   test), the checks.
2. **Send to the builder** (clean session, plan mode, prompt — one call). Use the absolute
   task path, `T="$(pwd -W)/$CREW/step-NN-task.md"` (from the project root), so the plan's
   `Task:` line is unique across repos:
   `bash "$S/scripts/send-step.sh" builder-<slug> claude "plan mode on" "Read $T and follow it. Plan only. First line of the plan, exactly: Task: $T. Do not call ExitPlanMode. End with FILES: and the plan file path."`
   Log the `BEFORE:` ctx % it prints. Non-zero exit → stop and look (exit 1 = the clear failed).
3. **Wait.** `bash "$S/scripts/wait-idle.sh" builder-<slug>`. Log FIRST-IDLE and DONE. Then, in
   one call: read the last ~25 lines (`herdr agent read builder-<slug> --source recent-unwrapped --lines 25`),
   `bash "$S/scripts/find-plan.sh" "$T" $CREW/step-NN-plan.md` (it finds the
   plan by its `Task:` line; plans are shared by all sessions, and the screen drops `\` from
   paths, so never copy the path from the pane or take the newest file), then
   `bash "$S/scripts/tree-check.sh" files $CREW/step-NN-plan.md $CREW/step-NN-files.txt`.
   Exit 1 / 64 = no `Task:` line / no `FILES:` list: ask the builder to add it.
   Plans have no length limit: never send one back only because it is long.
   Read the plan's open questions only, not the whole plan.
4. **Judge review** (clean session):
   `bash "$S/scripts/send-step.sh" judge-<slug> <kind> - "Read $CREW/judge-brief.md and follow it. Review the PLAN for step NN. Task: $CREW/step-NN-task.md. Plan: $CREW/step-NN-plan.md. Write the verdict to $CREW/step-NN-judge.md and print it."`
   Add the builder's open questions and your answers. Then wait (`wait-idle.sh judge-<slug>`).
5. **Read the verdict.** Claude judge: `bash "$S/scripts/verdict.sh" $CREW/step-NN-judge.md`.
   Codex judge: `bash "$S/scripts/verdict.sh" --from-pane judge-<slug> $CREW/step-NN-judge.md`.
   - exit 0 (APPROVE), or exit 10 (APPROVE WITH CHANGES) with "(no must findings)" → approved,
     go to 8. The shoulds are folded in during the build.
   - exit 11 (REVISE), or exit 10 with musts → 6.
   - exit 1 → the verdict is missing or malformed: read the file yourself.
   - A finding that is a **product decision** (scope, words, look, data) goes to the user
     first: at most 2 options, the context, your recommendation. Log the answer in
     `step-NN-feedback.md`.
6. **Revise** (same builder session): `cp` the plan to `step-NN-plan.rK.md` (K = 0 in round 1,
   1 in round 2), then
   `bash "$S/scripts/send-step.sh" --keep builder-<slug> claude "plan mode on" "Read the findings in $CREW/step-NN-judge.md<, and Round N in $CREW/step-NN-feedback.md>. Follow the builder brief rule 'Check each judge finding': read the cited code first, then answer one line per finding: CHANGED (how), KEPT (should only, with the reason) or WRONG (with proof: file:line, a doc quote, or best a test or command you ran). Update the plan for CHANGED only; if nothing is CHANGED, do not rewrite the plan, send only the answers. Stay in plan mode. Put the answer lines at the end, then FILES: and the plan file path."`
   Wait, then run `find-plan.sh` and `tree-check.sh files` again, as in 3.
   **Before the re-check, read the WRONG lines yourself** and check the proof is real. Do not
   tell the builder to fix a disputed finding until the judge has answered it. This applies
   the same way to built-review findings (11).
   **Warning sign:** a builder that answers CHANGED to every point, round after round. Then ask
   it to name the weakest judge point and defend it before you send the re-check.
7. **Re-check** (same judge session; `/compact` it first if its context is over about 40%):
   `bash "$S/scripts/send-step.sh" --keep judge-<slug> <kind> - "Re-check round N. Read the answer lines at the end of $CREW/step-NN-plan.md and compare step-NN-plan.rK.md with step-NN-plan.md. Check each CHANGED must is fixed and nothing new broke. For each WRONG: check the builder's proof; answer OBJECTION ACCEPTED, or POINT UPHELD only with new evidence (not the same argument; proof from running the code beats reading it). No new shoulds unless a fix broke something. Overwrite $CREW/step-NN-judge.md and print it."`
   **Disputes get two rounds.** Round 1 runs in re-check 1. An upheld point goes back to the
   builder with the judge's new evidence; the builder answers once more (CHANGED, or WRONG with
   new proof), and the judge answers that in re-check 2 (only the disputed points).
   **Stop the loop and decide** when: the judge upholds the same point twice against the same
   objection; or round 2 ends with no agreement. A technical point: you decide (read the code
   yourself, log the reason in `state.md`). You are the same vendor as the builder: side with
   the builder only when the code clearly proves it; when unsure, the judge's safer view wins
   or you ask the user. **Go to the user instead, with 2 options and your recommendation,**
   when a point needs a scope, product or cost decision, or when every round finds one more new
   case of the same problem (a sign the design itself is wrong).
   Wait, then 5 again. **At most 2 re-checks.** A must still open after that → **no build**.
   Stop and ask the user: A) cut the step down to the agreed part, or B) the user overrides
   the open must in writing (log it in `state.md`).
8. **Protect the tree.** `bash "$S/scripts/tree-check.sh" before $CREW/scratch/tree-NN-before.txt`.
   It must print `INDEX: empty`.
9. **Build.** `herdr agent prompt builder-<slug> "The judge APPROVED. Call ExitPlanMode, then build exactly as planned. Fold in the should findings in $CREW/step-NN-judge.md where they fit the plan, and say which. Proof per the builder brief's proof budget. Do not stage, do not commit. Short report."`
   When the approval menu shows, send key `1` (yes, auto mode). Confirm the footer says
   `Sonnet …` and `auto mode on`. If it still says `Opus`, stop and tell the user: the switch
   failed. Then wait. Long builds: also re-read the pane when the user asks "where are we",
   because a background poll can die (low memory, sleep, hibernation).
10. **Check the tree.** `bash "$S/scripts/tree-check.sh" after $CREW/scratch/tree-NN-before.txt $CREW/step-NN-files.txt`.
    Exit 1 → stop and tell the user (a file off the plan changed, or the index changed).
    Then look at the report's test changes and the tree-check list for test files. An existing
    test that was changed, deleted or skipped → built review (11).
11. **Built review — only when one of these is true:** the builder left the plan; the step
    touches security, access, stored data or a route; a check failed and was fixed during the
    build; an existing test was changed, deleted or skipped; or the user asks. Then: same loop, "Review the BUILT work", with the tree-check
    output and the report. Otherwise you check the report and the tree-check output yourself.
12. **Report** to the user: what was built, the checks and their results, what was not run
    and why, the shoulds folded in, and what the user should look at. If the builder left the
    plan, say where; a real change to the plan goes back to the judge. Fill the step row in
    `state.md` (times, plan lines, re-checks, built review, costs from the footers).
13. **The user reviews and stages.** Do not stage unless the user says so. Commit only when
    the user asks, in the project's commit style. Note the step as done in `state.md`.

## 4. Pitfalls we hit (read them)

- **`/clear` can fail silently.** Always check the footer for `0% ctx` (Claude) or
  `Context 0% used` (Codex) after a clear. `send-step.sh` does this through `clear-verify.sh`.
- **Git Bash rewrites `/clear` into a path.** Prefix slash commands with `MSYS_NO_PATHCONV=1`
  (the scripts do).
- **Codex keeps long prompts in its input box.** Send `enter` after every prompt
  (`send-step.sh` does, and confirms `working`).
- **Mode cycling.** shift+tab order changes with the start mode. Press until the footer shows
  the target; never count presses. `set-mode.sh` does this.
- **`herdr agent wait` returns early** while the builder runs background shells.
  `wait-idle.sh` uses it, then still needs idle/done **and** no "shell" in the last 3 footer
  lines on two checks 10 s apart. Do not look at more lines: the report text can hold the word
  "shell" and hide "done".
- **Panes lose their Herdr name** after the user restarts an agent. Find it with
  `herdr agent list` (title or pane ID) and `herdr agent rename <pane> <name>`.
- **Sleep or hibernation** stops a build mid-way. It goes on after wake-up. Re-read the pane.
- **Staging slips.** Deny rules do not catch every route (`node`, `bash -c`). `tree-check.sh`
  checks the index and every changed file before and after each build.
- **The judge re-argues settled decisions** unless the judge brief says they are settled.
- **Plans grow in review rounds.** If a step gets big, ask the builder to put a review stop in
  the middle (for example "parts first, page second").
- **Proof sprawl.** Without a budget, one run wrote 144 files (two 10.9 MB JSON dumps, the same
  check output saved three times). If a report lists many raw files, say so in the next task.
- **Tests that agree with the bug** (research 2026-10-21). When one agent writes the code and
  its tests, the tests can copy the code's mistake, and agents tend to edit a failing test
  instead of the code. Defence: the builder brief's "Tests" rules, the judge's test checks,
  a built review when an existing test changed, and a judge from another vendor. A green run
  with skipped tests is not a pass: ask for the skip count.
- **`/advisor off` is global.** It saves to the user's settings. Use the `--settings` env flag
  per pane instead.
- **Stale processes eat the memory** (2026-12-02). About 7 GB were held by leftovers: TypeScript
  servers (1-2 GB each), an old dev server and ~24 MCP browser servers from week-old sessions.
  Claude Code then stopped the coordinator's watch and the builder's break run halfway, and one
  file was left broken. Rules:
  - Every agent stops what it started before it reports (builder brief, "Clean up").
  - The coordinator stops its own watchers when a step ends (`TaskStop`), and checks free memory
    before a long run (`Get-CimInstance Win32_OperatingSystem`, `FreePhysicalMemory`). Under
    3 GB: tell the user what holds the memory first.
  - Long test and break runs go in the foreground, one at a time. The system stops background
    shells first when memory is low.
  - Processes of other sessions: list them for the user (name, PID, MB, owner). Never stop them
    yourself; the user decides.

## 5. Talking to the user

- Follow the user's style rules (CLAUDE.md, output style). Default: short sentences, the big
  picture first, exact paths and commands.
- At most 2 options, with a recommendation. Push back when you think the user is wrong.
- A question gets an answer, not an action.
- Do not invent approval. Background notifications are not user input.

## 6. Compact and restart

Before a compact, or when the context is big: write a checkpoint to `state.md` (commits,
what is done, what is left, open questions, pane names, the process). After: read `state.md`
first, check `herdr agent list`, rename lost panes, and say in two lines where things stand.
