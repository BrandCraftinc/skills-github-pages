#!/usr/bin/env python3
"""Compute the BrandCraft overall SEO & Marketing score (0-100) from module scores.

Usage:
    python3 score.py technical=3 traffic=2 local=1 content=3 authority=1 ai=2 ads=na social=3
    python3 score.py ... --previous technical=2 local=1 ...   (adds change arrows)

Use 'na' for a module that was not checked; its weight is spread over the others.
"""
import sys

WEIGHTS = {"technical": 15, "traffic": 10, "local": 15, "content": 15,
           "authority": 10, "ai": 10, "ads": 10, "social": 15}
LABELS = {"technical": "Technical & On-page", "traffic": "Traffic & Market", "local": "Local SEO",
          "content": "Content", "authority": "Backlinks & Authority", "ai": "AI Search & SERP",
          "ads": "Ads", "social": "Social media"}


def parse(args):
    out = {}
    for a in args:
        k, _, v = a.partition("=")
        k = k.strip().lower()
        if k not in WEIGHTS:
            sys.exit(f"Unknown module '{k}'. Use: {', '.join(WEIGHTS)}")
        if v.strip().lower() in ("na", "n/a", "none", ""):
            out[k] = None
        else:
            s = float(v)
            if not 0 <= s <= 5:
                sys.exit(f"{k}: score must be 0-5")
            out[k] = s
    return out


def overall(scores):
    used = {k: WEIGHTS[k] for k, v in scores.items() if v is not None}
    if not used:
        return None, {}
    total_w = sum(used.values())
    eff = {k: w * 100 / total_w for k, w in used.items()}
    return round(sum(scores[k] / 5 * eff[k] for k in used)), eff


def light(s):
    return "—" if s is None else ("🔴" if s <= 2 else "🟠" if s < 4 else "🟢")


def overall_light(t):
    return "—" if t is None else ("🔴" if t < 50 else "🟠" if t < 75 else "🟢")


def main():
    argv = sys.argv[1:]
    prev_args = []
    if "--previous" in argv:
        i = argv.index("--previous")
        argv, prev_args = argv[:i], argv[i + 1:]
    cur = parse(argv)
    prev = parse(prev_args) if prev_args else {}
    total, eff = overall(cur)
    ptotal, _ = overall(prev) if prev else (None, {})
    print("| Module | Weight | Score | | Last |")
    print("|---|---|---|---|---|")
    for k in WEIGHTS:
        s, p = cur.get(k), prev.get(k)
        w = f"{eff[k]:.0f}%" if k in eff else "not checked"
        arrow = ""
        if s is not None and p is not None:
            arrow = "▲" if s > p else "▼" if s < p else "●"
        print(f"| {LABELS[k]} | {w} | {'—' if s is None else f'{s:g}/5'} | {light(s)} | "
              f"{'' if p is None else f'{p:g}/5 {arrow}'} |")
    line = f"| **Overall** | 100% | **{total}/100** | {overall_light(total)} |"
    if ptotal is not None and total is not None:
        d = total - ptotal
        line += f" {ptotal}/100 {'▲' if d > 0 else '▼' if d < 0 else '●'} {d:+d} |"
    else:
        line += " |"
    print(line)
    missing = [LABELS[k] for k in WEIGHTS if cur.get(k) is None]
    if missing:
        print(f"\nNot checked (weight redistributed): {', '.join(missing)}")


if __name__ == "__main__":
    main()
