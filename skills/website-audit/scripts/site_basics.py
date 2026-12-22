#!/usr/bin/env python3
"""Basic technical facts about a live site.

Usage:
  python site_basics.py <url>

Checks: HTTP -> HTTPS redirect, final URL and status, security headers,
robots.txt (sitemap lines, rules for search and AI crawlers), sitemap.xml (URL count,
hreflang alternates), llms.txt, and on the given page: <title>, meta description,
canonical, hreflang links, html lang, H1 count, JSON-LD types, og:image, images without alt.
Standard library only. Reads public pages only.
"""
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

UA = "Mozilla/5.0 (compatible; website-audit-skill)"
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
           "anthropic-ai", "PerplexityBot", "Perplexity-User", "Google-Extended", "CCBot", "Bytespider",
           "Applebot-Extended", "meta-externalagent"]
SEC_HEADERS = ["strict-transport-security", "content-security-policy", "x-content-type-options",
               "x-frame-options", "referrer-policy", "permissions-policy"]


def get(url, method="GET", follow=True, limit=2_000_000):
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept-Language": "en,*;q=0.5"})
    try:
        r = opener.open(req, timeout=30)
        body = r.read(limit) if method == "GET" else b""
        return r.status, r.geturl(), dict((k.lower(), v) for k, v in r.headers.items()), body
    except urllib.error.HTTPError as e:
        return e.code, url, dict((k.lower(), v) for k, v in e.headers.items()), e.read(limit) if method == "GET" else b""
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return None, url, {}, str(e).encode()


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title, self.in_title, self.in_ld = "", False, False
        self.meta, self.links, self.h1, self.lang = {}, [], 0, None
        self.ld, self.ld_buf, self.img_total, self.img_noalt = [], "", 0, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            k = a.get("name") or a.get("property")
            if k:
                self.meta[k.lower()] = a.get("content", "")
        elif tag == "link":
            self.links.append(a)
        elif tag == "h1":
            self.h1 += 1
        elif tag == "img":
            self.img_total += 1
            if "alt" not in a:
                self.img_noalt += 1
        elif tag == "script" and (a.get("type") or "").lower() == "application/ld+json":
            self.in_ld, self.ld_buf = True, ""

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "script" and self.in_ld:
            self.in_ld = False
            self.ld.append(self.ld_buf)

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_ld:
            self.ld_buf += data


def ld_types(blobs):
    types = []

    def walk(o):
        if isinstance(o, dict):
            t = o.get("@type")
            if t:
                types.extend(t if isinstance(t, list) else [t])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for b in blobs:
        try:
            walk(json.loads(b))
        except ValueError:
            types.append("(invalid JSON-LD)")
    return sorted(set(types))


def robots_report(text):
    groups, cur, sitemaps = {}, [], []
    last_was_agent = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = (x.strip() for x in line.split(":", 1))
        k = k.lower()
        if k == "user-agent":
            if not last_was_agent:
                cur = []
            cur.append(v)
            groups.setdefault(v, [])
            last_was_agent = True
        else:
            last_was_agent = False
            if k == "sitemap":
                sitemaps.append(v)
            elif k in ("allow", "disallow"):
                for ag in cur:
                    groups.setdefault(ag, []).append(f"{k.capitalize()}: {v}")
    print(f"  Sitemap lines: {sitemaps or 'none'}")
    star = groups.get("*", [])
    print(f"  User-agent *: {'; '.join(star[:8]) or 'no rules (all allowed)'}")
    for bot in AI_BOTS:
        match = next((g for g in groups if g.lower() == bot.lower()), None)
        if match:
            rules = groups[match]
            blocked = any(r.strip() == "Disallow: /" for r in rules)
            print(f"  {bot}: {'BLOCKED' if blocked else 'rules'} -> {'; '.join(rules[:5]) or '(no rules)'}")
        else:
            print(f"  {bot}: not named (falls back to *)")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    url = sys.argv[1]
    if not url.startswith("http"):
        url = "https://" + url
    p = urllib.parse.urlparse(url)
    origin = f"{p.scheme}://{p.netloc}"

    print("== HTTPS ==")
    st, final, h, _ = get(f"http://{p.netloc}/", method="GET", follow=False, limit=1000)
    loc = h.get("location", "")
    print(f"  http:// -> status {st}, location {loc or '(none)'}" + ("  OK" if loc.startswith("https://") else "  CHECK"))

    print("== Page ==")
    st, final, h, body = get(url)
    print(f"  {url} -> {st}, final URL {final}")
    print("  Security headers:")
    for k in SEC_HEADERS:
        print(f"    {k}: {'yes' if k in h else 'MISSING'}")
    print(f"  Server / platform hints: {h.get('server', '?')} {h.get('x-powered-by', '')}".rstrip())
    html = body.decode("utf-8", "replace")
    pp = PageParser()
    try:
        pp.feed(html)
    except Exception as e:  # malformed HTML should not stop the report
        print(f"  (HTML parse warning: {e})")
    desc = pp.meta.get("description", "")
    print(f"  html lang: {pp.lang}")
    print(f"  <title> ({len(pp.title.strip())} chars): {pp.title.strip()[:120]}")
    print(f"  meta description ({len(desc)} chars): {desc[:160] or 'MISSING'}")
    canon = [l.get("href") for l in pp.links if (l.get("rel") or "").lower() == "canonical"]
    alts = [(l.get("hreflang"), l.get("href")) for l in pp.links if (l.get("rel") or "").lower() == "alternate" and l.get("hreflang")]
    print(f"  canonical: {canon or 'MISSING'}")
    print(f"  hreflang: {alts or 'none'}")
    print(f"  H1 count: {pp.h1}  (in server HTML; client-only content is not seen)")
    print(f"  JSON-LD types: {ld_types(pp.ld) or 'none'}")
    print(f"  og:image: {pp.meta.get('og:image', 'MISSING')}")
    print(f"  og:title: {pp.meta.get('og:title', 'MISSING')}")
    print(f"  robots meta: {pp.meta.get('robots', '(none)')}")
    print(f"  images in HTML: {pp.img_total}, without alt attribute: {pp.img_noalt}")
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", html)
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)).strip()
    print(f"  HTML size: {len(body) / 1024:.0f} KB, visible text in server HTML: {len(text)} chars")
    print(f"  text sample: {text[:200]}")

    print("== robots.txt ==")
    st, _, _, body = get(origin + "/robots.txt")
    if st == 200:
        robots_report(body.decode("utf-8", "replace"))
    else:
        print(f"  status {st}: no robots.txt")

    print("== sitemap.xml ==")
    st, _, _, body = get(origin + "/sitemap.xml", limit=20_000_000)
    if st == 200:
        x = body.decode("utf-8", "replace")
        locs = re.findall(r"<loc>\s*([^<]+?)\s*</loc>", x)
        print(f"  status 200, <loc> entries: {len(locs)}, sitemap index: {'<sitemapindex' in x}, "
              f"hreflang alternates: {x.count('hreflang=')}, lastmod: {x.count('<lastmod>')}")
        for l in locs[:5]:
            print(f"    {l}")
    else:
        print(f"  status {st}")

    print("== llms.txt ==")
    st, _, _, body = get(origin + "/llms.txt", limit=5000)
    print(f"  status {st}" + (f", first line: {body.decode('utf-8', 'replace').splitlines()[0][:100]}" if st == 200 and body else ""))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
