#!/usr/bin/env python3
"""Google PageSpeed Insights for a live URL (free API, no key needed at low volume).

Usage:
  python psi.py <url> [--strategy mobile|desktop|both] [--json out.json]

Prints:
  - Field data (real Chrome users, CrUX, 75th percentile) for the page and the whole origin:
    LCP, INP, CLS, plus the overall Core Web Vitals verdict. Small sites often have none.
  - Lab data (one Lighthouse run): Performance, Accessibility, Best Practices, SEO scores,
    LCP / CLS / TBT, and the top failed audits.
Set PSI_API_KEY in the environment to use a key if the free quota runs out.
Standard library only.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
CATS = ["performance", "accessibility", "best-practices", "seo"]
FIELD = {
    "LARGEST_CONTENTFUL_PAINT_MS": ("LCP", lambda v: f"{v / 1000:.1f} s", 2500, 4000),
    "INTERACTION_TO_NEXT_PAINT": ("INP", lambda v: f"{v} ms", 200, 500),
    "CUMULATIVE_LAYOUT_SHIFT_SCORE": ("CLS", lambda v: f"{v / 100:.2f}", 10, 25),
}


def fetch(url, strategy):
    q = [("url", url), ("strategy", strategy)] + [("category", c) for c in CATS]
    key = os.environ.get("PSI_API_KEY")
    if key:
        q.append(("key", key))
    req = urllib.request.Request(API + "?" + urllib.parse.urlencode(q), headers={"User-Agent": "website-audit-skill"})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=150) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            if attempt == 0 and e.code in (500, 503):
                time.sleep(5)
                continue
            if e.code == 429:
                raise SystemExit(
                    "PSI_QUOTA: Google PageSpeed refused the request (daily quota used up).\n"
                    + ("The key in PSI_API_KEY is over its quota." if key else
                       "Without a key, all users share one small daily quota. Fix: create a free API key\n"
                       "(Google Cloud console -> enable 'PageSpeed Insights API' -> Credentials -> API key)\n"
                       "and set it as the environment variable PSI_API_KEY.")
                    + "\nFallback: run https://pagespeed.web.dev in a browser, or mark Speed as 'Partly checked'.")
            raise SystemExit(f"PSI error {e.code}: {body}")
        except urllib.error.URLError as e:
            raise SystemExit(f"PSI network error: {e.reason}")


def rate(v, good, poor):
    return "good" if v <= good else ("needs improvement" if v <= poor else "poor")


def field_block(name, data):
    if not data or not data.get("metrics"):
        print(f"  {name}: no real-user data (not enough Chrome traffic)")
        return
    print(f"  {name}: overall {data.get('overall_category', '?')}")
    for k, (label, fmt, good, poor) in FIELD.items():
        m = data["metrics"].get(k)
        if m and "percentile" in m:
            v = m["percentile"]
            print(f"    {label}: {fmt(v)} ({rate(v, good, poor)})")


def show(url, strategy, d):
    print(f"\n=== {strategy.upper()} · {url} ===")
    print("Field data (real users, 75th percentile):")
    field_block("This page", d.get("loadingExperience"))
    field_block("Whole site", d.get("originLoadingExperience"))
    lh = d.get("lighthouseResult", {})
    cats = lh.get("categories", {})
    print("Lab data (one Lighthouse run, simulated):")
    print("  Scores: " + "  ".join(
        f"{c}: {round(cats[c]['score'] * 100) if cats.get(c, {}).get('score') is not None else '?'}" for c in CATS))
    au = lh.get("audits", {})
    for k in ["largest-contentful-paint", "cumulative-layout-shift", "total-blocking-time", "speed-index"]:
        if k in au:
            print(f"  {au[k].get('title')}: {au[k].get('displayValue', '?')}")
    failed = []
    for cid, cat in cats.items():
        for ref in cat.get("auditRefs", []):
            a = au.get(ref["id"], {})
            s = a.get("score")
            if s is not None and s < 0.9 and a.get("scoreDisplayMode") in ("binary", "numeric", "metricSavings"):
                failed.append((ref.get("weight", 0), cid, a.get("title", ref["id"]), a.get("displayValue", "")))
    failed.sort(key=lambda x: -x[0])
    if failed:
        print("  Top failed audits:")
        for w, cid, title, dv in failed[:12]:
            print(f"    [{cid}] {title}" + (f" ({dv})" if dv else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--strategy", default="both", choices=["mobile", "desktop", "both"])
    ap.add_argument("--json", help="save raw API responses here")
    a = ap.parse_args()
    strategies = ["mobile", "desktop"] if a.strategy == "both" else [a.strategy]
    raw = {}
    for s in strategies:
        d = fetch(a.url, s)
        raw[s] = d
        show(a.url, s, d)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(raw, f)
        print(f"\nraw saved: {a.json}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
