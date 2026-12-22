# Scoring sheet

The short version of the guide's scoring rules, plus the rules that make scores consistent between runs. Read this every audit. Open `guide.md` for the full "what good looks like" of a pillar when you score it.

## Scale

- **0** missing or broken · **1** present but weak · **2** good · **–** not checked (counts as 0 in the total).
- **D** deliberate drift that passes the drift test (no points off; score how well the drift works).
- Total out of 28. 24–28 strong · 16–23 solid base, clear gaps · under 16 fix the foundation and the biggest gaps first.

## Pillars and quick tests

| # | Pillar | Quick test |
|---|---|---|
| 0 | Foundation | Can a stranger say what we do, for whom, in 5 seconds? |
| 1 | UI | Consistent, readable, one clear action color, calm motion? |
| 2 | UX | Can a new user finish the main task without help? |
| 3 | Copywriting | Benefit headline, plain words, clear CTA, objections answered, every language natural? |
| 4 | Images | Do images tell the value story, and are they light? |
| 5 | Mobile | Can you buy with one thumb on mobile data? |
| 6 | Speed | All three Core Web Vitals "good" (LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1)? |
| 7 | SEO | Indexed, content in the server HTML, unique titles, structured data, hreflang if multi-language? |
| 8 | GEO | AI crawlers allowed, content readable without JavaScript, facts and entity data, cited by AI? |
| 9 | Sales path | One main CTA per page, short path, clear prices, risk reducers? |
| 10 | Trust | Real reviews, real people, easy contact, honest claims? |
| 11 | Accessibility | Keyboard works, contrast OK, alt text, labels, WCAG 2.2 AA tools pass? |
| 12 | Privacy, legal, security | Honest consent, required pages, HTTPS, headers, no exposed secrets or open endpoints? |
| 13 | Measure | Goals defined and tracked, regular improvements? |

## Drift test (all 5 must be "yes")

1. Do they know the rule they break, and why it exists?
2. Does the reason come from the Foundation (audience, brand, goal)? "Looks cool" is not a reason.
3. Is it limited to the pages where it pays (never the checkout)?
4. Is the cost paid elsewhere?
5. Is it measured, with a way back?

From code, brand docs can answer these. **From outside (live mode only),** a drift can pass only if the site itself makes the choice clear and consistent (for example a luxury site that is calm everywhere, with readable body text). Otherwise score it as a normal flaw.

## "Never break" rules

Honesty (no fake reviews, fake urgency, hidden costs, claims the brand cannot back up) · core accessibility (keyboard, body-text and button contrast, alt text, labels, reduced motion) · privacy (no tracking before consent, "Reject" as easy as "Accept") · security (HTTPS, no exposed secrets, no open endpoints anyone can abuse) · a clear checkout.

**When a breach makes the pillar 0:**
- The breach is **clear and on a key part** of the site. Examples: main body text below 4.5:1, a key task (see prices, buy, contact) cannot be done with the keyboard, tracking fires before consent, a claim the brand's own docs forbid, a secret file tracked in git, a form endpoint that lets anyone choose the email recipient.
- **And** the evidence is **Checked**, or two independent signals agree.

**When it is not 0:**
- Isolated or minor (one icon button without a focus ring, one decorative low-contrast label) → score at most 1 and name it.
- Likely but not confirmed (depends on a console setting you cannot see) → score at most 1, label it **"Likely breach: confirm"**, say exactly what a human must check, and still put it in the top fixes.

## Partial data

- **Speed:** real-user field data (psi.py) → 0/1/2 by the thresholds. No field data but a Lighthouse mobile Performance score → 2 only if ≥ 90. Only `browser_check.py` lab numbers or code risk signals → **max 1, Partly checked**. Nothing at all → –.
- **UI, Images, Mobile:** without any screenshot → max 1, Partly checked. One screenshot of one page → may score 2 only if the code or other pages support it.
- **Measure:** analytics cannot be seen from outside if it loads late; "none detected" from outside → max 1 unless the code confirms there is none.
- In general: a 2 needs direct evidence. Do not give 2 on judgement alone.

## One problem, one place

A single root cause (for example "content only appears after JavaScript") is **scored down in at most 2 pillars**: the ones where it is the main issue (here SEO and GEO). Mention it in other pillars it touches, without taking points off again. This keeps one big problem from looking like five.

## Code and live differ

Score **the code you read** (the branch is what ships next). Use live checks for things that do not depend on the branch (hosting headers, real-user speed, robots.txt as served) or that you confirmed are the same in both. List the differences you noticed in the report header.

## Fair in both directions

Name real strengths. Do not inflate to be kind or deflate to look strict. The founder spends time and money based on these scores.
