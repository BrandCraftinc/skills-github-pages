#!/usr/bin/env python3
"""BrandCraft SEO scanner: technical & on-page checks for a website.

Standard library only. Usage:
    python3 seo_scan.py https://example.com [--pages 10] [--out scan.json]
                        [--check-links 30] [--timeout 15] [--compare old.json]

Writes full JSON to --out (if given) and prints a Markdown summary to stdout.
Findings are Observed facts from the fetched HTML/headers on the scan date.
"""
import argparse
import datetime as dt
import gzip
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zlib
from collections import Counter
from html.parser import HTMLParser

UA = "Mozilla/5.0 (compatible; BrandCraftSEOScan/1.0)"
SOCIAL_DOMAINS = {
    "facebook.com": "Facebook", "fb.com": "Facebook", "instagram.com": "Instagram",
    "linkedin.com": "LinkedIn", "x.com": "X", "twitter.com": "X",
    "tiktok.com": "TikTok", "youtube.com": "YouTube", "youtu.be": "YouTube",
    "wa.me": "WhatsApp", "api.whatsapp.com": "WhatsApp", "whatsapp.com": "WhatsApp",
    "pinterest.com": "Pinterest", "threads.net": "Threads",
}
TRACKERS = {
    "GA4 / gtag": [r"googletagmanager\.com/gtag/js", r"gtag\(\s*['\"]config['\"]\s*,\s*['\"]G-"],
    "Google Tag Manager": [r"googletagmanager\.com/gtm\.js", r"GTM-[A-Z0-9]{4,}"],
    "Universal Analytics (retired)": [r"google-analytics\.com/analytics\.js", r"UA-\d{4,}-\d+"],
    "Google Ads tag": [r"AW-\d{6,}"],
    "Meta Pixel": [r"connect\.facebook\.net/[^\"']*/fbevents\.js", r"fbq\(\s*['\"]init"],
    "TikTok Pixel": [r"analytics\.tiktok\.com"],
    "LinkedIn Insight": [r"snap\.licdn\.com", r"_linkedin_partner_id"],
    "Hotjar": [r"static\.hotjar\.com"],
    "Microsoft Clarity": [r"clarity\.ms"],
}
CMS_HINTS = {
    "WordPress": [r"wp-content/", r"wp-includes/"], "Wix": [r"wix\.com", r"_wixCssImports"],
    "Squarespace": [r"squarespace\.com"], "Shopify": [r"cdn\.shopify\.com"],
    "Webflow": [r"webflow\.(com|io)"], "Joomla": [r"/media/jui/", r"Joomla!"],
    "Next.js": [r"/_next/static/"], "Elementor": [r"elementor"],
}
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
           "PerplexityBot", "Google-Extended", "CCBot", "Bingbot", "Googlebot"]
SECURITY_HEADERS = ["strict-transport-security", "content-security-policy",
                    "x-content-type-options", "x-frame-options", "referrer-policy"]
PHONE_RE = re.compile(r"(?:\+|00)(?:250|256|243|254|255|257|1|33|44)[\s\-.()]?\d[\d\s\-.()]{6,14}\d")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


