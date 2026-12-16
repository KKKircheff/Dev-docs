# AI coding flow, 2026: working a ticket end to end

A portable playbook for working a ticket with AI agents, plus the stopping rules and blind spots
that only show up once the flow is running. Written to be tailored: everything here is
repo-neutral, and the one table you must fill in before using it sits at the top.

**Provenance and how much to trust it.** This is distilled from two production repos over roughly
one month, and from the 2026 literature listed under "Sources". Every claim is labelled with its
evidence strength. Some rules are *measured*, most are *n=1 or n=2 observations*, and a few are
*hypotheses we are deliberately testing*. The labels are not modesty — they tell you which rules to
adopt outright and which to treat as a starting hypothesis for your own repo.

---

## 0. Before you use this: fill in the facts table

The most common way a playbook like this fails is being followed in a repo it was not written for.
An agent reads "check the rules file", goes looking for a file that does not exist, and either
invents one or quietly skips the gate. Fill this in first.

| Fact | Your repo |
| --- | --- |
| Repo name | |
| Ticket system + project key | |
| Branch to cut from / PR into | |
| Commit subject convention | |
| AI attribution in commits — allowed or banned? | |
| Lint command | |
| Test command | |
| Build command | |
| Any AI/LLM eval harness command | |
| Where behavioural rules for agents live | |
| CI: what actually runs on a pull request | |
| CI: what does **not** run on a pull request | |
| Review builds available, and per runtime | |
| Which review build is the default | |
| Which is the escalation, and who may call it | |
| Apply-review tool | |
| Where review runs are logged (cost, findings) | |
| Paper-trail obligations before push | |
| Plan gate mechanism | |

**Rules for filling it in:**

- **If a row does not apply, write "none" — never leave it blank and never guess.** "None" is a
  fact an agent can act on. A blank is an invitation to invent.
- **Read it from the repo, not from memory.** Run the command, list the directory, open the CI
  file. A row nobody verified is worse than a missing row, because it will be trusted.
- **Re-check the table when the repo changes.** Two of the rows above ("what CI does not run",
  "which review builds exist") drifted in both source repos within three weeks, and in one case the
  doc still claimed CI was absent on pull requests **after** a PR had already failed a CI gate. A
  facts table nobody re-reads becomes the most confidently wrong part of the document.

---

## Why this exists

By 2026 the industry question moved on from "does AI write good code" to "the bottleneck moved
downstream". The finding everyone converges on: AI-assisted developers merge far more pull
requests, and review time grows faster than merge volume. Not because the code is worse — because
a reviewer has to reconstruct understanding that used to arrive free with the act of writing the
code yourself.

So the interventions that matter are not "better prompts". They are: a gate before code exists, a
check the agent cannot talk its way past, review that does not run in the context that wrote the
code, and a rule for when to stop reviewing. That is what the nine steps below are.

---

## The playbook

Nine steps, plus a step 0 whose only job is to arm the gate before any of them run. For each step:
what the human does, what the AI does, and the gate that proves it happened.

### 0. Enter plan mode at pickup — before reading the first file

- **Human**: consents, or declines.
- **AI**: enters the harness's plan mode as the **first action on the ticket**, not after exploring.
- **Gate**: the harness itself. In plan mode, edits are refused — so the planning steps cannot be
  skipped by a lapse of discipline.

**Why at pickup rather than after exploring.** Exploration is read-only anyway, so entering early
costs nothing. And the failure this prevents fires *during* exploration, not after it: the named
failure mode is "going straight to code the moment the root cause is found", and that moment
arrives mid-exploration. **A gate that arms after the dangerous moment has passed is not a gate.**

**What plan mode must still permit**, or step 1 is blocked by it: reading files, running read-only
commands, and calls to your ticket system. Correcting a wrong ticket description happens *before*
planning, and that is a ticket write, not a file edit.

**The honest cost.** Plan mode writes nothing but the plan. If reproducing a bug genuinely needs a
scratch script, you cannot write one from inside. Say what you need it for, get approval to step
out for that specific purpose, and step back in. **Quietly leaving plan mode and starting to edit
production code is how this rule gets laundered** — if you left for a repro script, the repro script
is the only thing you may write.

*Evidence: mechanical. This is a property of the harness, not a measurement.*

### 1. Read the ticket, then state a verdict on its framing

- **Human**: picks up the ticket; states the acceptance criteria if the ticket is vague.
- **AI**: restates what "done" means before touching code.
- **Gate**: **acceptance criteria are not follow-ups.** Before calling a ticket done, re-check every
  criterion against what was built. An unmet one is in scope, not a new ticket, however reasonable
  the deferral feels.

**Second gate — state a verdict on the ticket's framing, out loud, before planning.**

A growing share of tickets are drafted by an AI session, from meeting notes or from a prior agent's
read of the codebase. That description can be stale, or simply wrong about which mechanism is at
fault. **Treat the ticket's framing as a hypothesis to verify against the running code**, not as
ground truth.

