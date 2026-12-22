# What Makes a Good Website

*Version 1.1 · 22 December 2026 · Draft for discussion*

## Contents

- The big picture
- 0. Foundation: strategy and value proposition
- A. Experience: 1 UI · 2 UX · 3 Copywriting · 4 Images and media · 5 Mobile first
- B. Findability: 6 Speed and performance · 7 SEO · 8 GEO
- C. Conversion: 9 Sales path · 10 Trust and credibility
- D. Care: 11 Accessibility · 12 Privacy, legal and security · 13 Measure and improve
- How it fits together
- When to break the rules on purpose (drift test, common drifts, rules we never break)
- Scorecard
- What was added and why · Bottom line · Sources

## The big picture

A good website has one job. It helps the right visitor understand what we offer, trust us, and take the next step.

Everything in this guide serves that one job. Nice colors, smart texts, fast pages and good photos are not goals on their own. They are tools. Each one either helps the visitor move forward, or it gets in the way.

That is why this guide starts with a **foundation**: who the site is for and what we promise them (the value proposition). If the foundation is weak, every other pillar becomes guesswork. Good design cannot save an unclear offer.

The guide has 13 pillars in 5 groups:

| Group | Pillars | The question it answers |
|---|---|---|
| **0. Foundation** | Strategy and value proposition | Who is this for, and why should they care? |
| **A. Experience** | 1 UI · 2 UX · 3 Copywriting · 4 Images and media · 5 Mobile | Is it pleasant, clear and easy? |
| **B. Findability** | 6 Speed · 7 SEO · 8 GEO | Can people and machines find it and load it fast? |
| **C. Conversion** | 9 Sales path · 10 Trust | Does it lead people to buy, and do they feel safe? |
| **D. Care** | 11 Accessibility · 12 Privacy, legal, security · 13 Measure and improve | Is it open to all, legal, safe, and getting better? |

Pillars 1 to 4, 7, 8 and 9 come from the founder's first list. The rest are additions (see "What was added and why" at the end).

---

## 0. Foundation: strategy and value proposition

**Why it matters.** Every pillar below needs a reference point. "Is this headline good?" has no answer until we know who reads it and what they want. The value proposition is that reference point.

**What good looks like**
- One clear sentence: *We help [who] get [result] by [how], unlike [alternative].*
- A short list of 1 to 3 main audiences (personas: a short profile of a typical visitor), with their main problem and their main doubt.
- One main goal per page. A page that tries to do five things does none of them well.
- A brand voice described in 3 to 4 words, with "we are / we are not" examples. For example: "direct, warm, expert; not salesy, not cute".
- A list of the top 5 questions and objections a buyer has before they buy.

**Common mistakes**
- Starting with design before the message is clear.
- Talking about ourselves ("we are innovative") instead of the visitor's result.
- Writing for "everyone".

**How to check**
- The 5-second test. Show the homepage to a stranger for 5 seconds. Ask: what does this company do, for whom, and what can I do here? If they cannot answer, the foundation is not visible.

---

## A. Experience

### 1. UI (visual design)

**Why it matters.** People judge a site in a fraction of a second. A clean, consistent look makes the brand feel professional and makes content easier to read. A messy look costs trust before anyone reads a word.

**What good looks like**
- **A design system.** A small set of reusable rules: colors, fonts, spacing, buttons, cards. Built once, used everywhere. It keeps the site consistent and makes new pages cheap to build.
- **A clear color system.** One primary brand color, one accent color for actions (buttons), neutrals for text and backgrounds, and fixed colors for success, warning and error. The action color is used only for actions, so the eye learns "this color = click here".
- **Contrast that people can read.** Body text at least 4.5:1 against its background, large text at least 3:1 (WCAG AA, the main web accessibility standard).
- **Typography.** At most 2 font families. Body text about 16 to 18 px. Line length about 50 to 75 characters. Clear size steps between headings.
- **Whitespace and hierarchy.** The most important thing on the screen is the biggest or boldest. Space groups related things together.
- **Balanced animation.** Motion should explain, not decorate. Rules of thumb:
  - Small feedback (hover, toggle): about 150 to 200 ms.
  - Menus, accordions, dropdowns: about 200 to 300 ms.
  - Large panels and page transitions: about 300 to 500 ms.
  - Feedback that takes longer than about 500 ms feels slow.
  - Match the topic. A law firm or a clinic wants calm, minimal motion. A game studio or a fashion brand can be more playful.
  - Respect the "reduce motion" setting on the visitor's device (`prefers-reduced-motion`). For those users, replace movement with a simple fade or no animation.
  - Never animate in a way that blocks reading or delays the main content.

