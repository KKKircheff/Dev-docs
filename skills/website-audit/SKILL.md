---
name: website-audit
description: "Scores a whole website against a 14-pillar quality guide (foundation/value proposition, UI, UX, copywriting, images, mobile, speed, SEO, GEO/AI search, sales path, trust, accessibility, privacy/legal/security, measurement) and returns a plain-English report with a 0-28 scorecard, evidence for every score, deliberate-drift judgement, and the top 5 fixes by impact. Works on a local website project folder (Next.js, Astro, static HTML, any framework; read-only) or a live URL, and tracks progress between audits. Use it whenever the user asks to audit, evaluate, score, grade or review a website, landing page or web shop as a whole, asks 'how good is my site', 'where is my website now', 'what should I fix first on my site', 'is my site ready to launch', 'check my site for SEO / GEO / conversion / trust', or points at a website repo or URL and wants a verdict, even if they do not say 'audit'. Not for line-by-line UI code lint (web-design-guidelines) or reviewing a code diff."
argument-hint: "[folder-or-url] [--quick] [--focus pillar] [--out folder]"
allowed-tools:
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/contrast.py" *)
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/scan_images.py" *)
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/site_basics.py" *)
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/browser_check.py" *)
  - Bash(python "${CLAUDE_SKILL_DIR}/scripts/psi.py" *)
  - WebFetch
---

# Website audit

Give a founder an honest, evidence-based picture of where a website stands, and what to fix first.

The rulebook is `references/guide.md` ("What makes a good website"). It defines 14 pillars (0 to 13), what good looks like, and when breaking a rule on purpose is fine (deliberate drift). `references/scoring.md` is the short scoring sheet with the rules that keep scores consistent. Scores must follow these files, not general taste.

The value of this audit is **trust in the scores**. A score without evidence is worse than no score, because the founder will act on it. So: every score cites proof (a `file:line`, a URL, a quoted text, a number from a tool). When there is no proof, say "not checked" instead of guessing.

Copy this checklist into your work and tick it off; it keeps a long audit from skipping steps:

```
Audit progress:
- [ ] 1. Target, mode and output folder clear
- [ ] 2. scoring.md read; orientation done (branch, routes, text, live URL)
- [ ] 3. Foundation established (docs or assumed)
- [ ] 4. Evidence gathered per pillar; live scripts run or fallbacks noted
- [ ] 5. All 14 pillars scored with evidence and confidence; top 5 ranked
- [ ] 6. Report and scores.json saved; project otherwise untouched
- [ ] 7. Short chat summary given
```

## 1. Understand the request

Arguments as typed: `$ARGUMENTS` (empty when the skill was triggered by a normal request; then take the target from the request).

Parse them:
- **Target:** a folder path (code mode) or a URL (live mode). A folder with a live URL in its code gets both.
- `--quick`: code only (or URL text only), no PageSpeed, no screenshots. Cheaper and faster.
- `--focus <pillar>`: still score everything briefly, but go deep on that pillar (name or number).
- `--out <folder>`: where to save the report. Defaults are in step 6.

If the target is missing, ask for it. Do not ask other questions up front; infer what you can and state assumptions in the report.

## 2. Read the rulebook and the map

1. Read `references/scoring.md` fully. Read the guide's version line (line 3 of `references/guide.md`). Open a pillar's section in `guide.md` when you score it, instead of reading the whole guide up front (it is long).
2. Read `references/checks-code.md` (folder) and/or `references/checks-live.md` (URL).
3. Code mode: do the "Orientation" steps in `checks-code.md` — framework, routes, where the text lives, branch, uncommitted changes, live URL.

**A project folder is read-only.** The founder may be in the middle of work on a branch. Read files, search, and run the bundled scripts. Do not edit files, install packages, build, start servers, or run git commands that change anything (`checkout`, `stash`, `pull`, `commit`...). Read-only git (`status`, `branch`, `log`, `ls-files`) is fine. Never open or quote files that hold secrets (`.env*`, `serviceAccountKey.json`, keys); listing their names is enough.

If both code and a live URL exist, the live site may run a different version than the branch you read (for example the main branch is live, the work branch is not). Score the code; see "Code and live differ" in `scoring.md`.

## 3. Foundation first

Before scoring anything else, establish pillar 0: audience, promise (value proposition), main goal of the site, brand voice.
- Look for brand, positioning and copywriting docs in the repo (see `checks-code.md` → Foundation).
- Compare them with the real homepage copy.
- No docs → infer from the homepage and mark it **assumed**.

This matters because the drift judgement depends on it. A luxury brand with soft, low-contrast decoration may be a deliberate drift; the same on a discount shop is a flaw.

## 4. Gather evidence

Work pillar by pillar using the checks file. Prefer a few strong pieces of evidence per pillar over a long list. Quote real headlines, real CTA labels, real numbers.

