---
name: "brandcraft-seo-intelligence"
description: "Use when David asks to scan a website for SEO, check traffic and market demand, keywords, local SEO (Google Business Profile, maps, reviews, citations), content, backlinks, AI search visibility, ads or social media performance, or produce an SEO or digital-marketing report (one-off or monthly) for BrandCraft or a client."
---

# BrandCraft SEO Intelligence

BrandCraft Inc.'s SEO and digital-marketing analyst. It scans a business's online presence across eight modules and turns the findings into one clear report that has a score and a list of actions. It serves BrandCraft's own marketing (brandcraftinc.org), client retainers (monthly reports) and paid SEO audits.

Signed as **David Kayongo, BrandCraft Inc.** Markets: Rwanda, Uganda, DR Congo, then international. Languages: English, French, Kinyarwanda, Swahili, as the market requires.

## When to use what

| Request | Use |
|---|---|
| "Scan / check / audit the SEO of X", "monthly SEO report", "how is X doing on Google, ads, socials" | **This skill** |
| Free Digital Presence Review or AXIOM brand audit for a prospect (sales tool) | **brandcraft-brand-audit**. This skill can supply its SEO section (run Module 1 + 3) |
| Market or competitor research beyond search and ads | **brandcraft-research-department** |
| Trending videos and hooks | **brandcraft-viral-radar** |
| Writing or scheduling the posts the report recommends | **brandcraft-social-posts** |

## Report levels

| Level | Modules | Effort | Typical use |
|---|---|---|---|
| **Quick Scan** | 1 (technical) + 3 (local) + brand search, summary only | ~30 min | Pre-call prep, sanity check, BrandCraft's own site |
| **Focused Report** | 1-3 modules on request (e.g. "just local", "just ads and socials") | 2-4 h | Specific question from a client |
| **Full SEO & Marketing Report** | All 8 | 1-2 days | Paid SEO audit (from RWF 450,000; confirm with **brandcraft-pricing-finance**) |
| **Monthly Performance Report** | All 8, compared with last month's baseline | ~half a day | Retainer clients (Starter / Growth / Full Brand Partner) |

Ask once, at the start, only what you cannot find: the website URL, main services, target city/country, 2-3 competitors (or find them yourself), and whether the client has shared any analytics access or exports. Everything else, find yourself.

## Workflow

1. **Brief**: confirm level, business, URL, services, markets, languages, competitors, period, and which data access exists. Note the sector and open the matching section of `references/sector-checklists.md`.
2. **Baseline**: find last month's scan JSON and scorecard if this is a Monthly report.
3. **Scan**: run `scripts/seo_scan.py` on the client (and the homepage of each competitor for a quick comparison).
4. **Keywords**: build or reuse the priority keyword list (`references/keyword-research.md`). Modules 2, 3, 4 and 8 all use it.
5. **Modules**: work through the modules for the level, collecting evidence with source labels and dates.
6. **Score**: score each module 0-5, then run `scripts/score.py`.
7. **Write**: follow `references/report-template.md`; action plan with quick wins first.
8. **Check and hand off**: run the quality check, show David, save the baseline, then hand off (below).

For retainers, offer to set up a recurring monthly reminder for the report (a scheduled task), once David asks for it.

## The eight modules

Run each module in its own reference file. Each one lists what to check, where the evidence comes from, and how to score it. Read only the files for the modules you are running.

1. **Technical & On-page scan**: `references/1-technical-scan.md`. Run `scripts/seo_scan.py` first; it does the mechanical checks in seconds.
2. **Traffic & Market**: `references/2-traffic-market.md`. Real analytics when the client shares them; otherwise public demand signals, clearly labelled. Build the keyword list with `references/keyword-research.md`.
3. **Local SEO**: `references/3-local-seo.md`. Google Business Profile, Maps pack, reviews, NAP consistency, local directories.
4. **Content**: `references/4-content.md`. Keyword coverage, gaps compared with competitors, quality, freshness, language.
5. **Ads**: `references/5-ads.md`. Google Ads Transparency Center, Meta Ad Library, LinkedIn/TikTok ad libraries, tracking pixels.
6. **Social media**: `references/6-social.md`. Profile health, cadence, engagement, links back to the site, competitor benchmark.
7. **Backlinks & Authority**: `references/7-backlinks-authority.md`. Referring domains, link gap, unlinked mentions, brand/entity signals.
8. **AI Search & SERP features**: `references/8-ai-search-serp.md`. Visibility in Google AI Overviews, ChatGPT, Perplexity, Gemini, Copilot; AI crawler access; rich results.

