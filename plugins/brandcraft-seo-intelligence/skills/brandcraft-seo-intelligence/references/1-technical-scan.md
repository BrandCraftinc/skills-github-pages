# Module 1: Technical & On-page Scan

Start with `scripts/seo_scan.py`, then check by hand what the script cannot see.

## What the script checks (per page)

| Check | Good | Flag when |
|---|---|---|
| HTTPS + final status | 200 over https | http only, 3xx chains, 4xx/5xx |
| Response time | < 1.5 s (server response) | > 3 s |
| `<title>` | 30-60 chars, unique, service + place + brand | missing, "Home", duplicate, > 65 chars |
| Meta description | 70-160 chars, unique, has a call to action | missing, duplicate |
| H1 | exactly one, matches page intent | none or several |
| Heading order | H1 → H2 → H3 | skipped levels (minor) |
| Canonical | present, self or correct target | missing on key pages, points elsewhere by mistake |
| Meta robots | index, follow | `noindex` on a page that should rank (critical) |
| Viewport meta | present | missing = not mobile-friendly |
| `<html lang>` | set, matches content | missing or wrong |
| hreflang | present on multilingual sites | missing when EN/FR/RW versions exist |
| Open Graph / Twitter tags | og:title, og:description, og:image | missing (bad link previews on WhatsApp, Facebook, LinkedIn) |
| Structured data (JSON-LD) | Organization / LocalBusiness with address, phone, hours | none on a local business |
| Images | alt text on all meaningful images | missing alt; very many images |
| Word count | 300+ on service pages | < 150 (thin content) |
| Links | internal links to key pages; social links present | no internal links; broken links |
| Tracking | GA4 / GTM present; Meta Pixel if they run Meta ads | no analytics at all (they're flying blind) |
| Contact signals | phone (tel:), email (mailto:), WhatsApp link | no clickable contact |

| Compression & caching | gzip/brotli; cache-control set | uncompressed HTML > 20 KB |
| Mixed content | none | http images/scripts on an https page |
| Security headers | HSTS, X-Content-Type-Options, CSP, Referrer-Policy | none (trust/security; minor for SEO) |
| Duplicates (across pages) | unique titles and descriptions | the same title or description on several pages |

Site-level (also in the script):
- `robots.txt` exists, does not block the whole site, and lists the sitemap. The scanner shows which search/AI bots are blocked sitewide (see Module 8).
- `sitemap.xml` exists, lists the real pages, and has a recent `lastmod`.
- **Host variants**: http→https and www/non-www all redirect to one version.
- **Soft 404**: a missing page must return 404, not 200.
- `llms.txt`: optional, noted only.
- **Broken links** (`--check-links`): internal links returning 4xx/5xx.

## Check by hand

- **Indexation**: search `site:domain.com` on Google. Note the approximate number of results and whether key pages appear. Brand search: does the site rank #1 for its own name?
- **Speed / Core Web Vitals**: run PageSpeed Insights (pagespeed.web.dev) for mobile on the homepage. Record Performance score, LCP, CLS, INP **as reported, with date**. If unreachable, mark Not checked.
- **Mobile view**: open in the browser at phone width; screenshot if broken.
- **Security & trust**: SSL valid, no mixed-content warnings, privacy page, real address.
- **JavaScript rendering**: if the scan shows very little text but the page looks full in the browser, content is JS-rendered. Check Google's cached/URL Inspection view (with access) or flag the risk.
- **Structured data validity**: test key pages at validator.schema.org / Rich Results Test.
- **Accessibility basics**: colour contrast, readable font size, link text. These help both users and SEO.
- **404 page**: exists and helps the user back.

## Scoring

- **5**: no critical issues, fast, structured data, clean titles and descriptions sitewide.
- **4**: minor gaps (a few missing alts or descriptions).
- **3**: works but with several medium issues (duplicate titles, no schema, slowish).
- **1-2**: critical issues (noindex, no HTTPS, no titles, broken mobile, very slow).
- **0**: no website, or it is down.

Critical issues always go to the top of the action plan.