**Common mistakes**
- Too many colors, or the button color used for decoration.
- Grey text on grey background that looks elegant but is hard to read.
- Scroll animations on every section, so the page feels slow and busy.
- Every page designed by hand, with small differences everywhere.

**How to check**
- A contrast checker on key text and buttons.
- Squint test: blur your eyes. Can you still see what is most important and where the main button is?
- Open three random pages side by side. Do they look like one brand?

### 2. UX (user experience)

**Why it matters.** Visitors do not read websites, they scan them. If they cannot find what they need in a few seconds, they leave. Every extra step or moment of confusion loses people.

**What good looks like**
- **Simple navigation.** About 5 to 7 main menu items. Labels use the visitor's words, not internal names.
- **Clear paths.** For each main audience, a short and obvious route from landing to the goal (buy, book, contact).
- **Familiar patterns.** Logo top left goes home. Cart top right. Underlined text is a link. Do not reinvent what people already know.
- **Short forms.** Ask only what is needed. Show errors next to the field, in plain words, and keep what the user already typed.
- **Feedback on every action.** Buttons react, loading is shown, success is confirmed.
- **Search** when the site has many products or pages.
- **No dead ends.** Every page, including 404 (page not found) and "thank you" pages, offers a useful next step.

**Common mistakes**
- Pop-ups that cover the content the moment the page opens.
- Hiding prices or key information behind a "contact us".
- Clever menu labels nobody understands.
- Forcing an account before checkout.

**How to check**
- Watch 3 to 5 real people try to do one task (for example "buy product X"). Do not help. Note where they hesitate. Five users find most of the big problems.
- Session recordings and heatmaps (tools like Microsoft Clarity, free) show where people click, scroll and get stuck.

### 3. Copywriting

**Why it matters.** Words do most of the selling. Design gets attention, but text explains the value, answers doubts and asks for the action. Text is also what search engines and AI assistants read.

**What good looks like**
- **Headline = value.** The main headline says the result the visitor gets, not the company name. Subheadline says how, or for whom.
- **Benefits before features.** Feature: "12-hour battery". Benefit: "Works all day without a charger". Show both, benefit first.
- **Plain language.** Short sentences. Common words. Aim for a reading level a 12 to 14 year old can follow. Experts like plain text too, because it is faster.
- **Consistent brand voice** on every page, button and error message.
- **Specific, not vague.** "Delivered in 2 days" beats "fast delivery". Numbers, names and examples build belief.
- **Answer objections on the page.** Price, risk, effort, "will it work for me?". An FAQ section helps.
- **Clear calls to action (CTA: the button or link that asks for the next step).** Use a verb and the result: "Get my free quote", not "Submit".
- **Scannable.** Clear headings, short paragraphs, bullet lists, bold key phrases.
- **Every language is a first-class language.** If the site has more than one language, each version is written or edited by a native speaker. Machine translation alone sounds wrong and costs trust. The value proposition and the voice must work in each language, not only be translated word for word.

**Common mistakes**
- Buzzwords: "innovative", "solutions", "world-class", "seamless".
- Walls of text with no headings.
- Every page sounds like a different writer.
- Generic AI-written text that says nothing specific. It is easy to spot, and it lowers trust.

**How to check**
- Read it out loud. Where you stumble, the reader stumbles too.
- "So what?" test. After each claim, ask "so what?". If there is no answer for the visitor, rewrite it.
- A readability tool such as Hemingway Editor.

### 4. Images and media

**Why it matters.** Images show what words can only claim. A good product photo answers "what exactly do I get?" in one look. Images are also the heaviest part of most pages, so they affect speed.

**What good looks like**
- **Images carry the value proposition.** Show the product in use and the result for the customer, not only the product on white.
- **Consistent style.** Same light, color grading, angles and mood across the site, matching the brand voice.
- **Real over stock.** Real team, real customers, real products build trust. Obvious stock photos and obvious AI images reduce it.
- **Enough detail to decide.** For products: several angles, close-ups, scale (next to a hand or person), and video where useful.
- **Technically light.**
  - Modern formats (AVIF or WebP).
  - The right size for each screen (responsive images).
  - Lazy loading for images below the first screen (they load only when the user scrolls to them).
  - The main hero image loads first, not lazily.
  - Width and height set, so the page does not jump while loading.
