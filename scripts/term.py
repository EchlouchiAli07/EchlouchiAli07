"""Shared look of the profile cards: a dark terminal window, GitHub's dark palette."""
import html

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

BG = "#0d1117"
PANEL = "#161b22"
BORDER = "#30363d"
TEXT = "#c9d1d9"
MUTED = "#8b949e"
BLUE = "#58a6ff"
GREEN = "#7ee787"
PURPLE = "#d2a8ff"
ORANGE = "#ffa657"
CYAN = "#79c0ff"


def esc(s):
    return html.escape(str(s), quote=False)


def window(width, height, title, body, extra_css=""):
    """Wrap `body` (list of SVG lines) in a terminal window with a title bar."""
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        "  <style>",
        f"    text{{font-family:{MONO}}}",
        f"    .title{{font-size:11px;fill:{MUTED}}}",
        "    .in{opacity:0;animation:in .45s ease-out forwards}",
        "    @keyframes in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}",
        extra_css,
        "  </style>",
        f'  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>',
        '  <circle cx="15" cy="14" r="4.5" fill="#ff5f56"/>',
        '  <circle cx="28" cy="14" r="4.5" fill="#ffbd2e"/>',
        '  <circle cx="41" cy="14" r="4.5" fill="#27c93f"/>',
        f'  <text x="{width // 2}" y="18" text-anchor="middle" class="title">{esc(title)}</text>',
        *body,
        "</svg>",
        "",
    ])
