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
    ├── ui/report-builder.html   # interface: score modules, load scans, action plan, copy report
    └── scripts/
        ├── seo_scan.py          # technical/on-page crawler (stdlib only), JSON + Markdown, month-over-month compare
        └── score.py             # weighted overall score + scorecard table
```

Interface: open `skills/brandcraft-seo-intelligence/ui/report-builder.html` in any browser (works offline except for fonts).

Quick test:

```bash
python3 skills/brandcraft-seo-intelligence/scripts/seo_scan.py https://example.com --pages 10 --check-links 20 --out scan.json
python3 skills/brandcraft-seo-intelligence/scripts/score.py technical=3 traffic=na local=2 content=3 authority=1 ai=2 ads=2 social=3
```

To install: add this plugin folder to your Claude plugin marketplace / organisation plugins, or copy `skills/brandcraft-seo-intelligence/` into `~/.claude/skills/`.