This is deliberately a *stated verdict*, not a caution to bear in mind, because a caution can be
read and skipped without leaving a trace:

| Verdict | What follows |
| --- | --- |
| `framing confirmed` | Proceed. Name what you ran to confirm it. |
| `framing wrong — corrected` | **Fix the ticket first.** Update the description and comment with the evidence and the reasoning, *then* plan. Not after shipping. |
| `framing unverifiable` | Say what would settle it and what it costs. Do not plan around a guess. |

**Two distinct causes, one shared failure — record which applied.**

1. **Wrong at the point of writing.** The ticket names the wrong mechanism. *Countermeasure: check
   which mechanism is actually at fault.* Two observed cases. In one, a ticket blamed a model for
   inventing fields; re-running the ticket's own repro showed an unrelated normalizer added them,
   with no model involved. In the other, a ticket described a copy/reference bug; the code showed an
   *intentional* feature never adapted to a second template. **The direction of the fix reversed in
   both.**
2. **Correct at writing, stale by pickup.** The code moved between drafting and starting.
   *Countermeasure: **re-measure, do not re-read.*** One observed case: a ticket's token-cost figures
   were accurate when taken and wrong by pickup, because a change had landed in between and turned
   the ticket's "quick win available" note into a description of already-merged work.

Conflating the two hides that the fixes differ. Record the cause, not just the verdict.

*Evidence: three cases, no denominator. This is not a rate — see "Measure your own rate" below.*

### 2. Explore before planning — and enumerate the surfaces

- **Human**: points the AI at the relevant area if known; otherwise lets it search.
- **AI**: reads the actual code before proposing an approach. No guessing at what a function does
  when it can be read or run.
- **Gate**: a plan citing real file paths and existing functions, not invented ones.

**Enumerate the surfaces before planning, not just the one the ticket names.**

A ticket names one route, one function, one file. The change almost never belongs to that one
alone. Before the plan is written, list **every place that does the same job** — every entry point
that reaches the same service, every writer of the same table, every handler in the same entity's
lifecycle (create **and** update **and** delete) — and say in the plan which are in scope and which
are deliberately not.

**An unlisted surface is not out of scope, it is unexamined**, and no later gate will look at it:
steps 5–7 are all diff-scoped, and a file you never opened is not in the diff.

**Write the count into the plan.** "Four entry points reach this service; this change covers three;
the fourth is out of scope because it types its input as a string, so the bad shape cannot occur
there" is a reviewable statement. "Guard added" is not.

*Evidence: the countermeasure for defect class A below. Cheap and independently sensible; the
taxonomy behind it is n=1.*

### 3. Written plan, human approves

- **Human**: reviews the plan, approves or redirects.
- **AI**: writes the plan **to a file**, states assumptions, asks only where different readings
  would produce materially different work.
- **Gate**: explicit approval before any edit lands.

**Open the plan with a plain-English explanation, before any decision is put to the human.** What is
actually broken, why, and what follows from it. Not a code walkthrough, not a file list. Two
reasons, and the second is the one that earns its place:

1. The human can only approve a plan whose stakes they can judge.
2. **Writing the explanation makes the agent re-derive its own findings, and the re-derivation
   catches its own errors.** Observed once: an agent produced figures and a list of decisions; asked
   instead to simply explain the bug in plain terms, it revised conclusions it had got wrong,
   unprompted, then explained the problem correctly. Nothing else in the flow had caught those
   errors — not exploration, not the ticket, not review, which had not run yet.

**Every decision put to the human carries its own stakes.** State what changes depending on the
answer, and give a recommendation. If you cannot say what changes, **it is not a decision** — decide
it yourself and note the choice. A question the reader cannot evaluate does not transfer the
decision to them; it just stops the work.

**Auto mode is not plan mode.** In an accept-edits or auto session you *can* produce something you
call a plan: a few paragraphs in chat, then straight into edits. Same word, different artifact, no
gate. Plan mode gives three things auto mode does not: a plan **file** that can be re-read and
edited rather than a message that scrolls away, room for real depth instead of a chat-sized
summary, and a hard approval boundary. Auto mode's convenience belongs to step 4, *executing* an
agreed approach — not to step 3, *deciding* it.

**The tell:** a plan that exists only as chat messages, with no plan file, and no moment where the
human said yes. If you cannot point at the file and the approval, you did not plan — **you narrated
while editing.**

*Evidence: the self-correction effect is n=1 and the least certain claim in this document. A single
instance cannot separate "explaining forces re-derivation" from "the agent had more time to think".
It is in the flow because it costs a few paragraphs and the downside of being wrong is nothing.*

### 4. Implement in small, surgical slices

- **Human**: reviews diffs as they land, not just the final result.
- **AI**: changes only lines that trace to the request; does not "improve" adjacent code.
- **Gate**: diff size and shape match the ticket's stated scope.