def fetch(url, timeout=15, method="GET", max_bytes=5_000_000):
    """Fetch URL following redirects manually so the chain is recorded."""
    chain, current = [], url
    ctx = ssl.create_default_context()
    for _ in range(10):
        req = urllib.request.Request(current, method=method, headers={
            "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
            "Accept-Encoding": "gzip, deflate", "Accept-Language": "en,fr;q=0.8"})

        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a, **k):
                return None
        opener = urllib.request.build_opener(NoRedirect, urllib.request.HTTPSHandler(context=ctx))
        start = time.time()
        try:
            resp = opener.open(req, timeout=timeout)
            status, headers = resp.status, resp.headers
            body = resp.read(max_bytes) if method == "GET" else b""
        except urllib.error.HTTPError as e:
            status, headers = e.code, e.headers
            body = e.read(max_bytes) if method == "GET" else b""
        except Exception as e:  # network, TLS, timeout
            return {"url": url, "final_url": current, "status": None, "error": f"{type(e).__name__}: {e}",
                    "chain": chain, "elapsed": None, "headers": {}, "body": b"", "raw_size": 0}
        elapsed = round(time.time() - start, 3)
        if status in (301, 302, 303, 307, 308) and headers.get("Location"):
            chain.append({"url": current, "status": status})
            current = urllib.parse.urljoin(current, headers["Location"])
            continue
        raw_size = len(body)
        enc = (headers.get("Content-Encoding") or "").lower()
        try:
            if "gzip" in enc:
                body = gzip.decompress(body)
            elif "deflate" in enc:
                body = zlib.decompress(body)
        except Exception:
            pass
        return {"url": url, "final_url": current, "status": status, "error": None, "chain": chain,
                "elapsed": elapsed, "headers": {k.lower(): v for k, v in headers.items()},
                "body": body, "raw_size": raw_size}
    return {"url": url, "final_url": current, "status": None, "error": "Too many redirects",
            "chain": chain, "elapsed": None, "headers": {}, "body": b"", "raw_size": 0}


def decode(body, headers):
    m = re.search(r"charset=([\w\-]+)", headers.get("content-type", ""), re.I)
    for enc in ([m.group(1)] if m else []) + ["utf-8", "latin-1"]:
        try:
            return body.decode(enc)
        except Exception:
            continue
    return body.decode("utf-8", "replace")


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.in_title = "", False
        self.meta, self.links, self.images, self.headings = {}, [], [], []
        self.canonical, self.hreflang, self.lang, self.jsonld = None, [], None, []
        self.scripts_src, self.stylesheets, self.iframes = [], [], 0
        self.favicon, self.manifest = False, False
        self._stack, self._cur_h, self._cur_a, self._jsonld_buf = [], None, None, None
        self.text_parts, self.skip = [], 0
        self.forms = 0

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang") or None
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
            if "charset" in a:
                self.meta["charset"] = a["charset"]
        elif tag == "link":
            rel = a.get("rel", "").lower()
            if "canonical" in rel:
                self.canonical = a.get("href")
            if "alternate" in rel and a.get("hreflang"):
                self.hreflang.append({"lang": a["hreflang"], "href": a.get("href")})
            if "icon" in rel:
                self.favicon = True
            if "manifest" in rel:
                self.manifest = True
            if "stylesheet" in rel:
                self.stylesheets.append(a.get("href", ""))
        elif tag == "a":
            self._cur_a = {"href": a.get("href", ""), "rel": a.get("rel", ""), "text": ""}
            self.links.append(self._cur_a)
        elif tag == "img":
            self.images.append({"src": a.get("src") or a.get("data-src", ""), "alt": a.get("alt"),
                                "loading": a.get("loading", ""), "width": a.get("width"), "height": a.get("height")})
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._cur_h = {"level": int(tag[1]), "text": ""}
            self.headings.append(self._cur_h)
        elif tag == "script":
            if a.get("type", "").lower() == "application/ld+json":
                self._jsonld_buf = []
            elif a.get("src"):
                self.scripts_src.append(a["src"])
            self.skip += 1
        elif tag in ("style", "noscript", "svg"):
            self.skip += 1
        elif tag == "iframe":
            self.iframes += 1
        elif tag == "form":
            self.forms += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "a":
            self._cur_a = None
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._cur_h = None
        elif tag == "script":
            if self._jsonld_buf is not None:
                self.jsonld.append("".join(self._jsonld_buf))
                self._jsonld_buf = None
            self.skip = max(0, self.skip - 1)
        elif tag in ("style", "noscript", "svg"):
            self.skip = max(0, self.skip - 1)

    def handle_data(self, data):
        if self._jsonld_buf is not None:
            self._jsonld_buf.append(data)
            return
        if self.in_title:
            self.title += data
        if self.skip:
            return
        if self._cur_h is not None:
            self._cur_h["text"] += data
        if self._cur_a is not None:
            self._cur_a["text"] += data
        self.text_parts.append(data)