- **Alt text.** A short description of each meaningful image. It helps blind users, search engines and AI assistants understand the image.

**Common mistakes**
- Pretty images that have no link to the message.
- Huge uncompressed photos that slow the page.
- Text baked into images (search engines and screen readers cannot read it, and it does not translate).
- Auto-play video with sound.

**How to check**
- Cover the text. Do the images alone tell the story of what we sell and why it is good?
- PageSpeed Insights flags oversized images.

### 5. Mobile first

**Why it matters.** For most sites, more than half of visitors come on a phone. Google also judges the site by its mobile version. A site that is only "fine" on mobile is not fine.

**What good looks like**
- Designed for the small screen first, then expanded for desktop.
- Buttons and links large enough to tap (at least about 44 × 44 px) with space between them.
- Main action reachable with the thumb, for example a sticky "Buy" or "Book" button.
- No sideways scrolling. Text readable without zoom.
- Forms use the right keyboard (numbers for phone, email keyboard for email) and support autofill.
- Fast on a normal mobile network, not only on office Wi-Fi.

**How to check**
- Use the site on your own phone, on mobile data, with one hand. Try to complete a purchase.

---

## B. Findability

### 6. Speed and performance

*This was part of point 4 in the first list. It is now its own pillar, because speed affects UX and sales as much as SEO.*

**Why it matters.** Slow pages lose visitors before they see anything. Google uses speed as a ranking signal. And every second of waiting lowers sales.

**What good looks like.** Google measures three "Core Web Vitals" from real visitors (at the 75th percentile, so 3 out of 4 visits must be this good):

| Metric | What it measures in plain words | Good | Poor |
|---|---|---|---|
| **LCP** (Largest Contentful Paint) | How fast the main content appears | ≤ 2.5 s | > 4.0 s |
| **INP** (Interaction to Next Paint) | How fast the page reacts when you click or tap | ≤ 200 ms | > 500 ms |
| **CLS** (Cumulative Layout Shift) | How much the page jumps around while loading | ≤ 0.1 | > 0.25 |

Ways to get there:
- Light images (see pillar 4).
- Little JavaScript. Every tracking script, chat widget and slider costs speed. Keep only what earns its place.
- Pages built ahead of time or cached (static or server-rendered pages), served from a CDN (a network of servers close to the visitor).
- Fonts that load fast and do not hide text while loading.