**Named failure mode — going straight to code the moment the root cause is found.** Observed: an
agent located the mechanism and began editing without a plan, and was stopped by the human. Finding
the cause feels like the hard part is over, which is exactly when the plan gate gets skipped. It is
named here rather than left to step 3 because **step 3 already existed and was skipped anyway — a
gate nobody names is a gate nobody notices missing.**

**Anything you notice in passing gets triaged now, not at the end.** Step 9 reads as if it fires at
sign-off; in practice these surface here, mid-edit, and that is the cheapest moment to act.

This is also the single most repeated 2026 industry recommendation: scope the task explicitly
("change this function to handle null inputs, nothing else", not "refactor this module"), because
AI tools default to expansive generation and PR size is the strongest predictor of whether review
scales.

### 5. Self-check before asking for review

- **Human**: nothing yet — this is the agent closing its own loop.
- **AI**: runs lint, the test suite, the build, and any eval harness; **reads the output** rather
  than asserting success.
- **Gate**: a command that returns pass/fail, not "looks done."

*"Claude stops when the work looks done. Without a check it can run, 'looks done' is the only signal
available… Give it something that produces a pass or fail, and the loop closes on its own."*

**A green suite built from invented inputs is not evidence about real inputs.** Tests written next
to the code inherit the author's assumptions about the shape of the data. Where a change handles
data the *system* produces — a synced row, a stored tree, a generated file name, a scraped page, an
API response — run it once against a real artifact and read the output, **in addition** to the unit
tests. This is the only gate that catches defect class B below, and it is normally a five-minute
script.

**If your repo forbids real data in fixtures, that rule stands and this one still applies.** The
instruction is to *run against* a real artifact, not to *commit* one. Two shapes satisfy both: a
throwaway script that queries the live record and prints the parse result, or a checked-in probe
that hits the live service and asserts nothing about any person.

**Know which checks CI does not run.** If lint, tests or the build are not wired to a pull request,
then for those checks **step 5 is the only gate there is** — not a convenience before the real one.
Write that fact into your facts table, because an agent that assumes CI will catch it will skip
step 5.

### 6. Independent review — two models, in parallel, in clean contexts

- **Human**: triggers review before push; reads the findings, does not rubber-stamp.
- **AI**: *separate* review passes — never the context that wrote the code — reporting defects
  **without proposing fixes**, each adversarially verifying its candidate findings before showing
  them.
- **AI**: the working session **does not invoke a review pass itself.** When step 5 is green, stop
  and hand off, naming the target (working tree, branch or PR).
- **Gate**: a finding survives only if a second, skeptical pass could not refute it — and the pass
  that produced it did not run in the session that wrote the code.

#### The roster pattern

| Role | Runtime | What it runs | When |
| --- | --- | --- | --- |
| Reviewer A | your primary agent runtime | your default review build | rounds 1 and 2, at the same time as B |
| Reviewer B | a **different model family** | the same review, that runtime's build | rounds 1 and 2, at the same time as A |
| Reviewer B (substitute) | a third runtime | same again | only when B is unavailable |
| Escalation | any | your heavier / more expensive build | **not part of the roster.** A human names it for work they judge important enough. Never auto-selected. An extra pass *on top of* A and B, never a replacement. |

**Round 1 covers the whole working diff. Round 2 fires only if round 1 changed code**, covers just
the fix diff, and is the last round. The stop condition below can fire earlier.

**Two parallel samples beat one cheap pass then one good one.** The tempting shape is a ladder:
cheap pass, then the expensive pipeline, then a cheap confirmation. That exists because the good
pipeline is expensive. But two *independent* samples of the same diff catch different things, while
one cheap sample followed by one good one mostly catches the same things twice. **A finding only one
of the two reviewers raised is not weaker evidence than one both raised** — different models sample
different surfaces.

**Keep a cheap default and an expensive escalation, and make the escalation a human act.** If a
heavier build exists, keep it — but never as the default and never auto-selected. Automation should
refuse it by construction, so reaching for it stays a deliberate decision by a person.

**Two independent reasons review stays out of the authoring session, either sufficient alone:**

1. **Cost.** A staged review is a fan-out — detection agents, then an adversarial verifier per
   surviving candidate — fired on top of a context already long from working the ticket.
2. **Independence.** The authoring session is the one context that is definitionally not clean. It
   has already reasoned its way to believing the code is correct, and **that reasoning is exactly
   what the review is meant to be independent of.** Review run inside the authoring session tends
   to confirm the author. Keep the two reviewers independent **of each other** too: neither is told
   what the other is doing, and neither reads the other's report.

**Scope it precisely: detection moves out, applying stays.** Only the detection half needs a clean
context. Step 7 belongs with the author, whose context holds the code.

#### Measure your review cost, and never quote a figure you have not just re-read

Log every review run — target, profile, findings, cost. Then two rules:

- **Never carry a cost figure forward across revisions of a document.** One source doc accumulated
  **four invented dollar figures**, each cited to measurement tables that did not exist, purely
  because every revision copied the previous one instead of re-reading the log. The check that
  should have run is a repo-wide grep for each figure.
- **An unmeasurable cost is not zero.** One runtime in our roster logs a null cost on every row.
  "Not measurable, not free" is the honest form. Likewise, if your log rows carry a warning that the
  measurement was *inferred* rather than supplied, describe them — do not average them.

For scale, and labelled as *someone else's number, not yours*: one repo's default build measured
**$3.75–$10.75 per run, mean $5.95, n=13, all on its deepest profile**. Two rounds is roughly
$8–$16 for one reviewer. A nine-round run under the old ladder shape cost about **$145**. Use these
to size an expectation, then measure your own.

#### Handoff line, copy-paste

> Self-check is green — `<N>` tests, lint and build pass. Ready for review. Run
> `<reviewer A>` and `<reviewer B>` **in parallel**, in separate sessions, both against `<target>`,
> and hand both reports back together.

### 7. Apply the review

- **Human**: available to arbitrate disagreements with a finding.
- **AI**: judges each point **on the code, not on the reviewer's confidence**; fixes the root cause
  and every surface it touches (call sites, other writers, tests, docs).
- **Gate**: every finding in **both** reports is either fixed, or explicitly marked skipped with a
  reason.

**Four steps, in order, none optional** — applying is a fresh, gated pass, not a continuation:

1. **Write the decisions and refusals to a durable ledger** — every non-obvious choice, and every
   finding refused in an earlier round *with the reason*. Before step 2, because step 2 is what
   would otherwise lose it.
2. **Compact the working session.** See below.
3. **Enter plan mode**, as the first action after compacting.
4. **One apply pass over both reports.** Not one per report — a good apply tool normalises several
   reviewers into a single numbered list and flags where two of them **conflict**. That conflict
   list is the most useful thing in the round; ask for it explicitly.

#### Why the fix gets its own plan gate

Step 0 uses plan mode because "straight to code the moment the root cause is found" fires *during*
exploration. **A fix is that failure in its purest form**: one named symptom, one obvious edit,
maximum momentum, and nobody looking until the next round. Advice without a mechanism loses to
momentum.

**What it cost to learn.** On one ticket, **one mistake appeared six times, once per round**, and
every instance after the first was in code written to fix the previous one:

| Round | Instances | The state that had no representation |
| --- | --- | --- |
| 1 | 3 | ready-but-empty collapsed onto pending; a status onto its caller; a failed read onto "off" |
| 2 | 1 | withheld-by-policy collapsed onto deleted-by-user |
| 3 | 1 | a failed settings read collapsed onto the user's own setting |
| 4 | 1 | a pending refresh carrying the previous revision's values collapsed onto usable text |

The author's own diagnosis of the first names the mechanism exactly: *"I guarded it with a derived
proxy rather than the state itself. That proxy is true for pending and for ready-empty, which is
exactly where it had to discriminate. I reasoned about a state without modelling it."*

**Unconditional, not severity-based.** Every apply round enters plan mode, including a one-line doc
fix, where the plan is one sentence. Deciding *whether* a finding is big enough to plan is itself a
judgement call made at the moment momentum is strongest — the exact shape of rule that already
failed.

**Three things the fix plan must carry:**

1. **The states, and which ones the types can express.** List the states the code can be in, then
   say which are collapsed onto a neighbour. **A state with no representation takes on the
   neighbour's meaning, and that meaning is then asserted to the user as fact.**
2. **Who else triggers what you are adding.** One observed round: a refresh callback added to fix a
   staleness bug also fired on a disabled path, reopening the exact privileged read that round 1 had
   closed. Nobody asked what else called it. When that enumeration finally ran at the plan gate, two
   of six writers turned out to have no client channel at all — so the cache being fixed could never
   have been correct.
3. **The test that pins the fix, proven to fail first** — named in the plan, so the proof is a
   commitment rather than something remembered afterwards.

**"Do not fix this" is a legal plan.** Three consecutive rounds of findings in one component is the
component telling you it is the wrong shape. On its first run this gate produced exactly that: the
plan recommended deleting the surface rather than patching it a fourth time, and costed the patch
route as producing a seventh instance. **That conclusion arrived before any code was written**,
which is the whole point.

#### Compaction: after the ledger note, never instead of it

The objection to compacting is sound: compaction keeps "I fixed X" and drops *why*, and the *why* is
what stops an old defect being reintroduced. One refusal on record — declining to gate an endpoint,
because gating it would break the user's only route to delete their own data — is exactly the kind
of reasoning a summary discards, and the review reports would not catch its loss.

That objection is *answered*, not wrong. The *why* now lives in the ledger (step 1 above), which is
the durable record. With that note written, compaction costs nothing that matters and buys the
headroom two full review reports plus a fix plan actually need. It also clears the momentum of
having just written the code, which is the thing the plan gate exists to interrupt.