def schema_types(blocks):
    types, errors = set(), 0

    def walk(o):
        if isinstance(o, dict):
            t = o.get("@type")
            if isinstance(t, list):
                types.update(map(str, t))
            elif t:
                types.add(str(t))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for b in blocks:
        try:
            walk(json.loads(b))
        except Exception:
            errors += 1
    return sorted(types), errors


def analyse_page(url, res, site_host):
    page = {"url": url, "final_url": res["final_url"], "status": res["status"], "error": res["error"],
            "redirect_chain": res["chain"], "response_time_s": res["elapsed"],
            "html_kb": round(len(res["body"]) / 1024, 1), "transfer_kb": round(res["raw_size"] / 1024, 1),
            "issues": []}
    issues = page["issues"]

    def flag(sev, msg):
        issues.append({"severity": sev, "issue": msg})

    if res["error"] or not res["status"]:
        flag("critical", f"Page could not be fetched: {res['error']}")
        return page, None
    if res["status"] >= 400:
        flag("critical", f"HTTP {res['status']} (broken page linked from the site)")
        return page, None
    if len(res["chain"]) > 1:
        flag("medium", f"Redirect chain of {len(res['chain'])} hops")
    h = res["headers"]
    page["compression"] = h.get("content-encoding", "none")
    if page["compression"] == "none" and page["html_kb"] > 20:
        flag("low", "HTML not compressed (gzip/brotli)")
    page["cache_control"] = h.get("cache-control")
    page["server"] = h.get("server")
    page["x_robots_tag"] = h.get("x-robots-tag")
    if page["x_robots_tag"] and "noindex" in page["x_robots_tag"].lower():
        flag("critical", "X-Robots-Tag header says noindex")
    if res["elapsed"] and res["elapsed"] > 3:
        flag("high", f"Slow server response ({res['elapsed']} s)")
    elif res["elapsed"] and res["elapsed"] > 1.5:
        flag("medium", f"Server response {res['elapsed']} s (aim < 1.5 s)")

    ctype = h.get("content-type", "")
    if "html" not in ctype:
        page["content_type"] = ctype
        return page, None
    html = decode(res["body"], h)
    p = PageParser()
    try:
        p.feed(html)
    except Exception as e:
        flag("medium", f"HTML parse problem: {e}")
    final = res["final_url"]
    title = re.sub(r"\s+", " ", p.title).strip()
    desc = p.meta.get("description", "").strip()
    robots = p.meta.get("robots", "")
    text = re.sub(r"\s+", " ", " ".join(p.text_parts)).strip()
    words = len(re.findall(r"\w+", text, re.UNICODE))
    h1s = [re.sub(r"\s+", " ", x["text"]).strip() for x in p.headings if x["level"] == 1]

    page.update({
        "title": title, "title_len": len(title), "meta_description": desc, "description_len": len(desc),
        "h1": h1s, "headings": [{"level": x["level"], "text": re.sub(r"\s+", " ", x["text"]).strip()[:120]}
                                 for x in p.headings[:40]],
        "canonical": p.canonical, "meta_robots": robots, "lang": p.lang,
        "viewport": p.meta.get("viewport"), "charset": p.meta.get("charset") or ("charset" in ctype),
        "hreflang": p.hreflang, "word_count": words, "favicon": p.favicon,
        "open_graph": {k: v for k, v in p.meta.items() if k.startswith("og:")},
        "twitter_card": {k: v for k, v in p.meta.items() if k.startswith("twitter:")},
        "forms": p.forms, "iframes": p.iframes,
        "scripts_external": len(p.scripts_src), "stylesheets": len(p.stylesheets),
    })
    types, schema_err = schema_types(p.jsonld)
    page["schema_types"], page["schema_parse_errors"] = types, schema_err
    has_microdata = "itemtype=" in html
    page["microdata"] = has_microdata

    # Title / description
    if not title:
        flag("critical", "Missing <title>")
    elif title.lower() in ("home", "homepage", "accueil", "index", "untitled", "welcome"):
        flag("high", f"Generic title '{title}'")
    elif len(title) > 65:
        flag("low", f"Title long ({len(title)} chars; may be cut off in Google)")
    elif len(title) < 25:
        flag("medium", f"Title short ({len(title)} chars); add service + place")
    if not desc:
        flag("high", "Missing meta description")
    elif len(desc) > 165:
        flag("low", f"Meta description long ({len(desc)} chars)")
    elif len(desc) < 70:
        flag("medium", f"Meta description short ({len(desc)} chars)")
    # Headings
    if not h1s:
        flag("high", "No H1 heading")
    elif len(h1s) > 1:
        flag("medium", f"{len(h1s)} H1 headings (use one)")
    levels = [x["level"] for x in p.headings]
    for a, b in zip(levels, levels[1:]):
        if b > a + 1:
            flag("low", f"Heading level skipped (H{a} → H{b})")
            break
    # Indexing
    if "noindex" in robots.lower():
        flag("critical", "Meta robots noindex: page excluded from Google")
    if "nofollow" in robots.lower():
        flag("medium", "Meta robots nofollow")
    if not p.canonical:
        flag("medium", "No canonical tag")
    else:
        canon = urllib.parse.urljoin(final, p.canonical)
        page["canonical_abs"] = canon
        if canon.rstrip("/") != final.rstrip("/"):
            flag("info", f"Canonical points elsewhere: {canon}")
    # Mobile / basics
    if not page["viewport"]:
        flag("high", "No viewport meta: not mobile-friendly")
    if not p.lang:
        flag("medium", "No <html lang> attribute")
    if not p.favicon:
        flag("low", "No favicon link")
    if not final.startswith("https://"):
        flag("critical", "Page served over http (no HTTPS)")
    else:
        mixed = re.findall(r"(?:src|href)=[\"']http://[^\"']+\.(?:js|css|png|jpe?g|gif|webp|svg)", html, re.I)
        if mixed:
            flag("medium", f"{len(mixed)} mixed-content resources loaded over http")
    # Social previews
    for k in ("og:title", "og:description", "og:image"):
        if k not in p.meta:
            flag("low", f"Missing {k} (weak link previews on WhatsApp/Facebook/LinkedIn)")
            break
    # Structured data
    if not types and not has_microdata:
        flag("medium", "No structured data (JSON-LD schema)")
    if schema_err:
        flag("medium", f"{schema_err} JSON-LD block(s) failed to parse")
    # Content
    if words < 150:
        flag("high", f"Thin content ({words} words)")
    elif words < 300:
        flag("medium", f"Light content ({words} words)")
    # Images
    no_alt = [i for i in p.images if i["alt"] is None]
    empty_alt = [i for i in p.images if i["alt"] is not None and not i["alt"].strip()]
    no_dims = [i for i in p.images if not (i["width"] and i["height"])]
    legacy = [i for i in p.images if re.search(r"\.(jpe?g|png|gif|bmp)(\?|$)", i["src"] or "", re.I)]
    page["images"] = {"total": len(p.images), "missing_alt": len(no_alt), "empty_alt": len(empty_alt),
                      "no_dimensions": len(no_dims), "lazy": sum(1 for i in p.images if i["loading"] == "lazy"),
                      "legacy_formats": len(legacy), "missing_alt_examples": [i["src"] for i in no_alt[:5]]}
    if no_alt:
        flag("medium", f"{len(no_alt)} of {len(p.images)} images missing alt text")
    if len(no_dims) > 3:
        flag("low", f"{len(no_dims)} images without width/height (layout shift risk)")
    if len(legacy) > 5:
        flag("low", f"{len(legacy)} images in JPG/PNG/GIF; consider WebP/AVIF")
    # Links
    internal, external, social, contact = [], [], {}, {"tel": [], "mailto": [], "whatsapp": []}
    empty_anchor = 0
    for ln in p.links:
        href = (ln["href"] or "").strip()
        if not href or href.startswith("#") or href.lower().startswith("javascript:"):
            continue
        if href.lower().startswith("tel:"):
            contact["tel"].append(href[4:])
            continue
        if href.lower().startswith("mailto:"):
            contact["mailto"].append(href[7:].split("?")[0])
            continue
        absu = urllib.parse.urljoin(final, href).split("#")[0]
        host = urllib.parse.urlparse(absu).netloc.lower()
        bare = host[4:] if host.startswith("www.") else host
        if not ln["text"].strip() and "<img" not in href:
            empty_anchor += 1
        if bare == site_host:
            internal.append(absu)
        else:
            external.append({"url": absu, "nofollow": "nofollow" in ln["rel"].lower()})
            for d, name in SOCIAL_DOMAINS.items():
                if bare == d or bare.endswith("." + d):
                    if name == "WhatsApp":
                        contact["whatsapp"].append(absu)
                    social.setdefault(name, set()).add(absu)
    page["links"] = {"internal": len(set(internal)), "external": len(external),
                     "external_nofollow": sum(1 for e in external if e["nofollow"]),
                     "empty_anchor_text": empty_anchor}
    page["social_links"] = {k: sorted(v) for k, v in social.items()}
    page["contact"] = {k: sorted(set(v))[:5] for k, v in contact.items()}
    page["phones_in_text"] = sorted(set(m.strip() for m in PHONE_RE.findall(text)))[:5]
    page["emails_in_text"] = sorted(set(EMAIL_RE.findall(text)))[:5]
    if not internal:
        flag("medium", "No internal links found")
    if not any(contact.values()):
        flag("medium", "No clickable phone, email or WhatsApp link")
    # Tracking & tech
    page["trackers"] = [n for n, pats in TRACKERS.items() if any(re.search(x, html) for x in pats)]
    page["cms"] = [n for n, pats in CMS_HINTS.items() if any(re.search(x, html, re.I) for x in pats)]
    gen = p.meta.get("generator")
    if gen:
        page["generator"] = gen
    if not any(t in page["trackers"] for t in ("GA4 / gtag", "Google Tag Manager")):
        flag("high", "No Google Analytics 4 / Tag Manager detected")
    if "Universal Analytics (retired)" in page["trackers"]:
        flag("medium", "Universal Analytics code still present (retired by Google)")
    if page["scripts_external"] > 25:
        flag("low", f"{page['scripts_external']} external scripts (heavy page)")
    if page["html_kb"] > 500:
        flag("low", f"Large HTML ({page['html_kb']} KB)")
    # Security headers (homepage most relevant)
    page["security_headers"] = {k: (k in h) for k in SECURITY_HEADERS}
    return page, set(internal)


