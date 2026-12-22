#!/usr/bin/env python3
"""Real-browser checks for a live URL with Playwright (Python). No MCP or plugin needed.

Usage:
  python browser_check.py <url> --out <folder> [--wait 3000] [--no-full]

Needs: pip install playwright  +  python -m playwright install chromium
(If Playwright is missing it prints PLAYWRIGHT_MISSING and exits 2.)

Desktop (1366x900) and mobile (390x844, touch) runs. Prints and saves (browser-check.json):
  - screenshots: desktop first screen + full page, mobile first screen + full page
  - rendered facts: title, html lang, H1 texts, visible text length, images without alt,
    images served much larger than shown
  - computed colors of real text (body, p, headings, links, buttons) with WCAG contrast
  - lab speed (one load, this machine's network): TTFB, LCP, CLS, load time,
    request count, transfer size, JS size, third-party domains
  - tracking before consent: known analytics/ad requests fired on first load with no clicks
  - console errors
  - mobile: horizontal overflow, tap targets smaller than 44x44 px
  - keyboard: first 12 Tab stops and whether each shows a visible focus style
  - motion: running animations with normal vs reduced-motion setting
Lab numbers are one simulated load. Real-user Core Web Vitals come from psi.py.
Reads public pages only; never clicks submit buttons or types into forms.
"""
import argparse
import json
import os
import sys
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from contrast import parse_color, ratio  # noqa: E402

TRACKERS = {
    "googletagmanager.com": "Google Tag Manager", "google-analytics.com": "Google Analytics",
    "analytics.google.com": "Google Analytics", "doubleclick.net": "Google Ads", "googleadservices.com": "Google Ads",
    "connect.facebook.net": "Meta Pixel", "facebook.com/tr": "Meta Pixel", "clarity.ms": "Microsoft Clarity",
    "hotjar.com": "Hotjar", "plausible.io": "Plausible (cookieless)", "usefathom.com": "Fathom (cookieless)",
    "posthog.com": "PostHog", "segment.com": "Segment", "tiktok.com": "TikTok Pixel", "linkedin.com/px": "LinkedIn",
    "snap.licdn.com": "LinkedIn", "va.vercel-scripts.com": "Vercel Analytics", "vitals.vercel-insights.com": "Vercel Speed Insights",
}

PERF_INIT = """
window.__lcp = 0; window.__cls = 0;
try {
  new PerformanceObserver(l => { for (const e of l.getEntries()) window.__lcp = e.startTime; })
    .observe({type: 'largest-contentful-paint', buffered: true});
  new PerformanceObserver(l => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; })
    .observe({type: 'layout-shift', buffered: true});
} catch (e) {}
"""

FACTS_JS = """
() => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
  const bgOf = el => { let e = el; while (e) { const c = getComputedStyle(e).backgroundColor;
      if (c && c !== 'transparent' && !/rgba\\(.*,\\s*0\\)$/.test(c)) return {color: c, img: getComputedStyle(e).backgroundImage !== 'none'};
      if (getComputedStyle(e).backgroundImage !== 'none') return {color: null, img: true};
      e = e.parentElement; } return {color: 'rgb(255, 255, 255)', img: false}; };
  const sample = (sel, n) => [...document.querySelectorAll(sel)].filter(vis)
    .filter(el => (el.innerText || '').trim().length > 2).slice(0, n).map(el => {
      const s = getComputedStyle(el); const b = bgOf(el);
      return {sel, text: el.innerText.trim().slice(0, 50), color: s.color, bg: b.color, overImage: b.img,
              size: s.fontSize, weight: s.fontWeight}; });
  const imgs = [...document.images];
  return {
    title: document.title, lang: document.documentElement.lang,
    h1: [...document.querySelectorAll('h1')].map(h => h.innerText.trim().slice(0, 120)),
    textLength: (document.body.innerText || '').length,
    images: imgs.length,
    imagesNoAlt: imgs.filter(i => !i.hasAttribute('alt')).map(i => i.currentSrc || i.src).slice(0, 10),
    // 2.5x the displayed size (after screen density) means the browser downloads far more pixels than it shows
    imagesOversized: imgs.filter(i => i.naturalWidth && i.clientWidth && i.naturalWidth > 2.5 * i.clientWidth * devicePixelRatio)
      .map(i => ({src: (i.currentSrc || i.src).slice(0, 120), natural: i.naturalWidth, shown: i.clientWidth})).slice(0, 10),
    colors: [].concat(sample('p', 6), sample('h1,h2,h3', 5), sample('a', 5), sample('button, [role=button], a[class*=btn], a[class*=Button]', 5), sample('li, span', 4)),
    fonts: [...new Set([...document.querySelectorAll('body, h1, h2, p, button')].map(e => getComputedStyle(e).fontFamily.split(',')[0].trim()))],
  };
}
"""