**Skipping the ledger note and compacting anyway is the failure the objection described, and it is
still a failure.**

*Evidence: n=2 — two tickets, two repos, same practices. The counts are exact and re-derivable.
That plan mode **fixes** this is a hypothesis under test, not a result.*

### 8. Ship ceremony — the paper trail

- **Human**: opens the PR, requests reviewers.
- **AI**: before push, whatever your repo's durable record requires — a changelog entry, a docs
  update for anything the diff renamed or removed, a stale-docs audit; at PR creation, a
  QA-facing comment on the ticket (what changed, how to test, regression watch, PR link).
- **Gate**: the push is not "done" until the last item exists.

The specific mechanism does not transfer between repos — a wiki change log, a repo changelog file,
a docs index, a release note. **The obligation does.** Two reasons:

1. A reviewer who did not write the code needs somewhere to reconstruct intent from.
2. Recorded audit trails for AI-assisted changes moved from good practice to a compliance question
   in 2026 (the EU AI Act applies from August 2026, and several regulated-industry frameworks now
   treat the trail as enforceable rather than optional).

**Never commit or push without the human's explicit approval.** And if your repo bans AI
co-authorship trailers, that ban includes PR bodies, not just commits.

### 9. Triage each finding when you notice it — a dismissal is a claim

- **Human**: is told explicitly what was raised and where. Reads the hedges.
- **AI**: a real defect found but out of scope is routed, **in this order** — **fix it in the ticket
  in hand** > add it to the ticket in hand > comment on an existing open ticket > **ask** before
  any new ticket. Never left only in a chat summary or a task list.
- **Gate**: nothing closes with a finding sitting only in conversation.

**A new ticket is the last resort.** New tickets drag a long PR and approval cycle behind them and
are reserved for genuinely major items. **Never create one without explicit permission.**

**"I found X but did not fix it" is a conclusion, and carries the same burden of proof as the
finding itself.** Deferring is not the neutral option; it is the claim that needs evidence. Answer
all three separately — they are not the same question, and answering one does not answer the others:

| # | Question | Failure if skipped |
| --- | --- | --- |
| 1 | Is it broken **today**? | You fix something nobody can reach. |
| 2 | **What input or state** would make it break, and who supplies it? | You dismiss on "no current caller" when a caller is trivial to add. |
| 3 | Is anything **in flight** that will supply that? Other open tickets, work in progress, planned changes. | **The one that actually bites.** Code unreachable this week is reachable next week, and by then the change that would have fixed it cheaply has shipped. |

**Hedged language is the tell.** "Potential future problem", "worth noting", "one finding I did NOT
fix", "might be worth looking at" mark an item you have **not** classified — not one you have
classified as minor. Treat your own hedge as an instruction to run the three questions, not as a
verdict you already reached.

**Question 3 is the one no checklist asked before.** Two cases on record. In one, an agent flagged
an item as "one finding I did NOT fix" and moved toward commit; the human asked whether any ticket
soon would start reading the affected data and hit the bug. The answer changed the verdict and the
item was fixed inside the same change. In the other, a latent defect was correctly kept as a ticket
purely because the *next* ticket would introduce the shape that triggers it.

**Why the bar for "just fix it" is low.** Fixing inside a change already open is nearly free, while
raising the work separately costs a ticket, a PR, a review and other people's time. That asymmetry
is why the routing order starts at "fix it" and why the burden of proof sits on deferral.

---

## When to stop reviewing

A flow that says how to review and not when to stop will run forever. One ticket ran **nine review
rounds and about $145 of agent time** before anyone called it.

**The gap was not a missing rule.** A round limit already existed — "stop at round 4 and tell the
human". The ticket ran to round 9 anyway, because every round was individually justifiable: the
findings were real, small, and two were acceptance criteria. **A stopping rule that requires a
judgement call loses to per-round momentum**, because the judgement is demanded at the exact moment
momentum is strongest. So make the rule arithmetic.

### Two kinds of defect, and they mean opposite things

Sort every finding into one of two buckets by checking the cited lines against the last fix commit
(`git log -S`, blame) — **not by memory**:

| Kind | Where it lives | What a lot of them means |
| --- | --- | --- |
| **feature-defect** | in the code the ticket set out to write | the review is working — keep going |
| **fix-defect** | in code a previous round's fix introduced | **you are reviewing your own churn — stop** |

**The stop condition: when more than half a round's findings are fix-defects, stop, report the
ratio, and put the size question to the human.** On the nine-round ticket, the deciding round was
**4 out of 4**.

With two reviewers running at once, **count both reports as one round** for this ratio.
Independently, cap the run at **two rounds**; going past that is the human's explicit call, never the
author's.