def site_checks(base, timeout):
    out = {}
    parsed = urllib.parse.urlparse(base)
    root = f"{parsed.scheme}://{parsed.netloc}"
    r = fetch(root + "/robots.txt", timeout)
    robots_txt = decode(r["body"], r["headers"]) if r["status"] == 200 else ""
    is_text = robots_txt and "<html" not in robots_txt[:500].lower()
    out["robots_txt"] = {"status": r["status"], "exists": bool(is_text)}
    sitemaps = []
    if is_text:
        sitemaps = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", robots_txt)
        groups, agent_list = {}, []
        for line in robots_txt.splitlines():
            line = line.split("#")[0].strip()
            if not line or ":" not in line:
                continue
            k, v = [x.strip() for x in line.split(":", 1)]
            if k.lower() == "user-agent":
                if agent_list and agent_list[-1][1]:
                    agent_list = []
                agent_list.append([v, []])
                groups.setdefault(v.lower(), [])
            elif k.lower() in ("disallow", "allow") and agent_list:
                for ag in agent_list:
                    ag[1].append((k.lower(), v))
                    groups.setdefault(ag[0].lower(), []).append((k.lower(), v))

        def blocked_all(agent):
            rules = groups.get(agent.lower()) or groups.get("*") or []
            return any(k == "disallow" and v == "/" for k, v in rules)
        out["robots_txt"]["blocks_everything_for_all"] = blocked_all("*")
        out["robots_txt"]["bots_blocked_sitewide"] = [b for b in AI_BOTS if blocked_all(b)]
        out["robots_txt"]["sitemaps_declared"] = sitemaps
    sm_url = sitemaps[0] if sitemaps else root + "/sitemap.xml"
    s = fetch(sm_url, timeout)
    if s["status"] != 200 and not sitemaps:
        s2 = fetch(root + "/sitemap_index.xml", timeout)
        if s2["status"] == 200:
            s, sm_url = s2, root + "/sitemap_index.xml"
    sm_body = decode(s["body"], s["headers"]) if s["status"] == 200 else ""
    locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sm_body)
    lastmods = re.findall(r"<lastmod>\s*([^<\s]+)\s*</lastmod>", sm_body)
    out["sitemap"] = {"url": sm_url, "status": s["status"], "exists": bool(locs),
                      "is_index": "<sitemapindex" in sm_body, "urls_listed": len(locs),
                      "latest_lastmod": max(lastmods) if lastmods else None, "sample": locs[:10]}
    l = fetch(root + "/llms.txt", timeout)
    out["llms_txt"] = l["status"] == 200 and "<html" not in decode(l["body"], l["headers"])[:300].lower()
    # Version consolidation: http and www variants should redirect to one canonical host
    host = parsed.netloc
    alt_host = host[4:] if host.startswith("www.") else "www." + host
    variants = {}
    is_ip = re.match(r"^[\d.:]+$", host) or host.startswith("localhost")
    for v in ([] if is_ip else (f"http://{host}/", f"https://{alt_host}/", f"http://{alt_host}/")):
        rv = fetch(v, timeout, method="GET", max_bytes=2000)
        variants[v] = {"status": rv["status"], "final": rv["final_url"], "error": rv["error"]}
    out["host_variants"] = variants
    nf = fetch(root + "/this-page-should-not-exist-bc404", timeout, max_bytes=20000)
    out["soft_404"] = nf["status"] == 200
    return out, locs


