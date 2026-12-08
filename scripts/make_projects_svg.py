"""Generate projects-en.svg and projects-fr.svg: four project cards in a terminal window.

Usage (from the repo root):  python scripts/make_projects_svg.py
The texts come from the portfolio (echal.netlify.app, section Projects).
"""
import textwrap

from term import BORDER, CYAN, GREEN, MUTED, ORANGE, PANEL, PURPLE, TEXT, esc, window

PROJECTS = [
    {
        "color": PURPLE, "year": 2026, "title": "EnergyAI",
        "en": ("AI & NLP", "Smart customer request management",
               "SaaS for energy providers that automates customer requests with a hybrid AI "
               "(CamemBERT NLP + Random Forest). Processing under 50 ms, PDF generation and e-signature."),
        "fr": ("IA & NLP", "Gestion intelligente des demandes clients",
               "SaaS pour fournisseurs d'énergie qui automatise le traitement des demandes avec une IA "
               "hybride (CamemBERT + Random Forest). Traitement < 50 ms, PDF et signature."),
        "tags": ["Python", "CamemBERT", "Random Forest", "FastAPI", "React"],
    },
    {
        "color": CYAN, "year": 2026,
        "en": ("IoT & Microservices", "Smart City IoT platform",
               "Real-time collection and monitoring of connected sensors over MQTT and RabbitMQ, "
               "with a live metrics dashboard and containerized microservices."),
        "fr": ("IoT & Microservices", "Plateforme IoT Smart City",
               "Collecte et supervision en temps réel de capteurs connectés via MQTT et RabbitMQ, "
               "avec tableau de bord des métriques et microservices conteneurisés."),
        "tags": ["FastAPI", "MQTT", "RabbitMQ", "Docker", "React"],
    },
    {
        "color": GREEN, "year": 2025,
        "en": ("AI & Full-Stack · PFA", "Learning platform + AI chatbot",
               "LLM-based chatbot that guides learners in real time, with personalized learning "
               "paths and interaction analytics. Final-year project."),
        "fr": ("IA & Full-Stack · PFA", "Plateforme d'apprentissage + chatbot",
               "Chatbot à base de LLM qui accompagne les apprenants en temps réel, avec parcours "
               "personnalisé et analyse des interactions. Projet de fin d'année."),
        "tags": ["MongoDB", "Express", "React", "Node.js", "OpenRouter"],
    },
    {
        "color": ORANGE, "year": 2026,
        "en": ("Data Mining", "Market basket analysis",
               "Association rule mining with the Apriori algorithm on a restaurant's sales, "
               "presented in a Power BI dashboard."),
        "fr": ("Data Mining", "Analyse du panier d'achat",
               "Extraction de règles d'association avec l'algorithme Apriori sur les ventes d'un "
               "restaurant, restituées dans un tableau de bord Power BI."),
        "tags": ["Python", "Pandas", "Apriori", "Power BI"],
    },
]

UI = {
    "en": {"cmd": "echlouchi@github:~$ ls ~/projects", "more": "→ more on echal.netlify.app"},
    "fr": {"cmd": "echlouchi@github:~$ ls ~/projets", "more": "→ la suite sur echal.netlify.app"},
}

W = 860
PAD = 16
GAP = 12
CARD_W = (W - 2 * PAD - GAP) // 2
CARD_H = 156
TOP = 34


def card(x, y, i, p, lang, delay):
    cat, title, desc = p[lang]
    title = p.get("title") or title
    sub = p[lang][1] if p.get("title") else None
    c = p["color"]
    out = [f'  <g class="in" style="animation-delay:{delay:.2f}s">',
           f'    <rect x="{x}" y="{y}" width="{CARD_W}" height="{CARD_H}" rx="8" fill="{PANEL}" stroke="{BORDER}"/>',
           f'    <rect x="{x}" y="{y + 12}" width="3" height="34" rx="1.5" fill="{c}"/>',
           f'    <text x="{x + 16}" y="{y + 22}" font-size="10.5" fill="{c}">P/0{i + 1} · {esc(cat)} · {p["year"]}</text>',
           f'    <text x="{x + 16}" y="{y + 42}" font-size="15" font-weight="bold" fill="{TEXT}">{esc(title)}</text>']
    ty = y + 62
    if sub:
        out.append(f'    <text x="{x + 16}" y="{ty}" font-size="11" fill="{MUTED}">{esc(sub)}</text>')
        ty += 18
    max_chars = int((CARD_W - 32) / (10.5 * 0.6))
    lines = textwrap.wrap(desc, max_chars)[: 3 if sub else 4]
    for ln in lines:
        out.append(f'    <text x="{x + 16}" y="{ty}" font-size="10.5" fill="{TEXT}" opacity=".85">{esc(ln)}</text>')
        ty += 15
    # tags as chips along the bottom
    tx, chip_y = x + 16, y + CARD_H - 26
    for t in p["tags"]:
        tw = len(t) * 10 * 0.6 + 14
        if tx + tw > x + CARD_W - 12:
            break
        out.append(f'    <rect x="{tx:.1f}" y="{chip_y}" width="{tw:.1f}" height="17" rx="8.5" fill="none" stroke="{c}" stroke-opacity=".55"/>')
        out.append(f'    <text x="{tx + tw / 2:.1f}" y="{chip_y + 12}" font-size="10" fill="{c}" text-anchor="middle">{esc(t)}</text>')
        tx += tw + 6
    out.append("  </g>")
    return out


def build(lang):
    body = []
    for i, p in enumerate(PROJECTS):
        x = PAD + (i % 2) * (CARD_W + GAP)
        y = TOP + (i // 2) * (CARD_H + GAP)
        body += card(x, y, i, p, lang, 0.15 + i * 0.12)
    h = TOP + 2 * CARD_H + GAP + 34
    body.append(f'  <text x="{W - PAD}" y="{h - 14}" font-size="11" fill="{MUTED}" text-anchor="end" '
                f'class="in" style="animation-delay:.7s">{esc(UI[lang]["more"])}</text>')
    return window(W, h, UI[lang]["cmd"], body)


if __name__ == "__main__":
    for lang in ("en", "fr"):
        with open(f"projects-{lang}.svg", "w", encoding="utf-8") as f:
            f.write(build(lang))
        print(f"projects-{lang}.svg")