**Why fix-code is where defects concentrate.** A fix is the least-reviewed code in the change: it
lands *after* the review that prompted it, it is written narrowly against one named symptom, and
only the next round ever sees it. On that ticket a fix opened a fresh defect in **four separate
rounds** — including one that fixed the reported field and left its sibling four lines below
untouched.

### Three symptoms are often one defect

Reviews are diff-scoped, so siblings of one mistake arrive **one at a time**, each looking like its
own finding. From outside, three instalments of one mistake are indistinguishable from three
mistakes — which is exactly what makes the stream feel endless.

On that ticket, one design cut — splitting "period totals" from "this page of rows" — was carried
through the data layer and through neither the rendering nor the pricing. Three separate findings
across two rounds, plus a visible absurdity: a **$2** period total rendered beside a **$10** single
row in the same view.

**The countermeasure is not more review.** It is to ask, of any round with several findings: *do
these share a mechanism?* One sentence naming the seam is worth more than the findings under it and
costs the same to produce. On that ticket the sentence came from the author at round 9, and nobody
had asked for it earlier.

### Review is a sampler, not a prover

An external reviewer ran the same pipeline **twice on the same commit with no code change between
runs**, and did not get the same answer: one finding widened, and one that the earlier run had
**confirmed by execution** disappeared.

Four consequences for reading any review output:

- "This round found three more" can mean three more cards were drawn, not that three defects
  appeared.
- **A clean round is not proof of a clean diff.**
- **A finding that does not resurface is not a withdrawn finding.** On that ticket, hunting a
  dropped finding from a one-line summary recovered a real, reproducible defect.
- Re-sampling has a re-litigation cost: one candidate was raised and refuted on identical evidence
  in **four consecutive rounds**.

This is also the second reason to prefer two *different* models over two draws from one: two
samplers with different biases cover more surface than the same sampler twice.

### The size signal underneath all of it

A change that keeps yielding defects after two applied rounds is telling you about its **size**, not
asking for another review. That ticket ended at **+2,485 / −262 across 23 files**, having absorbed a
truncation bug fix, an unrelated comment correction, and two findings from an already-closed ticket.

Each absorption was individually correct under the "fix it in the ticket in hand" rule — **which is
a good rule with no counterweight on the other side.** Applied repeatedly it builds a diff nobody
can hold in their head, and round *n*'s fix starts touching round *n−1*'s fix.

**Practical form:** the second time a ticket's scope is formally extended, **say the current diff
size out loud in the decision.** That is usually enough to make the third extension a conscious
choice rather than a reflex.

---

## Three defect classes this flow is structurally blind to

Steps 5 to 7 are all **diff-scoped**. The self-check runs the tests that exist, the review reads the
lines that changed, and applying works the findings that came back. That is the right default and it
catches ordinary logic errors well. By construction it cannot catch three classes. Each has a
different owner and a different cheap countermeasure, and **none is answered by "review harder"**.

| Class | What it is | Why review cannot see it | Who has to catch it |
| --- | --- | --- | --- |
| **A — Absence** | The correct code is missing from a file nobody opened: the sibling route, the update/delete handler beside the create handler, the save path downstream of the generate path. | The file is not in the diff, and nothing marks a file that *should* have changed. | The author, at **step 2**, by enumerating surfaces. |
| **B — Distribution** | The code is correct; the assumption about what the input or response looks like is wrong. | The lines read as correct because they *are* correct. You have to run it, or already know the data. | The author, at **step 5**, by running it against a real artifact. |
| **C — Convention gap** | The work falls between two conventions and neither claims it — "routes log usage" when the call is made from a library; a rule spanning four call sites that lives in no single file. | Each half is consistent with its own side. Neither is wrong on its own. | Whoever writes the convention down. Otherwise it recurs. |

**The tells, for an agent checking its own work:**

- **Class A** — the change is described as "add X to the pipeline", but the diff touches one entry
  point. Say out loud how many entry points exist. **If the answer is "I did not count", that is the
  finding.**
- **Class B** — every test input in the diff was typed by the author. No fixture and no observation
  came out of the running system.
- **Class C** — the same responsibility is handled two ways in two files, and neither is wrong.

**Three habits that follow:**

1. **Count the surfaces before you plan, and write the count in the plan.** (Step 2.)
2. **When a constraint is added late, re-check the assumption it invalidates.** A cap, a limit, a
   truncation, a gate or a timeout added on top of an earlier design silently changes what that
   design depended on. **Two individually sound decisions are the usual cause of a class B defect.**
3. **Prefer an invariant test to a careful diff.** If the rule is "every X must do Y", the durable
   form is one test that finds every X, not a reviewer remembering the rule next time.

**Worked examples, one per class**, all confirmed by executing code rather than reading it:

- **Class A** — attribution added on one route and absent on a second the ticket did not name;
  update and delete handlers left untouched beside the capture added to create.
