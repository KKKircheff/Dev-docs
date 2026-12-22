# website-audit

A Claude Code skill that scores a website against our guide, "What makes a good website".

**The idea:** you point it at a website project folder or a live URL. It checks 14 pillars (foundation, UI, UX, copy, images, mobile, speed, SEO, GEO, sales path, trust, accessibility, legal and security, measurement). You get a plain-English report with a 0–28 score, proof for every score, and the top 5 fixes. Run it again later to see progress.

## Use

```
/website-audit C:\myProjects\EcoVibeFloors          # a local project (read-only)
/website-audit https://ecovibefloors.com            # a live site
/website-audit <target> --quick                     # cheaper: no PageSpeed, no screenshots
/website-audit <target> --focus seo                 # go deep on one pillar
/website-audit <target> --out C:\some\folder        # choose where the report goes
```

Or just ask: "how good is my site?", "what should I fix first on ecovibefloors?".

Reports go to `<project>/docs/website-audit/<date>.md` (code) or `./website-audit/<domain>/<date>.md` (URL), with a `scores.json` for progress tracking.

## What it never does

- It never edits, builds, installs or changes git state in the audited project. The only write is the new report folder.
- It never opens secret files. It only lists their names, to warn if one is tracked in git.
- It never submits forms or places orders on a live site.

## Setup

- Python 3. Most scripts use only the standard library; `browser_check.py` needs Playwright (below).
- Optional, recommended: a free Google PageSpeed Insights API key. Without it, Google's shared quota is often used up and the speed check fails.
  1. Google Cloud console → create a project → enable "PageSpeed Insights API" → Credentials → Create API key.
  2. Set it as the user environment variable `PSI_API_KEY`.
- Recommended: Python Playwright, for the real-browser check (screenshots, real colors, keyboard, lab speed, trackers):
  `pip install playwright` and `python -m playwright install chromium`. Already installed on the founder's machine.
  Without it the skill falls back to a connected browser MCP (Claude in Chrome, Playwright MCP, Chrome DevTools MCP),
  then the `npx playwright screenshot` command, then Jina Reader screenshots.
- `agent-browser` would also work on a normal terminal, but its background service needs a local network port,
  which the Claude Code sandbox blocks. The bundled Playwright script avoids that.

## Install

The frontmatter uses Claude Code fields (`argument-hint`, `allowed-tools` with `${CLAUDE_SKILL_DIR}`). To upload it to claude.ai or the Skills API instead, move `argument-hint` under `metadata:` first; those paths reject unknown top-level keys.


The source lives in `Dev-docs/skills/website-audit/`. Copy the folder to `~/.claude/skills/website-audit/` for global use.

## Keep the guide in sync

`references/guide.md` is a copy of `Dev-docs/docs/what-makes-a-good-website.md`. The `docs/` file is the master. After you edit it, copy it again:

```
cp docs/what-makes-a-good-website.md skills/website-audit/references/guide.md
cp -r skills/website-audit ~/.claude/skills/
```

## Files

- `SKILL.md` — the workflow Claude follows.
- `references/guide.md` — the rulebook.
- `references/scoring.md` — the short scoring sheet and consistency rules (read every audit).
- `references/checks-code.md` — where to find evidence in source code.
- `references/checks-live.md` — where to find evidence on a live site.
- `references/report-template.md` — report and `scores.json` shape.
- `scripts/` — contrast, image scan, PageSpeed, site basics, real-browser check (`browser_check.py`).
- `evals/evals.json` — test prompts.
