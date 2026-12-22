# Checks for a live URL

How to find evidence for each pillar on a live website. Use the guide (`guide.md`) for what "good" means.

Scripts are named here by file name only (for example `site_basics.py`). Run them with the exact commands from the table in SKILL.md.

Only read public pages. Do not submit forms, create accounts, add real orders, or click anything that sends data. Viewing the cart or the first checkout step is fine; stop before payment or personal details.

## Tools, in order of value

1. **`site_basics.py <url>`** — HTTPS, security headers, robots.txt with AI bot rules, sitemap, llms.txt, title, description, canonical, hreflang, H1 count, JSON-LD types, image alts, and how much text is in the **first (server) HTML**.
2. **`browser_check.py <url> --out <temp folder>`** — a real Chromium browser (Python Playwright, no plugin needed). Desktop and mobile screenshots, the **rendered** H1s and text, real computed text colors with contrast ratios, lab speed, third-party domains, tracking that fires before any consent click, console errors, sideways scroll and small tap targets on mobile, keyboard focus on the first 12 Tab stops, and animations with and without reduced motion. About 30 to 60 seconds. Open the PNG screenshots it saves and look at them.
3. **`psi.py <url>`** — Core Web Vitals from real users (if the site has enough traffic) and Lighthouse scores with the top failed audits. 30 to 90 seconds per strategy; run it in the background.
4. **Page text** — WebFetch, or the `jina-reader` skill if WebFetch fails, for the readable text of 3 to 6 key pages (home, category or service, product or detail, contact or buy, about), and every language version of the homepage. Note: WebFetch sees roughly what a simple AI crawler sees; if it returns almost nothing, that is GEO evidence too.

### If `browser_check.py` cannot run

It prints `PLAYWRIGHT_MISSING` when Python Playwright is not installed. Then, in order:
- A connected browser MCP: Claude in Chrome, Playwright MCP, or Chrome DevTools MCP. Create your own tab. Use JavaScript (`getComputedStyle`) for real colors.
- `npx playwright screenshot --viewport-size=390,844 --wait-for-timeout=3000 <url> <file.png>` (and `1366,900` for desktop): screenshots only.
- Jina Reader screenshots: `curl -H "X-Return-Format: screenshot" https://r.jina.ai/<url>` returns an image URL. For mobile, POST JSON `{"url": "<url>", "viewport": {"width": 390, "height": 844, "isMobile": true}}`. Colors sampled from screenshot pixels are approximate: say so, and do not base a "never break" 0 on them alone.
- Do not use the raw headless Chrome command line (`chrome --headless --screenshot`): it gives blank pages on modern sites and can hang.

Without any screenshots, UI, Images and Mobile are at most "Partly checked" (see `scoring.md`).

Saving screenshots and page HTML to a temp folder is part of reading the site. Keep them out of any project folder.

### Sanity-check odd tool results

Tools can be fooled by hidden elements. A 1.04:1 contrast on a language-menu item that is closed, or a "button" with text "0" (a cart badge), may not be what users see. Before you report a number, check it against the screenshot.

## Read the first HTML carefully

`site_basics.py` reports how much visible text and how many H1s and images are in the **server HTML** (what a crawler gets before JavaScript runs).

If the numbers are very low (for example, under 500 characters of text, 0 H1, 0 images) on a page that looks full in the browser:
- Confirm first. Fetch the raw HTML and search it for a phrase you saw on the page. Frameworks may put the content inside `<script>` data (Next.js RSC payload, `__NEXT_DATA__`) or behind client-only rendering.
- Content only in script data or only after JavaScript: Google can usually still render it, but slower and less reliably. Many AI crawlers do not run JavaScript, so they see an almost empty page. This is a real SEO and GEO risk. Report it as a finding with the evidence, and say how sure you are.

## Per pillar

| Pillar | What to look at |
|---|---|
| 0 Foundation | Homepage first screen (screenshot + hero text). The 5-second test: who, what, why us, what to do next. About page. |
| 1 UI | Screenshots: hierarchy, color system, one action color, whitespace, consistency across 3 pages. Real contrast from `browser_check.py`. Motion: `browser_check.py` counts running animations with and without reduced motion (fewer or zero with reduced motion = supported). |
| 2 UX | Menu items and labels, search, filters, path from home to the main action in clicks, pop-ups on load, 404 page (visit `/<random-path>`). |
| 3 Copy | Real headlines and CTAs quoted from the page text, every language. Benefit vs feature, specific vs vague, objections answered. |
| 4 Images | Screenshots for story and style; Lighthouse image audits (size, format, lazy loading); alt count from `site_basics.py`. |
| 5 Mobile | Mobile screenshots, sideways scroll and tap targets from `browser_check.py`, sticky CTA, PSI mobile scores. |
| 6 Speed | `psi.py` field data first (real users). No field data → Lighthouse score, then `browser_check.py` lab numbers. Follow "Partial data" in `scoring.md`. |
| 7 SEO | `site_basics.py` head tags, hreflang, sitemap, JSON-LD; Lighthouse SEO score; title and description per key page and language; text in first HTML. |
| 8 GEO | AI bot rules from robots.txt, llms.txt (low value), Organization/Product/FAQ JSON-LD, question headings, facts and numbers, text in the server HTML. Brand visibility: the built-in web search is US-only, so for a local brand use the `ddg-search` skill or DuckDuckGo MCP with the market's region if available; otherwise mark "Needs a human" and suggest asking ChatGPT / Perplexity / Google AI Mode the buyer's question in the local language. |
| 9 Sales | Main CTA per page, prices, path length, risk reducers, payment and delivery info, contact options. |
| 10 Trust | Reviews and where they come from, about/team, address and phone, company number, certificates, typos. |
| 11 Accessibility | `browser_check.py` contrast and keyboard focus, Lighthouse Accessibility score and failed audits, `html lang`, image alts, accessibility statement page. A full keyboard flow and a screen-reader test still need a human: say so. |
| 12 Legal, security | HTTPS redirect, security headers, privacy/terms/cookie pages, cookie banner (screenshot: is "Reject" as easy as "Accept"?), tracking before consent from `browser_check.py`. |
| 13 Measure | Third-party and tracking requests from `browser_check.py`. Analytics that loads only after consent or later is invisible from outside: "none detected" is not proof of none (see `scoring.md`). Events cannot be confirmed from outside: say so. |