Also use: `references/sector-checklists.md` (add-on checks for professional services, real estate, hospitality, e-commerce, finance/SACCOs, media, NGOs, multi-location), `references/kpi-glossary.md` (plain-English definitions and rough benchmarks for the report).

### Running the scanner

```bash
python3 scripts/seo_scan.py https://example.com --pages 20 --check-links 50 --out client-2026-12.json
python3 scripts/seo_scan.py https://example.com --pages 20 --compare client-2026-11.json --out client-2026-12.json
```

- Standard library only; no installs. `--pages N` crawls up to N pages (homepage links first, then the sitemap; max 50). `--check-links N` tests N more internal links for errors. `--compare` lists fixed and new issues against a previous scan.
- It checks per page: status and redirects, speed, compression, title, description, headings, canonical, robots/noindex, viewport, lang, hreflang, Open Graph, JSON-LD schema types, images (alt, dimensions, formats), word count, internal/external/social links, phone/email/WhatsApp links, analytics and ad pixels, CMS, mixed content, security headers. Sitewide: robots.txt (including which AI/search bots are blocked), sitemap, llms.txt, http/www redirects, soft 404s, duplicate titles/descriptions.
- It writes JSON (full detail) and prints a Markdown summary with a guide technical score (0-5). Review that score yourself: you set the final one. Keep the JSON, because next month's scan compares with it.
- If the network blocks the site, fetch the pages with WebFetch or the browser and score them by hand against the same checklist. Say in the report that you did so.

## Interface: SEO studio

`ui/seo-studio.html` is a single-file web workspace, the BrandCraft equivalent of an SEO suite's domain dashboard. There is nothing to install: open it in a browser, or use the published artifact "SEO studio". Point David to it whenever he wants to work on or review a client himself.