- **Class B** — a 40-item cap on candidate strings, filled *entirely* by timestamps inside uploaded
  image URLs, so genuine personal data never reached the classifier at all. Measured 40/40 noise on
  a 45-image fixture. Also: a streamed request that returns **HTTP 200 with a completely empty
  stream** when one deprecated parameter is sent — no error to catch, just a blank reply. Testing it
  on older model ids, which accept the parameter happily, would have returned green and proved
  nothing.
- **Class C** — a library-side service call whose spend no convention made anyone log. And the
  enforcement of a rule spanning four call sites that lived in no file that runs: a guard helper for
  it once existed, had **zero callers**, and returned the wrong answer for one input. **A guard
  nobody calls is worse than none, because the next person trusts it.**

*Evidence: the taxonomy is n=1 and unblinded — one ticket's eight findings sorted into buckets after
the fact, the weakest evidence in this document. It is written in because the countermeasures are
cheap and independently sensible, **not** because the taxonomy is established. Nobody should cite
"three defect classes" as a measured result. What makes it worth keeping is that six of eight
findings sat in categories the existing gates cannot reach, and a competent review run in a clean
context surfaced none of the six — for the same structural reason.*

---

## The invariant-test pattern

A cheap, durable enforcement of a cross-file rule: **one test that walks the source tree and fails
if any file breaks the rule.** Roughly 30 lines. It never regresses, and unlike a runtime guard it
has no callers to forget — it runs on every test run, and if it is wrong it **fails loudly instead
of lying quietly.**

Class A and class C defects are, by definition, invisible to per-function tests, because nothing is
wrong inside any single function. **They are only visible to a check that enumerates.**

One source repo has exactly one such test (every raw-HTML assignment must go through a sanitiser)
among 52 unit-test files. The other has **none** among 85. Both are full of rules shaped exactly
like it and resting on prose plus reviewer memory:

| Rule shape | Typically enforced by |
| --- | --- |
| Every raw-HTML write goes through the sanitiser | a sweep test ✅ |
| Every service call threads a context object so spend is attributable | nothing |
| Every route that saves model-authored content screens it first | nothing |
| No request body ever carries one specific deprecated parameter | prose only |
| All authorisation goes through one helper, never a raw role comparison | prose + reviewer memory |
| Every user-visible change ships a changelog entry | prose only |

**What is not claimed:** that all of these should become tests. Some are better served by a review
lens, and **a sweep test that is trivially satisfiable is worse than none.** The gap is that the
choice is not being made at all.

**Cheap first move:** when a ticket introduces a rule phrased "every X must do Y", ask in the plan
whether it can be a sweep test. The best first candidate is a rule already stated as absolute, with
a known outage as its origin, and trivially greppable.

**A live instance of why enumeration beats prose.** Grepping for a cookie-cleanup call found
**three** files doing it, while the docs named two and said "both are required". The code was right;
the documented count was wrong, and had been since both were added in the same commit a month
earlier — discovered only because someone grepped for an unrelated reason. **A sweep test on that
rule would have caught the drift the moment it appeared.**

---

## Gaps to check in your own repo

Not our gaps — the questions. Each is cheap to answer and each has bitten someone.

1. **Does your paper trail actually get written?** Search your record system for the last three
   merged tickets. If one is missing, that is a compliance gap on that push, not a rule gap.
2. **If you gate on an eval or a score, is the gate two-part?** An average-only gate is
   dangerously incomplete: a change can lift several cases while quietly breaking one and the mean
   still clears the bar. The standard shape is **aggregate ≥ threshold *and* no individual case
   regressed below its own baseline** beyond a noise tolerance.
3. **Is there a named artifact saying who is accountable for an AI-authored PR?** Three open-source
   projects examined in one 2026 survey independently converged on the same test regardless of
   their stance on AI contributions: *"you must be able to explain any line of code and design
   decision during the review process"* — published as a named file precisely so a reviewer has
   something to hold the author to.
4. **Is every agent's tool access scoped to what it needs?** Unscoped tool access is the most
   commonly cited failure mode in production subagent setups. And *"if you find yourself adding
   tools to a subagent because it keeps failing, that is usually a signal the task scope is too
   broad."*
5. **Do you know your ticket mis-framing rate, or are you guessing?** Two or three anecdotes is not
   a rate. **Cheap way to get a real number:** step 1's verdict is a required stated output — record
   it per ticket for one sprint, split by cause (`confirmed` / `wrong at writing` / `stale by
   pickup` / `unverifiable`), and the rate falls out of the record with no extra work. Until then,
   treat mis-framing as *plausible and worth checking every time*, which is what the gate produces
   anyway and which costs little if the rate turns out to be low.
6. **How many sweep tests do you have?** Grep your test files for directory-walking calls. Zero is
   a finding.
7. **What does CI genuinely run on a pull request?** Read the trigger block, not the file name. In
   one repo the doc said "nothing runs on a PR" — the trigger block said otherwise, and a PR then
   failed a blocking gate the doc claimed did not exist. Reading half a trigger block is how that
   happens.

