---
name: jina-clone
description: >
  Fetches the full HTML structure, layout, and styling of a URL using Jina Reader, saves it to the
  project's _jina/ folder for reference, and helps replicate or adapt the design in your own stack.
  Use this skill when the user wants to copy, clone, or replicate a website's layout or design —
  trigger on phrases like "clone this site", "copy this layout", "build something like this",
  "replicate this design", "I want a page structured like", "use this as a reference for the design",
  or when the user shares a URL as a visual/structural reference for something they're building.
  Unlike jina-reader (which gets clean text), this skill preserves HTML structure, class names,
  sections, nav, divs — everything needed to understand and reproduce a layout.
---

# jina-clone — HTML Structure & Layout Fetcher

## Why this exists

When you want to replicate a design or layout, you need the **structure**, not just the text:
- Which sections exist and in what order
- How nav, hero, grid, cards, footer are organized
- Class names and semantic HTML that reveal the design intent
- Inline styles or Tailwind/CSS classes that hint at spacing and layout

This skill fetches the full HTML (not markdown) and saves it to `_jina/` as a reference you can
annotate, diff, and use while building your own implementation.

## Workflow

### Step 1 — Fetch HTML structure and save to `_jina/`

```bash
mkdir -p _jina

# Fetch as HTML — preserves structure, sections, class names
curl -s "https://r.jina.ai/https://example.com" \
  -H "X-Return-Format: html" \
  -H "X-No-Images: true" \
  > "_jina/example.com-clone-$(date +%Y%m%d-%H%M%S).html"
```

**Filename pattern:** `_jina/[domain]-clone-[YYYYMMDD-HHMMSS].html`
Examples: `_jina/floer.com-clone-20260316-143022.html`

### Step 2 — Understand the structure

After saving, analyze the layout systematically:

```bash
# Check file size
wc -l "_jina/[filename].html"

# Extract all section/nav/main/footer/div-with-class structure
grep -E "<(section|nav|main|footer|header|article)|<div class=" "_jina/[filename].html" | head -80
```

Then use the `Read` tool to read specific parts of the file.

Build a mental map:
1. **Page sections** — what are the top-level blocks?
2. **Navigation pattern** — how is nav structured?
3. **Hero/banner** — layout, CTA placement
4. **Content grids** — how are cards/items organized?
5. **Typography hierarchy** — h1/h2/h3 patterns
6. **Footer structure** — columns, links, legal

### Step 3 — Replicate in the project's stack

After understanding the structure, implement it using the project's actual stack:
- **This project uses**: Next.js 15 + MUI v7 + next-intl
- Map HTML sections → MUI `Stack`, `Grid`, `Container`, `Card` etc.
- Replace raw divs with semantic MUI components
- Use the project's theme colors and typography (see `lib/theme.ts`)
- Never copy CSS classes directly — adapt to MUI's `sx` prop or theme

### Step 4 — Keep the file as reference

The saved `.html` file in `_jina/` serves as a persistent reference while building.
Add annotations directly in the file:

```html
<!-- ANNOTATION: This is their hero section — we want similar split layout with image right -->
<!-- ANNOTATION: They use CSS grid with 3 cols here — use MUI Grid size={{ xs: 12, md: 4 }} -->
```

## Also fetch a screenshot (optional)

If you need a visual reference alongside the HTML:

```bash
# Jina screenshot endpoint
curl -s "https://r.jina.ai/https://example.com" \
  -H "X-Return-Format: screenshot" \
  --output "_jina/example.com-screenshot.jpg"
```

This gives a full-page screenshot saved locally — useful for design reference without opening a browser.

## What to do with images

Images are stripped by default (`X-No-Images: true`). If you need to know what images/assets
a site uses (e.g., to find their CDN pattern or asset naming), fetch without that header:

```bash
curl -s "https://r.jina.ai/https://example.com" \
  -H "X-Return-Format: html" \
  -H "X-With-Images-Summary: all" \
  > "_jina/example.com-with-assets.html"
```

## Rate limits & API key

- **Without key**: 20 RPM — fine for cloning 1–3 pages
- **With free key**: 500 RPM + 10M free tokens (get at jina.ai)
  - Add `-H "Authorization: Bearer $JINA_API_KEY"` to curl commands

## Example

User: "I want to build a landing page like this one: https://floer.com/en — use it as a reference"

```bash
mkdir -p _jina
curl -s "https://r.jina.ai/https://floer.com/en" \
  -H "X-Return-Format: html" \
  -H "X-No-Images: true" \
  > "_jina/floer.com-clone-20260316-143022.html"
```

Then: scan section structure → map to MUI components → implement in `app/[locale]/` → reference
the saved file for layout decisions throughout development.