MOBILE_JS = """
() => {
  const small = [...document.querySelectorAll('a, button, [role=button], input, select, textarea')]
    .filter(el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && (r.width < 44 || r.height < 44)
      && getComputedStyle(el).visibility !== 'hidden'; });
  return {
    overflowX: document.documentElement.scrollWidth > window.innerWidth + 2,
    scrollWidth: document.documentElement.scrollWidth, viewport: window.innerWidth,
    smallTapTargets: small.length,
    smallExamples: small.slice(0, 6).map(el => ({tag: el.tagName.toLowerCase(), text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 30),
      w: Math.round(el.getBoundingClientRect().width), h: Math.round(el.getBoundingClientRect().height)})),
  };
}
"""

FOCUS_JS = """
() => { const el = document.activeElement; if (!el || el === document.body) return null;
  const s = getComputedStyle(el); const r = el.getBoundingClientRect();
  const ring = (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || (s.boxShadow && s.boxShadow !== 'none');
  return {tag: el.tagName.toLowerCase(), text: (el.innerText || el.getAttribute('aria-label') || el.getAttribute('href') || '').trim().slice(0, 40),
          visibleFocus: ring, onScreen: r.width > 0 && r.height > 0}; }
"""

PERF_JS = """
() => { const n = performance.getEntriesByType('navigation')[0] || {};
  const res = performance.getEntriesByType('resource');
  const js = res.filter(r => r.initiatorType === 'script' || /\\.m?js(\\?|$)/.test(r.name));
  return {ttfb: Math.round(n.responseStart || 0), domContentLoaded: Math.round(n.domContentLoadedEventEnd || 0),
          load: Math.round(n.loadEventEnd || 0), lcp: Math.round(window.__lcp || 0), cls: +(window.__cls || 0).toFixed(3),
          requests: res.length + 1,
          transferKB: Math.round((res.reduce((a, r) => a + (r.transferSize || 0), 0) + (n.transferSize || 0)) / 1024),
          jsKB: Math.round(js.reduce((a, r) => a + (r.transferSize || r.encodedBodySize || 0), 0) / 1024)}; }
"""


def contrast_rows(colors):
    rows = []
    for c in colors:
        if not c.get("bg"):
            rows.append({**c, "ratio": None, "note": "text over image: check the screenshot"})
            continue
        try:
            bg = parse_color(c["bg"])
            fg = parse_color(c["color"], bg)
            r = round(ratio(fg, bg), 2)
        except ValueError:
            continue
        size = float(c["size"].replace("px", "") or 0)
        large = size >= 24 or (size >= 18.66 and int(c["weight"] or 400) >= 700)
        need = 3.0 if large else 4.5
        rows.append({**c, "ratio": r, "need": need, "pass": r >= need})
    return rows


