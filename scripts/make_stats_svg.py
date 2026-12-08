"""Generate stats-en.svg and stats-fr.svg: activity figures + languages I write.

Usage (from the repo root):  python scripts/make_stats_svg.py
Reads data/contributions.json (fetch_contributions.py) and data/languages.json
(fetch_languages.py). The heatmap already shows the total and the streaks, so this
card shows what it does not: active days, best day, busiest weekday, languages.
"""
import json
from collections import Counter
from datetime import date

from term import BLUE, BORDER, GREEN, MUTED, ORANGE, PANEL, PURPLE, TEXT, esc, window

# GitHub linguist colors
LANG_COLORS = {
    "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Python": "#3572A5", "Dart": "#00B4AB",
    "PLpgSQL": "#336790", "Java": "#b07219", "Go": "#00ADD8", "Rust": "#dea584", "PHP": "#4F5D95",
}
OTHER_COLOR = "#6e7681"

T = {
    "en": {
        "cmd": "echlouchi@github:~$ ./stats.sh",
        "activity": "activity · last 12 months", "langs": "languages · {n} repos",
        "active": "active days", "best": "best day", "weekday": "busiest day", "avg": "per active day",
        "days": ["Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays", "Saturdays", "Sundays"],
        "months": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "other": "Other", "commits": "contribs",
    },
    "fr": {
        "cmd": "echlouchi@github:~$ ./stats.sh",
        "activity": "activité · 12 derniers mois", "langs": "langages · {n} dépôts",
        "active": "jours actifs", "best": "meilleur jour", "weekday": "jour le plus actif", "avg": "par jour actif",
        "days": ["lundis", "mardis", "mercredis", "jeudis", "vendredis", "samedis", "dimanches"],
        "months": ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."],
        "other": "Autres", "commits": "contribs",
    },
}

W, H = 860, 190
PAD = 16
TOP = 34
PANEL_W = (W - 2 * PAD - 12) // 2
PANEL_H = H - TOP - PAD


def activity(data):
    days = [d for d in data.get("days", []) if d.get("count", 0) > 0]
    active = len(days)
    total = sum(d["count"] for d in days)
    by_wd = Counter()
    for d in days:
        by_wd[date.fromisoformat(d["date"]).weekday()] += d["count"]
    best = data.get("best_day") or {}
    return {
        "active": active,
        "avg": total / active if active else 0,
        "weekday": by_wd.most_common(1)[0][0] if by_wd else None,
        "best_date": best.get("date"),
        "best_count": best.get("count", 0),
    }


def fmt_date(iso, lang):
    d = date.fromisoformat(iso)
    m = T[lang]["months"][d.month - 1]
    return f"{m} {d.day}, {d.year}" if lang == "en" else f"{d.day} {m} {d.year}"


def build(lang, contrib, langs):
    t = T[lang]
    a = activity(contrib)
    body = []

    # Left panel: four figures
    x0, y0 = PAD, TOP
    body += [f'  <g class="in" style="animation-delay:.15s">',
             f'    <rect x="{x0}" y="{y0}" width="{PANEL_W}" height="{PANEL_H}" rx="8" fill="{PANEL}" stroke="{BORDER}"/>',
             f'    <text x="{x0 + 16}" y="{y0 + 22}" font-size="10.5" fill="{MUTED}">{esc(t["activity"])}</text>']
    figures = [
        (str(a["active"]), t["active"], GREEN),
        (f'{a["avg"]:.1f}', t["avg"], BLUE),
        (str(a["best_count"]), f'{t["best"]} · {fmt_date(a["best_date"], lang)}' if a["best_date"] else t["best"], ORANGE),
        (t["days"][a["weekday"]] if a["weekday"] is not None else "-", t["weekday"], PURPLE),
    ]
    col_w = (PANEL_W - 32) / 2
    for i, (val, label, c) in enumerate(figures):
        fx = x0 + 16 + (i % 2) * col_w
        fy = y0 + 58 + (i // 2) * 56
        size = 22 if len(val) <= 6 else 17
        body.append(f'    <text x="{fx:.1f}" y="{fy}" font-size="{size}" font-weight="bold" fill="{c}">{esc(val)}</text>')
        body.append(f'    <text x="{fx:.1f}" y="{fy + 18}" font-size="10.5" fill="{MUTED}">{esc(label)}</text>')
    body.append("  </g>")

    # Right panel: stacked bar + legend
    x1 = PAD + PANEL_W + 12
    items = langs.get("languages", [])
    top = items[:4]
    rest = sum(l["share"] for l in items[4:])
    if rest > 0.005:
        top = top + [{"name": t["other"], "share": rest}]
    body += [f'  <g class="in" style="animation-delay:.3s">',
             f'    <rect x="{x1}" y="{y0}" width="{PANEL_W}" height="{PANEL_H}" rx="8" fill="{PANEL}" stroke="{BORDER}"/>',
             f'    <text x="{x1 + 16}" y="{y0 + 22}" font-size="10.5" fill="{MUTED}">{esc(t["langs"].format(n=langs.get("repos", 0)))}</text>',
             f'    <clipPath id="bar"><rect x="{x1 + 16}" y="{y0 + 36}" width="{PANEL_W - 32}" height="10" rx="5"/></clipPath>',
             '    <g clip-path="url(#bar)">']
    bx = x1 + 16
    bar_w = PANEL_W - 32
    for l in top:
        w = bar_w * l["share"]
        c = LANG_COLORS.get(l["name"], OTHER_COLOR)
        body.append(f'      <rect x="{bx:.1f}" y="{y0 + 36}" width="{w + 0.5:.1f}" height="10" fill="{c}"/>')
        bx += w
    body.append("    </g>")
    for i, l in enumerate(top):
        lx = x1 + 16 + (i % 2) * (bar_w / 2)
        ly = y0 + 74 + (i // 2) * 24
        c = LANG_COLORS.get(l["name"], OTHER_COLOR)
        body.append(f'    <circle cx="{lx + 5:.1f}" cy="{ly - 4}" r="5" fill="{c}"/>')
        body.append(f'    <text x="{lx + 16:.1f}" y="{ly}" font-size="12" fill="{TEXT}">{esc(l["name"])}'
                    f'<tspan fill="{MUTED}"> {l["share"] * 100:.1f}%</tspan></text>')
    body.append("  </g>")
    return window(W, H, t["cmd"], body)


if __name__ == "__main__":
    with open("data/contributions.json", encoding="utf-8") as f:
        contrib = json.load(f)
    try:
        with open("data/languages.json", encoding="utf-8") as f:
            langs = json.load(f)
    except FileNotFoundError:
        langs = {}
    for lang in ("en", "fr"):
        with open(f"stats-{lang}.svg", "w", encoding="utf-8") as f:
            f.write(build(lang, contrib, langs))
        print(f"stats-{lang}.svg")