**How to check**
- [PageSpeed Insights](https://pagespeed.web.dev) for real-user data and fixes.
- Google Search Console, "Core Web Vitals" report, for the whole site.

### 7. SEO (search engine optimization)

**Why it matters.** Search is still the biggest source of visitors who are actively looking for what we sell. Good SEO brings them for free, month after month.

**What good looks like**
- **Technical base**
  - Every page can be crawled and indexed (robots.txt and sitemap.xml set up correctly).
  - Clean, readable URLs (`/products/oak-table`, not `/p?id=123`).
  - One unique `<title>` and meta description per page, written to be clicked.
  - One H1 per page, then a logical H2/H3 structure.
  - HTTPS, mobile friendly, fast (pillars 5 and 6).
  - No broken links. Redirects when pages move.
  - Content visible in the HTML, not only after heavy JavaScript runs.
- **Structured data (schema.org).** Small hidden labels that tell machines "this is a product, this is its price, these are reviews, this is an FAQ, this is our company". It can unlock rich results (stars, prices) in Google, and it helps AI systems too.
- **Content**
  - One page per main topic or search intent (what the searcher really wants).
  - Written for people first. It must answer the question better than competing pages.
  - Shows experience and expertise: real examples, named authors, original photos and data. Google calls this E-E-A-T (Experience, Expertise, Authoritativeness, Trust).
- **Internal links** that connect related pages and show which pages matter most.
- **Authority.** Links and mentions from other trusted sites. These come from being useful and visible, not from buying links.
- **Local SEO** if we serve a region: a complete Google Business Profile, the same name, address and phone everywhere.
- **Multi-language SEO** if the site has more than one language or market:
  - One URL per language (for example `/en/...` and `/bg/...`), never the same URL that switches language silently.
  - `hreflang` tags (small labels that tell Google "this page also exists in Bulgarian, here"), plus an `x-default` for the main version.
  - Titles, descriptions, URLs and alt text translated too, not only the body text.
  - Local currency, units, date format, phone format and payment methods for each market.
  - Keyword research per language. People in different countries search with different words.

**Common mistakes**
- Thin pages written only to catch keywords.
- The same title on every page.
- Important text inside images or sliders.
- Changing URLs without redirects, which loses rankings.

**How to check**
- Google Search Console (free): indexing, queries, clicks, errors.
- A crawler tool (Screaming Frog, Ahrefs or Semrush site audit).

### 8. GEO (generative engine optimization)

**Why it matters.** More and more people ask AI assistants (ChatGPT, Google AI Overviews and AI Mode, Perplexity, Claude) instead of clicking through search results. GEO means making our content easy for these systems to find, understand and cite. In AI answers there is no "position 1". What counts is how often we are mentioned and cited.

**What good looks like**
- **Good SEO first.** Most of GEO is good SEO. Google has said there is no special trick to appear in AI Overviews beyond normal SEO best practice. AI systems mostly pull from pages that already rank and are trusted.
- **Let AI crawlers in.** Check robots.txt. Decide on purpose which AI bots may read the site (for example GPTBot, ClaudeBot, PerplexityBot, Google-Extended). Blocking them by accident means we cannot be cited.
- **Easy to quote.** Clear question-style headings ("How long does delivery take?") followed by a direct answer in the first 1 to 2 sentences, then the details.
- **Facts, numbers and sources.** Research (the 2024 GEO study from Princeton and partners) found that adding statistics, quotes and citations raised visibility in AI answers by up to about 40%.
- **Structured data** (see pillar 7) and clean HTML, so machines read prices, specs and FAQs correctly.
- **Clear entity information.** Consistent company name, description, founders, location and offer across our site, LinkedIn, directories and review sites. AI systems build a picture of a brand from many sources.
- **Be mentioned elsewhere.** Reviews, press, partner sites, forums, YouTube. AI answers often cite third-party sources, not only the brand's own site.
- **Keep content fresh.** Show "last updated" dates on key pages and keep facts current.

**About llms.txt.** This is a proposed file that gives AI tools a summary of the site. It is cheap to add, but 2026 data (Ahrefs, about 137,000 sites) shows about 97% of these files get no requests at all. Main AI companies do not confirm they use it. Treat it as optional, low priority. robots.txt is the file that matters.

**How to check**
- Ask the main AI assistants the questions our buyers ask. Are we mentioned? Are we cited? Is the information correct?
- AI visibility tools (for example Semrush, Ahrefs Brand Radar, Otterly) track mentions over time.
- In analytics, watch referral traffic from chatgpt.com, perplexity.ai and similar.

---

## C. Conversion

### 9. Sales path (conversion design)

**Why it matters.** Traffic without sales is a cost. The site must guide each visitor, step by step, from "what is this?" to "I want it" to "done". Conversion rate (the share of visitors who take the main action) is often the cheapest number to improve, because it raises the value of all traffic we already have.

**What good looks like**
- **Know the funnel (the steps people go through).** For example: landing page → product page → cart → checkout → thank you. Know how many people drop at each step.
- **One main CTA per page,** clearly visible on the first screen, repeated after key sections. A second, softer CTA for people not ready yet (for example "See how it works" or "Download the guide").
- **Landing page structure that sells:**
  1. Headline with the main value, plus the main CTA.
  2. Proof right away (logos, rating, number of customers).
  3. The problem, in the visitor's words.
  4. How we solve it, with benefits and visuals.
  5. Proof in depth (reviews, case studies, results).
  6. Objections answered (FAQ, guarantee, pricing).
  7. Final CTA.
- **Clear pricing** where possible. Hidden prices cause doubt.
- **Reduce risk.** Free trial, guarantee, easy returns, "cancel anytime". Say it near the button.
- **A short checkout.** Baymard Institute finds average cart abandonment is about 70%. Many reasons are fixable: forced account creation, extra costs shown late, long or confusing forms, too few payment options, slow delivery. Fixing checkout design alone can raise conversion by up to about 35% on large shops.
- **Guest checkout** and the payment methods people know in each market (for example iDEAL in the Netherlands, plus cards, PayPal, Apple Pay, Google Pay; cash on delivery is still common in some markets, such as Bulgaria).
- **Catch people who are not ready.** A newsletter, a free resource, or a "save for later", instead of losing them forever.
- **Follow-up.** Order confirmation, abandoned cart email, onboarding emails. The sale does not end on the site.

**Common mistakes**
- Many CTAs of equal weight, so nobody knows what to click.
- Shipping costs that appear only at the last step.
- A "Contact us" form as the only way to buy.
- Fake urgency ("only 2 left!" when it is not true). It is a dark pattern (a design trick that pushes people against their interest). It breaks trust and can break EU consumer law.

**How to check**
- Funnel reports in analytics: where do people drop?
- Test changes with an A/B test (show version A to half the visitors and version B to the other half, then compare).

### 10. Trust and credibility

**Why it matters.** People do not buy from sites they do not trust, especially from a brand they do not know yet. Trust is the bridge between interest and purchase.

**What good looks like**
- **Social proof.** Real reviews with names and photos, ratings from independent platforms (Trustpilot, Google), client logos, case studies with numbers.
- **Real people.** An About page with the founders and team, a story, a face.
- **Easy to reach.** Visible contact details, a real address, response times, maybe chat.
- **Professional details.** No typos, no broken links, a current copyright year, recent blog posts or news.
- **Security and payment signals.** HTTPS, known payment logos, clear terms, returns and privacy pages.
- **Honesty.** Clear prices, realistic claims, no fake reviews or fake timers.
- **Third-party proof.** Certifications, awards, press mentions, partner badges, only if real.

**How to check**
- Ask a stranger: "Would you enter your card details here? Why or why not?"

---

## D. Care

### 11. Accessibility

**Why it matters.** About 1 in 6 people live with a disability. Accessible sites work for them, and they also work better for everyone (older users, people on a phone in the sun, people with a broken arm). It also helps SEO, because search engines read the same structure. In the EU it is now a legal matter: the **European Accessibility Act (EAA)** applies to e-commerce and many consumer services since **28 June 2025**. In the Netherlands, the ACM (the consumer and market authority) enforces it. Very small businesses (fewer than 10 people and under €2 million turnover) offering services are exempt, but it is still best practice.

**What good looks like.** Meet **WCAG 2.2 level AA**, the common practical standard. In plain words:
- Everything works with a keyboard only.
- Text has enough contrast (see pillar 1).
- Images have alt text. Videos have captions.
- Forms have labels and clear error messages.
- Headings and page structure are real HTML headings, not just big bold text.
- The visitor can zoom to 200% and nothing breaks.
- Focus is visible (you can see where you are when you press Tab).
- Motion can be reduced or paused (see pillar 1).
- An accessibility statement page that explains our level and how to report problems.

**Common mistakes**
- "Accessibility overlay" widgets that promise one-click compliance. They do not fix the real code and are widely criticised by disabled users.
- Icon-only buttons with no label.

**How to check**
- Free tools: Lighthouse (in Chrome), axe DevTools, WAVE.
- Try the site with only the keyboard, and with a screen reader (VoiceOver on Mac/iPhone, NVDA on Windows).

### 12. Privacy, legal and security

**Why it matters.** A data leak, a hacked site or a GDPR fine can cost more than the whole website did. And visitors notice how we treat their data.

**What good looks like**
- **GDPR (the EU privacy law).** Privacy policy in plain words. Only collect data we need.
- **Honest cookie consent.** "Reject" as easy as "Accept". No tracking before consent. Dutch and EU regulators actively fine sites for misleading cookie banners.
- **Required pages.** Terms and conditions, returns policy (for shops), company details (KvK number, VAT number in NL), accessibility statement.
- **Security basics.** HTTPS everywhere, software and plugins kept up to date, strong admin passwords with two-factor login, spam protection on forms, regular backups.
- **Reliability.** Uptime monitoring, so we know when the site is down before customers tell us.

### 13. Measure and improve

**Why it matters.** A website is never finished. Without data, we only have opinions. With data, we know what to fix next. The best sites improve a little every month.

**What good looks like**
- **Clear goals and KPIs (key numbers we track).** For example: conversion rate, leads per month, revenue per visitor, cost per acquisition.
- **Analytics set up correctly** and privacy-friendly (for example GA4 with consent mode, or Plausible or Fathom, which need no cookie banner in many cases).
- **Events tracked** for what matters: CTA clicks, form starts and completions, add to cart, purchase.
- **Qualitative insight.** Heatmaps, session recordings, short on-site surveys ("What almost stopped you from buying?"), and support questions.
- **A test rhythm.** Form an idea, test it, keep what wins. One change at a time.
- **Content ownership.** Someone owns each important page and reviews it at least every 6 to 12 months. The team can update texts and images without a developer (a good CMS: content management system).

---

## How it fits together

The pillars depend on each other. A short map:

- The **Foundation** feeds **Copywriting**, **Images** and the **Sales path**. Same message everywhere.
- **Copywriting** and **structure** feed **SEO** and **GEO**. Machines read what people read.
- **Images** affect **Speed**. **Speed** affects **UX**, **SEO** and **Sales**.
- **Accessibility** improves **UX** and **SEO** at the same time.
- **Trust** sits on top of all of them. A beautiful, fast site with fake-feeling claims still does not sell.
- **Measure and improve** tells us which pillar to work on next.

---

## When to break the rules on purpose

The rules in this guide are **defaults**. They work for most sites, most of the time. But a good team sometimes breaks a rule on purpose, because the brand, the audience or the goal needs it. We call this a **deliberate drift**.

A drift is good when it is a choice. It is bad when it is an accident or a habit. The difference: a good drift has a reason, a clear cost, and a plan to pay that cost.

### The drift test

Before we break a rule, answer these 5 questions. If any answer is "no" or "not sure", follow the default.

1. **Do we know the rule** we are breaking, and why the rule exists?
2. **Does the reason come from the Foundation** (audience, brand, goal)? "It looks cool" is not a reason. "Our luxury buyers expect calm and space" is.
3. **Is it limited** to the pages where it pays? (Brand story pages, yes. Checkout, almost never.)
4. **Do we pay the cost elsewhere?** For example, less text on the page means we need stronger SEO in other places.
5. **Will we measure it,** and go back to the default if the numbers drop?

Then **write it down** in a short decision note: what rule, why, where, and what we measure. Otherwise the next designer or developer will "fix" it, or copy it to places where it does not belong.

### Common deliberate drifts, by pillar

| Pillar | Default rule | Deliberate drift | When it makes sense | The cost, and how to pay it |
|---|---|---|---|---|
| **1. UI** | Clean, calm, standard layout | Bold, strange or "brutalist" design, unusual fonts, broken grids | Creative agencies, artists, fashion, music, campaigns where being memorable is the goal | Harder to read and scan. Keep body text, buttons and forms standard. Drift only in headlines and visuals. |
| **1. UI** | Light, short motion (150 to 500 ms) | Rich motion: scroll storytelling, 3D, long transitions | Product launches, games, entertainment, portfolios, premium tech | Slower and can make some users feel sick. Use only on story pages. Always respect "reduce motion". Never animate the checkout. |
| **1. UI** | Strong contrast everywhere | Soft, low-contrast, lots of empty space | Luxury and high-end brands, where calm and space signal quality | Readability. Body text and buttons must still meet 4.5:1. Use the soft look for backgrounds, images and decoration only. |
| **2. UX** | Familiar patterns, obvious menu | Unusual navigation that invites exploring | Portfolios, art projects, short-lived campaign sites where the experience is the product | Some visitors get lost. Always keep a simple way out: a visible menu button and a way to reach contact. |
| **2. UX** | Remove friction, short forms | **Add friction on purpose:** longer form, application, waiting list | High-price B2B, premium coaching, exclusive products. We want fewer but better leads. | Fewer leads in total. Measure lead *quality* (deals closed), not only lead count. The waiting list must be real. |
| **3. Copy** | Short and scannable | **Long sales page** | Expensive, complex or new products, where buyers need many answers before they decide | Some people will not read it all. Use clear headings, a summary at the top, and CTAs between sections. |
| **3. Copy** | Plain words, no jargon | **Expert language** | Audiences of experts (developers, doctors, engineers). For them, their jargon *is* plain language. | Newcomers do not understand. Make sure the buyer is the expert. If a manager signs the deal, add a plain summary for them. |
| **3. Copy** | Clear headline that states the value | Teaser or mystery headline | Product launches and "coming soon" pages, to create curiosity | Bad for SEO and for first-time visitors. Use for a short time only, and explain the value just below. |
| **3. Copy** | Professional, neutral tone | Humor, irony, very casual voice | Youth brands, consumer brands with a strong personality | Can feel wrong on serious topics. Keep error messages, legal text and checkout clear and calm. |
| **4. Images** | Show the product clearly | Abstract, artistic, or no product at all | Luxury (sell the feeling), services (show the people or the result, not a "product") | Visitors may not understand what we sell. The text must do that job. |
| **4. Images** | Real photos over stock or AI | AI-generated images | Illustrations, concepts, things that cannot be photographed, early-stage brands with no photo budget | Trust risk if it looks fake or pretends to be real. Never use AI images for real products, real customers or real results. Use them for illustration only. |
| **5. Mobile** | Design for mobile first | Design for desktop first | B2B tools, dashboards and software where analytics show most use is on desktop | Mobile visitors get a weaker experience. The marketing pages must still work well on mobile, because buyers often find us on the phone. |
| **6. Speed** | Light and fast pages | Heavy pages: 3D product viewers, video, configurators | When the experience sells the product (furniture, cars, fashion, premium tech) | Slower loading. Keep it to specific pages. Show content first, then load the heavy part. Keep landing and checkout pages light. |
| **7. SEO** | Every page indexed and optimized | Pages hidden from Google on purpose (`noindex`) | Thank-you pages, private client pages, gated downloads, paid-ad landing pages that copy other pages | None, if done on purpose. The risk is to hide an important page by mistake. Check it in Search Console. |
| **7. SEO** | Lots of useful text | Very little text, brand-led design | Luxury, art and design brands where minimal text is part of the image | Less search traffic. Win traffic from other channels (social, press, ads). Add a text-rich journal or FAQ section somewhere on the site. |
| **8. GEO** | Let AI crawlers in | **Block AI crawlers** in robots.txt | Publishers, paid courses, own research or data. The content *is* the product, and we do not want AI to give it away for free. | We will rarely be cited in AI answers. Middle option: some companies run separate bots for training and for live search (OpenAI has GPTBot for training and OAI-SearchBot for search). Block the training bot, allow the search bot. |
| **9. Sales** | One main CTA per page | Two equal CTAs | When there are two clear audiences with different goals: "For buyers / For sellers", "For job seekers / For employers" | Some confusion. Make the split clear at the top, then give each path one main CTA. |
| **9. Sales** | Show the price | "Contact us for a price" | Custom B2B work, enterprise software, luxury "price on request", where price truly depends on the project | Many people leave. Show a "from €X" price or a range, or explain what the price depends on. |
| **9. Sales** | CTA on every page | No hard sales push | Blog posts, guides, educational content, where trust comes first | Fewer direct sales. Use a soft CTA (newsletter, free guide) to stay in touch. |
| **10. Trust** | Named reviews, real faces | Anonymous reviews, no team photos | Clients under NDA (a secrecy contract), health, legal, finance, or people who need privacy | Less trust. Use other proof: numbers ("120 companies"), anonymised case studies, certificates, independent ratings. |
| **13. Measure** | A/B test changes | No A/B tests | Small sites with little traffic. A test needs many visitors to give a clear answer, and can take months on a small site. | Decisions based on less data. Use user tests (5 people) and simple before/after numbers instead. |

### Rules we never break

Some rules are not style. They are about law, honesty and safety. **No drift here, ever:**

- **Honesty.** No fake reviews, fake timers, fake "only 2 left", hidden costs, or tricks that push people against their interest. This is also EU consumer law.
- **Core accessibility.** Keyboard works, body text and buttons have enough contrast, images have alt text, forms have labels, "reduce motion" is respected. Legal under the EAA, and the right thing to do.
- **Privacy.** No tracking before consent. "Reject" as easy as "Accept".
- **Security.** HTTPS, updates, backups, safe payments.
- **A clear checkout.** The final steps to pay are always simple, fast, standard and honest. Creativity stops at the cart.

**In short:** be creative in how the site *looks and feels*. Be strict in how it *treats people*.

---

## Scorecard

Use this to review any website (ours or a client's). Score each pillar:
**0 = missing or broken · 1 = present but weak · 2 = good.**

**Deliberate drifts:** if a pillar breaks a default rule *on purpose* and passes the drift test (see "When to break the rules on purpose"), do not take points off. Score it on how well the drift works, and mark it with **D**. A drift that breaks a "never break" rule always scores 0.

| # | Pillar | Quick test | Score |
|---|---|---|---|
| 0 | Foundation | Can a stranger say what we do, for whom, in 5 seconds? | |
| 1 | UI | Consistent, readable, one clear action color, calm motion? | |
| 2 | UX | Can a new user finish the main task without help? | |
| 3 | Copywriting | Benefit headline, plain words, clear CTA, objections answered? | |
| 4 | Images | Do images tell the value story, and are they light? | |
| 5 | Mobile | Can you buy with one thumb on mobile data? | |
| 6 | Speed | All three Core Web Vitals "good"? | |
| 7 | SEO | Indexed, unique titles, structured data, useful content, hreflang if multi-language? | |
| 8 | GEO | AI crawlers allowed, are we cited by AI assistants? | |
| 9 | Sales path | One main CTA per page, short checkout, clear prices? | |
| 10 | Trust | Real reviews, real people, easy contact? | |
| 11 | Accessibility | Keyboard works, contrast OK, WCAG 2.2 AA tools pass? | |
| 12 | Privacy, legal, security | Honest cookie banner, required pages, HTTPS, backups? | |
| 13 | Measure | Goals defined and tracked, regular improvements? | |
| | **Total** | **out of 28** | |

**Rough reading:** 24 to 28 = strong. 16 to 23 = solid base, clear gaps. Below 16 = fix the foundation and the biggest gaps first.

**Where to start when everything needs work:** Foundation → Copywriting → Sales path → Speed → the rest. The message and the path to buy have the most impact on sales.

---

## What was added and why

The first list had 6 strong points. They cover look, flow, words, findability, images and sales. This guide keeps them all and adds the following:

| Added | Why |
|---|---|
| **0. Foundation** | The first list mentions value proposition in three places (copy, images, sales). That shows it is the base of everything, so it now stands first, on its own. |
| **5. Mobile first** | Most visitors are on phones. It deserves its own check. |
| **6. Speed** (split from SEO) | Speed is not only for bots. It drives UX and sales too. |
| **10. Trust** | Often the real reason people do not buy, even when everything else is good. |
| **11. Accessibility** | Better for all users, helps SEO, and is now law for EU e-commerce (EAA, since June 2025). |
| **12. Privacy, legal, security** | Risk protection. Cookie banners and GDPR are actively enforced in the EU. |
| **13. Measure and improve** | Without data we cannot know which pillar to fix next. |
| **Deliberate drifts** | The rules are defaults, not laws. Some brands and goals need to break them on purpose. The section gives a test for when a drift is OK, common cases per pillar, and the rules we never break. |

One small correction to the first list: point 4 mixed "SEO and GEO" with "speed". They are related, but speed is now separate. Also, GEO is mostly good SEO plus a few extras. It is not a separate world.

---

## Bottom line

A good website is a clear promise to the right people, made easy to read, easy to find, easy to trust and easy to buy, and then improved with real data every month. Break style rules only on purpose, never the rules about honesty, law and safety.

---

## Sources

- web.dev: [How the Core Web Vitals thresholds were defined](https://web.dev/articles/defining-core-web-vitals-thresholds)
- web.dev: [Accessibility: animation and motion](https://web.dev/learn/accessibility/motion?hl=en-us)
- Primer (GitHub design system): [Motion and animation](https://primer.style/accessibility/design-guidance/motion-and-animation)
- Smashing Magazine: [Creating Accessible UI Animations](https://smashingmagazine.com/2023/11/creating-accessible-ui-animations)
- Toyota Design System: [Animations](https://dx-playbook.toyota-europe.com/cds/foundations/animations/)
- Baymard Institute: [Checkout usability research](https://baymard.com/research/checkout-usability) and [benchmark](https://baymard.com/checkout-usability/benchmark)
- Search Engine Land: [Mastering generative engine optimization in 2026](https://searchengineland.com/mastering-generative-engine-optimization-in-2026-full-guide-469142)
- Backlinko: [Generative engine optimization (GEO)](https://backlinko.com/generative-engine-optimization-geo)
- Ahrefs: [llms.txt study of 137K sites](https://ahrefs.com/blog/llmstxt-study/)
- PPC Land: [llms.txt adoption rises but 97% get zero AI requests](https://ppc.land/llms-txt-adoption-rises-8-8x-but-97-of-files-get-zero-ai-requests/)
- ACM (Netherlands): [Accessibility of e-commerce services](https://www.acm.nl/en/accessibility/accessibility-e-commerce-services-and-electronic-communications-services)
- Bird & Bird: [Guide to the European Accessibility Act for online retailers](https://www.twobirds.com/en/insights/2025/a-guide-to-navigating-the-european-accessibility-act-for-online-retailers-service-providers-and-plat)
- Level Access: [European Accessibility Act](https://www.levelaccess.com/compliance-overview/european-accessibility-act/)

*Notes on source quality:* Core Web Vitals numbers come from Google's official docs. GEO and llms.txt figures come from SEO vendors and are useful but not independently verified. The "up to 40%" GEO figure comes from the 2024 Princeton/Georgia Tech/IIT Delhi paper, quoted via secondary sources. The status of the newest EU accessibility standard (EN 301 549 based on WCAG 2.2) was still being finalised in late 2026; check the EU Official Journal before quoting it in a client contract.