Bundled scripts. Run them with exactly these commands (they are pre-approved, so no permission prompt). Python standard library, except `browser_check.py`, which needs Python Playwright:

| Script | Use |
|---|---|
| `python "${CLAUDE_SKILL_DIR}/scripts/contrast.py" <fg> <bg>` or `--pairs <file>` | WCAG contrast for the theme's real text/background pairs |
| `python "${CLAUDE_SKILL_DIR}/scripts/scan_images.py" <folder>` | Image formats, sizes, largest files |
| `python "${CLAUDE_SKILL_DIR}/scripts/site_basics.py" <url>` | HTTPS, security headers, robots.txt and AI bots, sitemap, llms.txt, head tags, hreflang, JSON-LD, text in the **first (server) HTML** |
| `python "${CLAUDE_SKILL_DIR}/scripts/browser_check.py" <url> --out <temp>` | Real browser: desktop + mobile screenshots, **rendered** H1 and text, real computed text colors with contrast, lab speed, third-party and tracking requests before consent, console errors, tap targets, sideways scroll, keyboard focus, reduced motion |
| `python "${CLAUDE_SKILL_DIR}/scripts/psi.py" <url>` | Core Web Vitals from real users + Lighthouse scores |

Live checks (skip with `--quick`). Run them on the homepage and on one key page:
1. `site_basics.py` and `browser_check.py`. Comparing the two is powerful: much more text or H1s in the rendered page than in the server HTML means content depends on JavaScript.
2. `psi.py` in the background (it can take 90 seconds per strategy). If it prints `PSI_QUOTA`, do not retry. Use Lighthouse via a connected browser tool if there is one (`https://pagespeed.web.dev/analysis?url=<url>`); otherwise use the `browser_check.py` lab numbers and follow "Partial data" in `scoring.md`. Put the `PSI_API_KEY` tip in "What I could not check".
3. Browser fallbacks, in this order, if `browser_check.py` prints `PLAYWRIGHT_MISSING`: a connected browser MCP (Claude in Chrome, Playwright MCP, Chrome DevTools MCP); `npx playwright screenshot --viewport-size=390,844 <url> <file>` for screenshots only; Jina Reader screenshots (`checks-live.md`). Do not try the raw headless Chrome command line; it returns blank pages and can hang.

Save screenshots and tool output in a temp folder (the session scratchpad or the system temp folder), never in the audited project. Look at the screenshots: they are the evidence for UI, Images, Mobile and the first screen of the Foundation.

Local folder with no live URL: ask the user before starting a dev server. Never start one without asking. If they agree, run `browser_check.py` against `http://localhost:<port>`; its lab speed then says little about real users.

When a tool result looks surprising (for example a full-looking page with almost no text in the first HTML), confirm it a second way before reporting it. See "Read the first HTML carefully" in `checks-live.md`.

Big sites: sample. Home + 3 to 5 key pages + the buy or contact path is enough. Say what you sampled.

## 5. Score

For each pillar 0 to 13, follow `scoring.md`:
1. Score **0 / 1 / 2**.
2. Breaks a default rule? Run the drift test. Passes → mark **D**, no points off. Fails → a normal flaw.
3. Broken **"never break"** rule? Apply the threshold in `scoring.md`: a clear, confirmed breach on a key part → 0; minor or unconfirmed → at most 1, labelled "Likely breach: confirm".
4. Apply "Partial data" and "One problem, one place" from `scoring.md`.
5. Give a **confidence**: Checked / Partly checked / Needs a human.
6. No evidence at all → `–`, counts as 0, listed under "What I could not check".

Be fair in both directions. Name real strengths. Do not inflate to be kind or deflate to look strict; the founder uses this to decide where money and time go.

**Top 5 fixes:** rank by impact on the site's main goal (sales, leads, being found), then by effort. A fix that unblocks several pillars (for example server-rendering content helps SEO, GEO and speed) ranks high. Never-break issues go first. If good fixes do not fit in five, list them in "Next after these" (up to 3 lines), so nothing big is lost.

## 6. Write and save

Follow `references/report-template.md` exactly. Plain English, short sentences; explain any technical term the first time. Quote site text in its original language, with a short English translation in brackets when it is not English.

Save to:
- `--out <folder>` if given.
- Code mode: `<project>/docs/website-audit/<YYYY-MM-DD>.md` + `scores.json` in the same folder. Creating this new folder is the one write allowed in the project; tell the user it is a new, uncommitted file.
- Live mode: `./website-audit/<domain>/<YYYY-MM-DD>.md` + `scores.json` in the current working directory.

Before writing, look for an earlier `scores.json` in the same output folder. If found, add the "Change" column and the "Last audit" line.

## 7. Close in chat

Keep it short:
- Total score and the one-line verdict.
- The top 3 fixes, one line each.
- The full path of the report.
- Anything the user must do for a fuller audit (for example set `PSI_API_KEY`, or allow a dev server).