def run(url, out, wait, full):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("PLAYWRIGHT_MISSING: pip install playwright && python -m playwright install chromium")
        sys.exit(2)
    os.makedirs(out, exist_ok=True)
    host = urlparse(url).netloc
    result = {"url": url}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, opts in [("desktop", {"viewport": {"width": 1366, "height": 900}}),
                           ("mobile", {"viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True,
                                       "device_scale_factor": 2})]:
            ctx = browser.new_context(**opts, locale="en-US")
            page = ctx.new_page()
            page.add_init_script(PERF_INIT)
            reqs, errors = [], []
            page.on("request", lambda r: reqs.append(r.url))
            page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)[:200]))
            resp = page.goto(url, wait_until="load", timeout=60000)
            try:
                page.wait_for_load_state("networkidle", timeout=15000)
            except Exception:
                pass
            page.wait_for_timeout(wait)
            r = {"status": resp.status if resp else None, "finalUrl": page.url}
            r["perf"] = page.evaluate(PERF_JS)
            third = sorted({urlparse(u).netloc for u in reqs if urlparse(u).netloc and not urlparse(u).netloc.endswith(host.replace("www.", ""))})
            r["thirdPartyDomains"] = third
            r["trackingBeforeConsent"] = sorted({label for u in reqs for k, label in TRACKERS.items() if k in u})
            r["consoleErrors"] = errors[:10]
            page.screenshot(path=os.path.join(out, f"{name}-first-screen.png"))
            if full:
                page.screenshot(path=os.path.join(out, f"{name}-full.png"), full_page=True)
            if name == "desktop":
                facts = page.evaluate(FACTS_JS)
                facts["contrast"] = contrast_rows(facts.pop("colors"))
                r["facts"] = facts
                page.evaluate("window.scrollTo(0, 0)")
                stops = []
                for _ in range(12):
                    page.keyboard.press("Tab")
                    f = page.evaluate(FOCUS_JS)
                    if f:
                        stops.append(f)
                r["keyboard"] = stops
                r["animationsNormal"] = page.evaluate("document.getAnimations().length")
            else:
                r["mobile"] = page.evaluate(MOBILE_JS)
            result[name] = r
            ctx.close()
        ctx = browser.new_context(viewport={"width": 1366, "height": 900}, reduced_motion="reduce")
        page = ctx.new_page()
        page.goto(url, wait_until="load", timeout=60000)
        page.wait_for_timeout(wait)
        result["animationsReducedMotion"] = page.evaluate("document.getAnimations().length")
        ctx.close()
        browser.close()

    with open(os.path.join(out, "browser-check.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    print_summary(result, out)


def print_summary(r, out):
    d, m = r["desktop"], r["mobile"]
    f = d["facts"]
    print(f"== {r['url']} -> {d['finalUrl']} (status {d['status']})")
    print(f"Rendered: title '{f['title'][:90]}', lang {f['lang']}, H1 {len(f['h1'])}: {f['h1'][:3]}")
    print(f"  visible text {f['textLength']} chars, images {f['images']}, without alt {len(f['imagesNoAlt'])}, "
          f"oversized {len(f['imagesOversized'])}, fonts {f['fonts']}")
    print("Contrast of real text (computed styles):")
    for c in f["contrast"][:16]:
        if c.get("ratio") is None:
            print(f"  ?      {c['sel']:<10} '{c['text'][:35]}' {c['note']}")
        else:
            print(f"  {c['ratio']:>5}:1 {'PASS' if c['pass'] else 'FAIL'} (need {c['need']}) {c['sel']:<10} "
                  f"'{c['text'][:35]}' {c['color']} on {c['bg']}{' [bg image]' if c['overImage'] else ''}")
    for name, x in (("Desktop", d), ("Mobile", m)):
        p = x["perf"]
        print(f"{name} lab speed (one load, local network): TTFB {p['ttfb']} ms, LCP {p['lcp']} ms, CLS {p['cls']}, "
              f"load {p['load']} ms, {p['requests']} requests, {p['transferKB']} KB, JS {p['jsKB']} KB")
    print(f"Third-party domains: {d['thirdPartyDomains']}")
    print(f"Tracking that loads before any consent click: {d['trackingBeforeConsent'] or 'none detected'}")
    print(f"Console errors: {len(d['consoleErrors'])} {d['consoleErrors'][:3]}")
    mm = m["mobile"]
    print(f"Mobile: sideways scroll {'YES' if mm['overflowX'] else 'no'} (page {mm['scrollWidth']}px / screen {mm['viewport']}px), "
          f"tap targets under 44px: {mm['smallTapTargets']} e.g. {mm['smallExamples'][:3]}")
    k = d["keyboard"]
    print(f"Keyboard: {len(k)} Tab stops reached, {sum(1 for s in k if not s['visibleFocus'])} without a visible focus style")
    for s in k[:6]:
        print(f"  {s['tag']} '{s['text']}' focus {'visible' if s['visibleFocus'] else 'NOT visible'}")
    print(f"Animations running: normal {d['animationsNormal']}, with reduced-motion {r['animationsReducedMotion']}")
    print(f"Saved: screenshots + browser-check.json in {out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--out", required=True, help="folder for screenshots and JSON (use a temp folder, not the audited repo)")
    ap.add_argument("--wait", type=int, default=3000, help="extra ms to wait after load")
    ap.add_argument("--no-full", action="store_true", help="skip full-page screenshots")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    run(a.url, a.out, a.wait, not a.no_full)


if __name__ == "__main__":
    main()