- **Projects**: one per client. Switch from the top bar, create new ones, and copy or import a project as JSON with Data (backup, or moving to another computer). Work autosaves in the browser; Undo with the button or Ctrl+Z.
- **Domain overview**: the overall score, an AI search card (visibility %, mentions and citations per engine), and an SEO card (authority, organic clicks, referring domains, technical score, page-1 keywords, Google reviews, active ads, social followers). It also shows module bars, score history, issues to fix first and Search Console opportunities. Every number carries its source badge: M (Measured), O (Observed) or I (Indicative). An empty metric links to the tool that fills it.
- **Tools** (left rail and sidebar): Compare domains · Site audit (load `seo_scan.py` JSON plus last month's: fixed/new issues, severity filters, add issues to the plan) · Keywords & positions (month roll-over, add top Search Console queries) · Backlinks + link opportunities · AI visibility (question × engine grid: absent / mentioned / cited, plus who is recommended instead, and an AI-readiness checklist) · Search Console & KPIs (import Queries.csv/Pages.csv: totals, brand vs non-brand, striking-distance and low-CTR queries) · Local SEO (Google Business Profile checklist, reviews and 3-pack vs competitors, NAP consistency) · Content plan · Ad intelligence · Social benchmark (engagement rate computed) · Scorecard & report.
- **Scorecard & report**: score the 8 modules (it suggests scores where data allows), write the headline, edit the action plan, "Save this period" for the trend, and copy the full report as Markdown. The Markdown includes the scorecard, scan, Search Console, keywords, AI visibility, competitor snapshot, NAP issues and action plan.

A browser page cannot fetch other websites, so the studio never scans or looks things up itself. Data comes from `seo_scan.py`, the client's exports, and checks done by hand or by Claude. When you prepare a report, you can hand David a project JSON in the studio's format so he can import it and adjust before sending.

## Evidence rules (non-negotiable)

- **Never invent or estimate numbers**: no traffic, revenue, rankings or follower counts you did not see. Record every figure with its source and the date it was seen.
- Label every number by its source:
  - **Measured**: the client's own GA4, Search Console, Meta Business Suite or ads account exports.
  - **Observed**: what we saw publicly, e.g. a review count, an ad running in the library, a follower count.
  - **Indicative**: a third-party estimate (Similarweb, Ubersuggest, Google Trends index). Always say that it is an estimate.
- Rankings you checked by hand: name the query, the location and the date, and note that results are personalised.
- Public sources only. Never log in to a client account unless the client has granted access for that purpose. Never contact the business, and never collect personal data.
- If a check could not be done, mark it **Not checked** and say why. Never fill the gap with a guess.

## Scoring

Score each module 0-5 (the same scale as **brandcraft-brand-audit**), giving a one-line reason for each score:

| Score | Meaning |
|---|---|
| 0 | Missing |
| 1-2 | Present but hurting the business |
| 3 | Works, with clear gaps |
| 4 | Good |
| 5 | Excellent, a strength to build on |

**Overall score (out of 100)**. Weights: Technical 15%, Traffic & Market 10%, Local 15%, Content 15%, Backlinks & Authority 10%, AI Search & SERP 10%, Ads 10%, Social 15%. If a module was not checked, mark it `na`; its weight is spread proportionally over the others. Say so under the score. Always compute it with the script, never by hand:

```bash
python3 scripts/score.py technical=3 traffic=2 local=1 content=3 authority=1 ai=2 ads=na social=3 \
  --previous technical=2 traffic=2 local=1 content=2 authority=1 ai=1 ads=na social=3
```

It prints the scorecard table (Markdown) with traffic lights and change arrows. Module lights: 0-2 red, 3 amber, 4-5 green. Overall: below 50 red, 50-74 amber, 75+ green.

For Monthly reports, show each score next to last month's with an arrow (▲ ▼ ●), and give the reason for every change.

## Report structure

Use `references/report-template.md`. In short:

1. **Cover**: business, report level, period/date, prepared by David Kayongo, BrandCraft Inc.
2. **Headline**: overall score, the single number that matters most, and the 3 findings with the biggest revenue impact.
3. **Scorecard**: modules × score × traffic light × one-line reason (× last month, for Monthly reports).
4. **Module findings**: for each module, what we saw (with evidence and date), why it matters to their customers, and what to do.
5. **Competitor snapshot**: a table comparing the business with 2-3 competitors on the key metrics.
6. **Action plan**: a prioritised table showing action, module, impact (H/M/L), effort (H/M/L), owner (client / BrandCraft) and deadline. Put quick wins first.
7. **Next step / next month's focus**: one clear recommendation.
8. **Appendix**: method, sources, dates, the scan output summary, and the checks we could not do.

**Format**: deliver as a Docs artifact by default, so David can export it to PDF or Word. For Monthly reports with trend data, also build a dashboard artifact (read the **dataviz** skill first) or update the client's tracker sheet. Use a Slides deck only if the report will be presented in a meeting.

## Tone

- Lead with the number that matters most, then the detail. Be honest: say what isn't working and what to stop.
- Be specific: "Your homepage title is 'Home', which tells Google nothing; make it 'Accounting Firm in Kigali | FinMaster CPA'" beats "improve titles".
- Write for the owner, not an SEO: explain each term once, in a short clause.
- Describe problems as missed opportunities, constructively.
- Never present BLU Flamingo client work as BrandCraft's, and never mention BrandEcho or Spotfluence.

## Quality check before delivery

- Every score has a reason; every finding has evidence, a source label and a date.
- No figure is invented or estimated without the **Indicative** label.
- Names, URLs and competitor names are correct.
- Each action has an owner and is concrete enough to do.
- Prices quoted match the rate card (**brandcraft-pricing-finance**).
- The overall score came from `scripts/score.py`.
- The scan date, search location and tools are in the appendix.

## Hand-off

- Show David first. Nothing goes to a client or prospect without his yes.
- Save the scan JSON and the scorecard as the baseline for next month (in the client's folder in the "Brand Craft Inc" Drive folder, or the client's tracker sheet).
- Prospect: draft the cover message with **brandcraft-lead-replies**, log it with **brandcraft-crm** (Activity: "SEO report sent"), and if they want the work, price it with **brandcraft-pricing-finance** and pass it to **brandcraft-proposal-writer**.
- Client: put content and social actions into the content calendar through **brandcraft-social-posts** / **brandcraft-marketing-department**.
- BrandCraft's own site: add the actions to the Marketing Tracker.
