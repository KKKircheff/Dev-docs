# Report template

Write the report in **plain English**: short sentences, one idea per sentence, common words. Explain a technical term in a few words the first time. The reader is a founder, not a developer. Keep `file:line` paths and URLs exact; they are the proof.

Use this shape. Keep the section order.

```markdown
# Website audit: <site name>

*<YYYY-MM-DD> · Source: <folder path + branch, or URL> · Mode: <full | quick | focus: X> · Guide v<version>*
*<If code and live differ: one line on what differs and which one was scored.> <Tools that were not available, in one line.>*

## The big picture

3 to 5 short sentences. The total score and what it means. The single biggest strength. The single biggest problem.
What to do first, and why.

**Score: <N> / 28** (<strong | solid base, clear gaps | fix the foundation first>)
<If a previous audit exists: "Last audit (<date>): <M> / 28. Change: <+/-X>.">

## What the site is for (Foundation)

- **Audience:** ...
- **Promise:** ...
- **Main goal of the site:** ...
- **Brand voice:** ...
- **Source:** <brand docs found at path> or **assumed** from the homepage copy.

## Scorecard

| # | Pillar | Score | Confidence | One-line reason |
|---|---|---|---|---|
| 0 | Foundation | 2 | Checked | ... |
| 1 | UI | 1 D | Partly checked | ... |
| ... | | | | |
| | **Total** | **N / 28** | | |

Score: 0 = missing or broken · 1 = present but weak · 2 = good · D = deliberate drift that passes the drift test · "–" = not checked (counts as 0 in the total, and is listed below).
Confidence: **Checked** (direct evidence) · **Partly checked** (some evidence, some judgement) · **Needs a human** (cannot be judged by a bot, for example real user tests).
<If a previous audit exists, add a "Change" column: ▲ / ▼ / =.>

## Top 5 fixes

Ordered by impact on the site's main goal, then by effort. Each one:

### 1. <Fix in plain words>
- **Why it matters:** one or two sentences, tied to sales, trust, or being found.
- **Evidence:** `path/file.tsx:42` or URL, with a short quote of what is wrong.
- **What to do:** concrete steps.
- **Effort:** small (hours) / medium (days) / large (weeks).
- **Pillars:** 7, 8

**Next after these:** up to 3 one-line fixes that did not fit in the top 5 but matter (omit if none).

## Pillar by pillar

### 0. Foundation — <score>
- **Good:** ...
- **Gaps:** ...
- **Evidence:** ...

(Repeat for every pillar. Keep each one short: 2 to 6 bullets. Quote real text and real numbers.)

## Deliberate drifts

For each D: the rule broken, the reason (from the brand docs or the site's goal), where it applies, and whether its cost is paid. Also list drifts that **fail** the drift test, and any broken "never break" rule (these score 0).

## What I could not check

A short list of what needs a human or a tool that was not available (for example: real user tests, keyboard and screen-reader test, Core Web Vitals without a PageSpeed API key, events in analytics). Say how to check each one.

## Bottom line

One or two sentences.
```

## scores.json

Save next to the report. Used to show progress on the next audit.

```json
{
  "site": "ecovibefloors.com",
  "source": "C:\\myProjects\\EcoVibeFloors @ ter-hurne-replan",
  "mode": "full",
  "date": "2026-12-22",
  "guide_version": "1.1",
  "total": 17,
  "max": 28,
  "pillars": {
    "0": {"name": "Foundation", "score": 2, "drift": false, "confidence": "Checked"},
    "1": {"name": "UI", "score": 1, "drift": true, "confidence": "Partly checked"}
  },
  "top_fixes": ["Server-render the homepage text", "Add Product and Organization JSON-LD"]
}
```

`score` is 0, 1, 2, or `null` for not checked. Keep the pillar keys `"0"` to `"13"`.