---

## How to adopt this

Do not adopt all of it at once. In rough order of payoff per unit of effort:

1. **The facts table.** Nothing else works reliably without it.
2. **Plan mode at pickup, and the plan file.** One mechanical gate replaces several behavioural
   ones.
3. **A pass/fail self-check command, and knowing which checks CI does not run.**
4. **The framing verdict.** One sentence per ticket, and it is free.
5. **Review outside the authoring session**, even with one reviewer, before worrying about two.
6. **The three dismissal questions**, especially question 3.
7. **The stop condition and the two-round cap**, once you have run enough rounds to need them.
8. **Surface enumeration in the plan**, and the fix plan gate.
9. **The second reviewer on a different model family**, and cost logging.
10. **Sweep tests**, one rule at a time, starting with a rule already stated as absolute.

**Then change the document.** Every rule above arrived because something went wrong and someone
wrote down what and how strongly they knew it. Keep the evidence labels when you edit: a rule whose
support is one anecdote should say so, so the next person can weigh it rather than inherit it.

**One editing rule that earned its place:** never carry a number, a file path or a citation forward
across a revision without re-reading its source. Every fabricated fact in the source documents got
there that way, and none of them was a lie — each was true once, copied forward, and never
re-checked.

---

## Sources

Practitioner and primary sources current as of 2026-08. Where a blog cites a named primary study,
the chain is given so the primary can be checked independently.

1. Anthropic, *Best practices for Claude Code* — `code.claude.com/docs/en/best-practices`
   (primary). Explore → plan → code; the pass/fail-check argument.
2. METR, early-2025 AI-experienced open-source developer study — cited via Codexical, *AI Wrote the
   Code. Now Nobody Can Review It.* (2026-05-13): 21% more tasks, 98% more PRs merged, **91% more
   review time**.
3. LinearB 2026 benchmark report (8.1M PRs, ~4,800 teams) — cited via AI Builder Club, *How to
   Review AI-Generated Pull Requests* (2026): 84.5% vs 32.7% 30-day merge rate; ~200 vs ~1,050
   minutes reviewer pickup time; AI-assisted PRs >400 lines at p75 vs 157 unassisted.
4. AIDev dataset study (33,596 agent-authored PRs, popular-repo subset) — same source: **61.4% carry
   no recorded review activity at all.**
5. AI Builder Club, *How to Review AI-Generated Pull Requests* (2026) — published contribution
   policies; the "explain any line" test.
6. arXiv:2604.19049, *Refute-or-Promote: An Adversarial Stage-Gated Multi-Agent Review* (primary) —
   the academic form of the adversarial-verify pattern in step 6.
7. amux, *Spec-Driven Development with AI Coding Agents* (2026) — a short spec up front is cheaper
   than the round-trips of correcting a guess.
8. thepromptshelf, *Claude Code Subagents: 12 Production-Tested Best Practices* (2026) — tool
   scoping; the "adding tools means the scope is too broad" heuristic.
9. vibeengines, *The Evals in CI Handbook* — the two-part regression-gate rule.
10. Kognitos, *AI Audit Trail Requirements: A 2026 Checklist*; devops.gheware.com, *AI Agent
    Governance & Compliance 2026* — EU AI Act applies from August 2026.
11. Sonar 2026 development summit (via source 2) — small PRs, distributed review load and automated
    quality gates as the three interventions with evidence behind them.

**Caveat:** sources 2–5 and 8–11 are practitioner or industry write-ups rather than primary
research. Sources 1 and 6 are primary.

---

## Appendix: what is measured, and what is not

Read this before quoting anything above as a result.

| Claim | Strength |
| --- | --- |
| Review cost per run ($3.75–$10.75, mean $5.95) | **Measured**, n=13, one repo, one profile. Exact and re-derivable. Not yours — measure your own. |
| One mistake recurring six times across four fix rounds | **Measured count**, n=1 ticket. Exact. |
| Nine review rounds, ~$145, final diff +2,485/−262 across 23 files | **Measured count**, n=1 ticket. Exact. |
| A re-run pipeline dropping a previously execution-confirmed finding | **Observed once.** Enough to establish that it *can* happen. |
| Ticket mis-framing (three cases, two causes) | **Anecdotes, no denominator.** Not a rate. |
| The three defect classes | **n=1, unblinded**, sorted after the fact. Weakest claim here. |
| Plan mode at the apply step preventing recurring fix-defects | **Hypothesis under test.** n=2 on the problem; zero measured on the cure. |
| Two parallel models beating one cheap-then-good ladder | **Hypothesis.** Reasoned from sampler behaviour; not yet measured. |
| Explaining in plain English causing an agent to self-correct | **n=1**, cannot separate the mechanism from "more time to think". |
| Fix-code being where defects concentrate | **n=1 count** plus a structural argument that is independently sensible. |

Re-read this table after your next two tickets, and update it with your own numbers.