def check_links(urls, timeout, limit):
    results = []
    for u in list(urls)[:limit]:
        r = fetch(u, timeout, method="HEAD")
        if r["status"] in (405, 403, 501) or r["status"] is None:
            r = fetch(u, timeout, method="GET", max_bytes=2000)
        results.append({"url": u, "status": r["status"], "error": r["error"]})
    return results


SEV_W = {"critical": 25, "high": 10, "medium": 4, "low": 1, "info": 0}


def score_module(pages, site):
    """Return 0-5 technical score from issue weights (a guide; analyst may adjust)."""
    if not pages or all(p.get("status") is None or p["status"] >= 400 for p in pages):
        return 0
    penalty = sum(SEV_W[i["severity"]] for p in pages for i in p["issues"]) / len(pages)
    if not site.get("sitemap", {}).get("exists"):
        penalty += 4
    if not site.get("robots_txt", {}).get("exists"):
        penalty += 2
    if site.get("robots_txt", {}).get("blocks_everything_for_all"):
        penalty += 30
    if site.get("soft_404"):
        penalty += 3
    if any(p["severity"] == "critical" for pg in pages for p in pg["issues"]):
        return max(0, min(2, round(5 - penalty / 10)))
    return max(0, min(5, round(5 - penalty / 10)))


