# BrandCraft SEO Intelligence (Claude skill)

Scans a business's online presence and produces scored SEO & digital-marketing reports.

**Modules:** Technical & On-page · Traffic & Market · Local SEO · Content · Ads · Social media · Backlinks & Authority · AI Search & SERP features

**Report levels:** Quick Scan · Focused Report · Full SEO & Marketing Report · Monthly Performance Report

```
brandcraft-seo-intelligence/
├── .claude-plugin/plugin.json
└── skills/brandcraft-seo-intelligence/
    ├── SKILL.md                 # workflow, evidence rules, scoring, report, hand-offs
    ├── references/              # one playbook per module + keywords, KPIs, sectors, template
    ├── ui/seo-studio.html       # interface: multi-client workspace, domain overview, 11 tools, report export
    └── scripts/
        ├── seo_scan.py          # technical/on-page crawler (stdlib only), JSON + Markdown, month-over-month compare
        └── score.py             # weighted overall score + scorecard table
```

Interface: open `skills/brandcraft-seo-intelligence/ui/seo-studio.html` in any browser (works offline except for fonts). Domain overview with AI-search and SEO cards, site audit, keywords, backlinks, AI visibility, Search Console import, local, content, ads, social, competitor comparison and scorecard/report.

Quick test:

```bash
python3 skills/brandcraft-seo-intelligence/scripts/seo_scan.py https://example.com --pages 10 --check-links 20 --out scan.json
python3 skills/brandcraft-seo-intelligence/scripts/score.py technical=3 traffic=na local=2 content=3 authority=1 ai=2 ads=2 social=3
```

To install: add this plugin folder to your Claude plugin marketplace / organisation plugins, or copy `skills/brandcraft-seo-intelligence/` into `~/.claude/skills/`.
