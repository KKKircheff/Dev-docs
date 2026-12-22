# Checks for a local code folder

How to find evidence for each pillar in a website's source code. Use the guide (`guide.md`) for what "good" means. Use this file for **where to look** and **what counts as proof**.

Scripts are named here by file name only (for example `site_basics.py`). Run them with the exact commands from the table in SKILL.md.

The folder is read-only. Read files, search, and run the bundled scripts. Do not edit, install, build, or change git state.

**Search with a scope.** Never grep the project root: `node_modules`, `.next`, build output and graph or cache folders make it hang or time out. Search the source folders only (for example `app components lib messages i18n hooks utils public`), or use a search tool that respects `.gitignore`.

## Contents
- [Orientation](#orientation)
- [0 Foundation](#0-foundation) · [1 UI](#1-ui) · [2 UX](#2-ux) · [3 Copy](#3-copywriting) · [4 Images](#4-images) · [5 Mobile](#5-mobile)
- [6 Speed](#6-speed) · [7 SEO](#7-seo) · [8 GEO](#8-geo) · [9 Sales](#9-sales-path) · [10 Trust](#10-trust)
- [11 Accessibility](#11-accessibility) · [12 Privacy, legal, security](#12-privacy-legal-security) · [13 Measure](#13-measure)
- [Framework hints](#framework-hints)

## Orientation

Spend the first few minutes on a map, not on details:
- `package.json` (framework, UI library, analytics, animation libraries), `README.md`, `AGENTS.md` / `CLAUDE.md`.
- `git -C <folder> branch --show-current` and `git -C <folder> status --short` (read-only). Record both in the report.
- The route list: which pages exist (for Next.js App Router: folders under `app/` or `app/[locale]/` with a `page.tsx`).
- Where the text lives: locale files (`messages/*.json`, `locales/`, `i18n/`), a CMS, a database seed, or inline JSX.
- The live URL, if the code names one (env fallbacks in `robots.ts`, `sitemap.ts`, `metadataBase`, `next.config.*`, `.env.example`).

Pick the **key pages** to read closely: home, one main category or service page, one product or detail page, the contact or buy path, and about. That is usually 4 to 6 pages. Do not try to read every file.

## 0 Foundation

- Look for brand and strategy docs: `docs/brand*`, `docs/copywriting*`, `docs/positioning*`, `brief*`, `persona*`, `voice*`, and the project overview in `AGENTS.md` / `README.md`.
- Read the homepage hero text and meta title/description. Can you say in one sentence who it is for, what they get, and why this brand?
- Compare the docs with the live copy. A strong brand doc that the copy does not follow is a gap, not a strength.
- Look for the brand's **hard rules**: banned claims, banned words, legal limits, service area (often in `docs/brand/rules*`, a style guide, or a brief). Search the copy for each banned claim. A claim the brand's own rules forbid is an honesty issue (pillar 10, "never break"). Typical risky claims: eco / green / sustainable without proof, "lifetime" guarantees, certifications, "best", delivery or service areas the business does not cover. In the EU, vague green claims are restricted (Directive 2024/825).
- No docs → infer audience, promise and main goal from the homepage and mark them **assumed**.

## 1 UI

- Theme / design tokens: `theme.ts`, `tailwind.config.*`, CSS variables in `globals.css`, `lib/styles/*`. Count main colors and fonts.
- Is there one action color, used for buttons and links? Search for raw hex values in components: many one-off colors mean a weak system.
- Contrast: collect the real text/background pairs (body text, muted text, button text on button color, text over hero images or overlays). Write them to a file and run `contrast.py --pairs <file>`. Use `--on` for transparent colors.
- Fonts: how many families, how they load (`next/font`, `@font-face`, Google Fonts link), body size.
- Motion: search for `framer-motion`, `motion`, `gsap`, `@keyframes`, `transition`, `animation`, `useScroll`, `IntersectionObserver`. Note durations. Search for `prefers-reduced-motion` or `useReducedMotion`. Animation with no reduced-motion support is a finding.
- Shared components vs one-off styling (an atomic or component folder is a good sign).

## 2 UX

- Navigation component: number of top items, label wording, mobile menu.
- Search, filters and sorting on catalog pages.
- Forms: count fields, labels, inline error messages, what happens on success (`react-hook-form`, `zod`, server actions).
- 404 page (`not-found.tsx` or similar): does it offer a next step?
- Pop-ups and modals that open on load (search `open={true}`, `setTimeout` with a modal, newsletter pop-ups).
- Dead ends: thank-you and confirmation pages with no next step.

## 3 Copywriting

- Read the locale files (or page text) for the key pages, in **every language**. Quote the real headline and subheadline.
- Benefit vs feature, specific vs vague, buzzwords, length, scannability, CTA labels ("Submit", "Learn more" vs a verb + result).
- Objections answered? Look for FAQ, guarantee, delivery and price info.
- Multi-language: are both versions natural? Signs of machine-only translation: odd word order, untranslated strings, English left in the other locale, keys missing in one locale. Compare key counts between locale files.
- Brand voice: does the copy match the voice in the brand docs?

## 4 Images

- Run `scan_images.py <folder>/public` (or the assets folder). Note total size, share of modern formats, largest files.
- Image component: `next/image` / `<Image>` (resizes and converts at request time, so a JPG source is less of a problem) vs raw `<img>`. Search `<img ` in components.
- Hero image: `priority` / `fetchPriority="high"` set? Below-the-fold images lazy?
- `alt` text: search for `alt=""`, `alt={`, and images with no alt. Are alts descriptive, translated, and tied to the product?
- Images from a CMS or storage bucket (Firebase, S3, Cloudinary): check how URLs are built and whether sizes are requested.
- Do the images show the value (product in a room, close-ups, scale) or only a product on white? Judge from file names and, if possible, screenshots.

## 5 Mobile

- Responsive patterns: breakpoints in the theme, `sx={{ xs:..., md:... }}`, Tailwind `sm:` / `md:`, media queries.
- Device sniffing (`react-device-detect`, user-agent checks) that renders different content per device can hurt SEO and cause layout jumps. Note it.
- Tap targets: icon buttons with tiny sizes; sticky mobile CTA present?
- Input types for forms (`type="tel"`, `type="email"`, `autoComplete`).

## 6 Speed

Code cannot measure real speed. Collect **risk signals** and confirm with `psi.py` if a live URL exists:
- `'use client'` at the top of whole pages or layouts (sends more JavaScript, can hide content from the first HTML).
- Providers in the root layout that render nothing until the browser is ready (`if (!mounted) return null`, `if (!isHydrated) return null`, auth or theme providers waiting for a client value). One such wrapper empties the server HTML of **every** page. This is a top SEO and GEO finding; confirm it with `site_basics.py` on the live URL if there is one.
- Heavy libraries in the client bundle (chart, editor, syntax highlighter, AI SDK, whole icon packs).
- Third-party scripts in the layout (chat widgets, trackers, embeds).
- Data fetched on the client for main content instead of on the server.
- Font loading strategy; layout shift risks (images without width/height, late banners).
- Any existing speed notes in the repo (for example `speed-up-*.md`, Lighthouse reports).

## 7 SEO

- Metadata per page: `generateMetadata` / `export const metadata`, `<title>`, description, `metadataBase`, canonical, `alternates.languages` (hreflang), Open Graph image.
- Are titles unique per page and per language? Look for one generic title reused everywhere.
- `robots.ts` / `robots.txt` and `sitemap.ts` / `sitemap.xml`: correct base URL, all locales, hreflang alternates, admin and private routes excluded.
- One H1 per page: find the heading component and how pages use it (MUI `variant="h1"` vs `component="h1"` — the visual style and the HTML tag can differ).
- Structured data: search `application/ld+json`, `schema.org`, `@type`. Which types (Organization, LocalBusiness, Product, Offer, BreadcrumbList, FAQPage, Article)?
- Content rendered on the server? Main text inside client-only components (`dynamic(..., { ssr: false })`, data loaded in `useEffect`) may not be in the first HTML.
- Internal links, breadcrumbs, URL shape (readable slugs per language).
- Blog or content section: exists, recent, useful?

## 8 GEO

- AI crawler rules in `robots.ts` / `robots.txt` (GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended ...). Blocked on purpose or by accident?
- `llms.txt` in `public/` or a route (optional, low value; note it, do not reward it much).
- Question-style headings with direct answers (FAQ sections, guides).
- Facts and numbers in the copy (sizes, warranties, certifications, delivery times).
- Entity data: Organization / LocalBusiness JSON-LD, consistent name, address, phone; `sameAs` links to social profiles.
- Any existing GEO / LLM notes in the repo (for example `docs/LLM-optimizations/`).

## 9 Sales path

- Map the main flow in routes: landing → category → product → basket / sample / quote → checkout or contact → thank you.
- Main CTA per key page: label, position (hero?), repeated? Count competing CTAs.
- Prices visible? "From €X" or ranges? Currency per locale?
- Risk reducers near the CTA: samples, guarantee, delivery, returns.
- Checkout or request form: number of fields, guest option, payment methods per market.
- Follow-up: confirmation emails, abandoned basket (search for email sending in API routes or functions).

## 10 Trust

- Reviews / testimonials components and their data source (real platform vs hard-coded).
- About page, team, story; contact page with address, phone, company number.
- Certificates, partner brands, guarantees (pages or components).
- Typos and leftover placeholder text (`lorem`, `TODO`, `test`) in locale files.

## 11 Accessibility

- `alt` attributes, form `label`s / `aria-label` on icon buttons, `lang` on `<html>` per locale.
- Keyboard: custom clickable `div`s with `onClick` but no `role` / `tabIndex` / key handler.
- Focus styles removed (`outline: none` without replacement).
- Contrast results from `contrast.py`.
- Accessibility statement page exists (route like `accessibility`).
- Avoid crediting overlay widgets (accessiBe-style scripts) as accessibility.

## 12 Privacy, legal, security

- Pages: privacy policy, terms, GDPR, cookie policy, accessibility statement, company details (VAT, company register number).
- Cookie consent: component exists? Does tracking wait for consent (consent mode, conditional script loading)? Is "Reject" as easy as "Accept"?
- Security headers in `next.config.*` (`headers()`), hosting config (`firebase.json`, `vercel.json`, `apphosting.yaml`, `_headers`, `netlify.toml`).
- Secrets: run `git -C <folder> ls-files` and look for **names** like `.env`, `serviceAccountKey.json`, `*.pem`, `*credentials*`. A secret file tracked in git is a serious finding. **Never open or quote secret files.** An untracked secret file in the folder is fine if `.gitignore` covers it; say so.
- Auth on admin routes (middleware / proxy checks).
- **Public forms and endpoints that send email or write data.** Who decides the recipient and the content: the server, or the browser? If the browser writes the recipient list or the email body straight into a database or API (for example a Firebase "Trigger Email" `mail` / `contacts` collection, a Supabase table with an email trigger, an API route that takes `to` from the request), anyone can use the site to send spam. Read the database rules (`firestore.rules`, Supabase policies) and the form code. Safe pattern: a server action or API route with fixed recipients, validation, and rate limiting or a captcha. If the trigger is configured outside the code (a console extension), mark it "Likely breach: confirm" and say what to check.
- Rate limiting or bot protection on forms and AI chat endpoints (cost and abuse risk).

## 13 Measure

- Analytics: GA4 (`gtag`, `@next/third-parties`), Plausible, Fathom, Vercel Analytics, PostHog, Clarity, Meta Pixel.
- Events on key actions (CTA click, form submit, add to basket).
- Consent integration with analytics.
- Error monitoring (Sentry etc.) is a plus.
- Can non-developers edit content (CMS, admin panel)?

## Framework hints

- **Next.js App Router:** pages = `app/**/page.tsx`; metadata = `generateMetadata`; `robots.ts`, `sitemap.ts`, `opengraph-image.*`; `'use client'` marks client components; middleware may be `middleware.ts` or `proxy.ts` (Next 16). next-intl: `messages/*.json`, `i18n/routing.ts`.
- **Next.js Pages Router:** `pages/`, `next/head`, `getStaticProps` / `getServerSideProps`.
- **Astro:** `src/pages`, frontmatter, `<Image />`, mostly server HTML by default.
- **Plain HTML / static:** read the HTML files directly; head tags are right there.
- **WordPress / Shopify theme folders:** templates in `.php` / `.liquid`; most content lives in the CMS, so the live URL check matters more.
- **SPA (Vite + React, CRA):** content is rendered in the browser; first HTML is nearly empty. This is an SEO and GEO risk unless pre-rendered.