def summarise(report):
    pg, site = report["pages"], report["site"]
    lines = [f"# SEO scan: {report['start_url']}", "",
             f"Scanned {report['scanned_at']} · {len(pg)} page(s) · source: Observed (BrandCraft seo_scan)", "",
             f"**Technical score (guide): {report['technical_score']}/5**", ""]
    if not pg:
        return "\n".join(lines + ["No pages could be fetched."])
    home = pg[0]
    lines += ["## Homepage", "",
              f"- Status: {home.get('status')} · response {home.get('response_time_s')} s · "
              f"HTML {home.get('html_kb')} KB · compression {home.get('compression')}",
              f"- Title ({home.get('title_len', 0)}): {home.get('title') or '—'}",
              f"- Description ({home.get('description_len', 0)}): {home.get('meta_description') or '—'}",
              f"- H1: {home.get('h1') or '—'}",
              f"- Lang: {home.get('lang') or '—'} · hreflang: {len(home.get('hreflang', []))} · "
              f"viewport: {'yes' if home.get('viewport') else 'NO'}",
              f"- Schema: {', '.join(home.get('schema_types', [])) or 'none'}",
              f"- Tracking: {', '.join(home.get('trackers', [])) or 'none detected'}",
              f"- CMS/tech: {', '.join(home.get('cms', [])) or home.get('generator', 'unknown')}",
              f"- Social links: {', '.join(home.get('social_links', {}).keys()) or 'none'}",
              f"- Contact links: tel {len(home.get('contact', {}).get('tel', []))}, "
              f"email {len(home.get('contact', {}).get('mailto', []))}, "
              f"WhatsApp {len(home.get('contact', {}).get('whatsapp', []))}",
              f"- Security headers: {', '.join(k for k, v in home.get('security_headers', {}).items() if v) or 'none'}",
              ""]
    rt, sm = site.get("robots_txt", {}), site.get("sitemap", {})
    lines += ["## Site", "",
              f"- robots.txt: {'yes' if rt.get('exists') else 'NO'}"
              + (" · BLOCKS ALL CRAWLERS" if rt.get("blocks_everything_for_all") else "")
              + (f" · bots blocked: {', '.join(rt['bots_blocked_sitewide'])}" if rt.get("bots_blocked_sitewide") else ""),
              f"- Sitemap: {'yes' if sm.get('exists') else 'NO'} ({sm.get('urls_listed', 0)} URLs, latest lastmod {sm.get('latest_lastmod')})",
              f"- llms.txt: {'yes' if site.get('llms_txt') else 'no'}",
              f"- Soft 404 (missing pages return 200): {'YES' if site.get('soft_404') else 'no'}"]
    for v, d in site.get("host_variants", {}).items():
        lines.append(f"- {v} → {d['final'] if d['status'] else d['error']}")
    lines.append("")
    dup = report.get("duplicates", {})
    if dup.get("titles") or dup.get("descriptions"):
        lines += ["## Duplicates", ""]
        for t, urls in dup.get("titles", {}).items():
            lines.append(f"- Title used on {len(urls)} pages: '{t[:70]}'")
        for t, urls in dup.get("descriptions", {}).items():
            lines.append(f"- Description used on {len(urls)} pages: '{t[:70]}'")
        lines.append("")
    broken = [l for l in report.get("link_check", []) if not l["status"] or l["status"] >= 400]
    if report.get("link_check"):
        lines += [f"## Links checked: {len(report['link_check'])}, broken: {len(broken)}", ""]
        lines += [f"- {b['url']} → {b['status'] or b['error']}" for b in broken[:15]] + [""]
    lines += ["## Issues by page", ""]
    order = list(SEV_W)
    for p in pg:
        iss = sorted(p["issues"], key=lambda i: order.index(i["severity"]))
        if not iss:
            continue
        lines.append(f"**{p['url']}**")
        lines += [f"- [{i['severity']}] {i['issue']}" for i in iss]
        lines.append("")
    tot = Counter(i["severity"] for p in pg for i in p["issues"])
    lines += ["## Totals", "", " · ".join(f"{k}: {tot.get(k, 0)}" for k in order if k != "info")]
    if report.get("comparison"):
        c = report["comparison"]
        lines += ["", "## Change vs previous scan", "",
                  f"- Previous: {c['previous_date']} · score {c['previous_score']} → {report['technical_score']}",
                  f"- Issues: {c['previous_issues']} → {c['current_issues']}",
                  f"- Fixed: {len(c['fixed'])} · New: {len(c['new'])}"]
        lines += [f"  - fixed: {x}" for x in c["fixed"][:10]] + [f"  - new: {x}" for x in c["new"][:10]]
    return "\n".join(lines)


