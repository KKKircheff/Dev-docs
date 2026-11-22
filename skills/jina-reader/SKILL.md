---
name: jina-reader
description: >
  Fetches the full text content of any URL using Jina Reader (r.jina.ai), saves it as clean markdown
  to the project's _jina/ folder, then reads it selectively to avoid overwhelming the context window.
  Use this skill whenever the user pastes a URL and wants to read, research, summarize, or extract
  information from it. Trigger on phrases like "read this", "what does this page say", "check this link",
  "summarize this article", "look at this documentation", or when a bare URL is pasted expecting analysis.
  Also use when previous WebFetch attempts returned incomplete or truncated results. Prefer this over
  Claude's built-in WebFetch for any non-trivial content reading task — Jina returns the full page text,
  not a summarized digest.
---

# jina-reader — Full Text Content Fetcher

## Why this exists

Claude's built-in `WebFetch` returns a *summarized answer* about a page, not the actual content:
- Truncates to 100 KB, summarizes via small model — you get an interpretation, not the source
- Max 125-char quotes, requires you to already know the right question
- Useless for research, documentation reading, or content comparison

**Jina Reader returns the complete clean Markdown** of any page — no summarization, no truncation.
We save it to `_jina/` so Claude can read it selectively without blowing up the context window.

## Workflow

### Step 1 — Fetch via Jina and save to `_jina/`

Generate a filename from the domain + timestamp, then fetch and save:

```bash
# Create _jina/ folder if it doesn't exist
mkdir -p _jina

# Fetch and save (replace URL with actual target)
curl -s "https://r.jina.ai/https://example.com/page" \
  -H "X-Return-Format: markdown" \
  -H "X-No-Images: true" \
  -H "X-Remove-Selector: nav,footer,aside,header,[class*='cookie'],[class*='banner'],[id*='cookie']" \
  > "_jina/example.com-$(date +%Y%m%d-%H%M%S).md"
```

**Filename pattern:** `_jina/[domain]-[YYYYMMDD-HHMMSS].md`
Examples: `_jina/nextjs.org-20260316-143022.md`, `_jina/mui.com-20260316-143055.md`

### Step 2 — Read selectively, not all at once

After saving, **do not load the entire file into context**. Instead:

```bash
# Check size first
wc -l "_jina/[filename].md"

# Scan headings to understand structure
grep "^#" "_jina/[filename].md"

# Read specific section if you know what you need
grep -A 50 "## Installation" "_jina/[filename].md"
```

Then use the `Read` tool with `offset` and `limit` to read only the relevant sections.

### Step 3 — Answer from file content

Base your answer on the actual saved file content, not on prior knowledge or summaries.
Tell the user: *"I've saved the page to `_jina/[filename].md` — here's what it says about [topic]..."*

## Default curl headers (always use these)

| Header | Value | Why |
|--------|-------|-----|
| `X-Return-Format` | `markdown` | Clean text, no HTML noise |
| `X-No-Images` | `true` | Skip images — saves tokens, we don't need them |
| `X-Remove-Selector` | `nav,footer,aside,header,[class*='cookie']` | Strip boilerplate |

## When to fetch multiple URLs

If the user pastes several URLs, fetch them all in parallel (multiple curl commands in one Bash call),
save each to its own file, then read them selectively for comparison.

## Rate limits & API key

- **Without key**: 20 RPM — fine for typical session use (1–5 pages)
- **With free key**: 500 RPM + 10M free tokens — recommended if you fetch frequently
  - Get one at jina.ai, then add `-H "Authorization: Bearer YOUR_KEY"` to the curl command
  - Or set `JINA_API_KEY` env var and use `-H "Authorization: Bearer $JINA_API_KEY"`

## Annotating saved files

The `_jina/` folder is project-local — you can add notes directly to saved files:

```markdown
<!-- ANNOTATION: This is the MUI v7 Grid API — note the new `size` prop replacing xs/md/lg -->
```

Files are gitignored by default. Remove `/_jina` from `.gitignore` if you want to commit research.

## Example

User: "Read this and tell me if MUI v7 Grid changed the API: https://mui.com/material-ui/react-grid/"

```bash
mkdir -p _jina
curl -s "https://r.jina.ai/https://mui.com/material-ui/react-grid/" \
  -H "X-Return-Format: markdown" \
  -H "X-No-Images: true" \
  -H "X-Remove-Selector: nav,footer,aside,header" \
  > "_jina/mui.com-grid-20260316-143022.md"
```

Then scan headings, read relevant sections, answer from actual content.