def compare(prev, cur):
    def keyset(rep):
        return {f"{p['url']} | {i['issue']}" for p in rep["pages"] for i in p["issues"]}
    a, b = keyset(prev), keyset(cur)
    return {"previous_date": prev.get("scanned_at"), "previous_score": prev.get("technical_score"),
            "previous_issues": len(a), "current_issues": len(b),
            "fixed": sorted(a - b), "new": sorted(b - a)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--pages", type=int, default=1, help="max internal pages to crawl (1-50)")
    ap.add_argument("--check-links", type=int, default=0, help="check up to N discovered links for errors")
    ap.add_argument("--timeout", type=int, default=15)
    ap.add_argument("--out", help="write full JSON here")
    ap.add_argument("--compare", help="previous scan JSON to compare with")
    args = ap.parse_args()

    start = args.url if re.match(r"https?://", args.url) else "https://" + args.url
    host = urllib.parse.urlparse(start).netloc.lower()
    site_host = host[4:] if host.startswith("www.") else host
    max_pages = max(1, min(50, args.pages))

    site, sitemap_urls = site_checks(start, args.timeout)
    queue, seen, pages, all_internal = [start], set(), [], set()
    for u in sitemap_urls[:max_pages * 2]:
        if urllib.parse.urlparse(u).netloc.lower().removeprefix("www.") == site_host:
            queue.append(u)
    skip_ext = re.compile(r"\.(pdf|jpe?g|png|gif|webp|svg|zip|docx?|xlsx?|pptx?|mp4|mp3|xml|css|js)(\?|$)", re.I)
    while queue and len(pages) < max_pages:
        u = queue.pop(0).split("#")[0]
        norm = u.rstrip("/")
        if norm in seen or skip_ext.search(u):
            continue
        seen.add(norm)
        res = fetch(u, args.timeout)
        page, internal = analyse_page(u, res, site_host)
        pages.append(page)
        if internal:
            all_internal |= internal
            if len(pages) == 1:  # put homepage nav links ahead of sitemap
                queue = sorted(internal, key=len) + queue
            else:
                queue.extend(internal)

    # Duplicate titles/descriptions across pages
    def dups(field):
        c = {}
        for p in pages:
            v = p.get(field)
            if v:
                c.setdefault(v, []).append(p["url"])
        return {k: v for k, v in c.items() if len(v) > 1}
    duplicates = {"titles": dups("title"), "descriptions": dups("meta_description")}
    for field, label in (("titles", "Duplicate title"), ("descriptions", "Duplicate meta description")):
        for _, urls in duplicates[field].items():
            for p in pages:
                if p["url"] in urls:
                    p["issues"].append({"severity": "medium", "issue": f"{label} (shared with {len(urls) - 1} other page(s))"})

    report = {"tool": "BrandCraft seo_scan 1.0", "start_url": start,
              "scanned_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
              "site": site, "pages": pages, "duplicates": duplicates}
    if args.check_links:
        targets = sorted(all_internal - {p["url"] for p in pages})
        report["link_check"] = check_links(targets, args.timeout, args.check_links)
    report["technical_score"] = score_module(pages, site)
    if args.compare:
        try:
            with open(args.compare) as f:
                report["comparison"] = compare(json.load(f), report)
        except Exception as e:
            print(f"(compare failed: {e})", file=sys.stderr)
    if args.out:
        with open(args.out, "w") as f:
            json.dump(report, f, indent=2, default=list, ensure_ascii=False)
    print(summarise(report))


if __name__ == "__main__":
    main()
