#!/usr/bin/env python3
"""Renders the static branded SVG assets for the profile README.

Static means "does not depend on GitHub data": section headers, status chips,
the stack board and the contact badges. The data-driven cards live in
build_cards.py. Both share the palette defined here so the two halves of the
page cannot drift apart.

Output is deliberately ASCII-only: non-ASCII literals have been mangled by
tooling in the past, which silently breaks the SVG for every reader.
"""

import os

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

WIDTH = 1200
ACCENT = "#F05138"

PALETTES = {
    "dark": {
        "text": "#DFDFE0",
        "muted": "#8E8E93",
        "panel": "#2C2C31",
        "border": "#3B3B41",
        "accent": ACCENT,
        "on_accent": "#FFFFFF",
    },
    "light": {
        "text": "#262626",
        "muted": "#6E6E73",
        "panel": "#F0F0F3",
        "border": "#D8D8DC",
        "accent": ACCENT,
        "on_accent": "#FFFFFF",
    },
}

SECTIONS = {
    "ai": "AI & Backend Systems",
    "apps": "Shipped iOS Apps",
    "open-source": "Open Source",
    "activity": "Activity",
    "stack": "Stack",
    "contact": "Contact",
}

HERO_THEMES = {
    "dark": {
        "bg": "#1F1F24",
        "preview_bg": "#1B1B1F",
        "titlebar": "#292A30",
        "border": "#3B3B41",
        "gutter": "#4C4C52",
        "text": "#DFDFE0",
        "muted": "#8E8E93",
        "kw": "#FF7AB2",
        "type": "#6BDFFF",
        "str": "#FF8170",
        "phone_bg": "#1F1F24",
        "phone_border": "#48484E",
        "notch": "#000000",
        "pill_bg": "#2C2C31",
    },
    "light": {
        "bg": "#FFFFFF",
        "preview_bg": "#F7F7F9",
        "titlebar": "#F2F2F4",
        "border": "#D8D8DC",
        "gutter": "#B4B4B8",
        "text": "#262626",
        "muted": "#6E6E73",
        "kw": "#9B2393",
        "type": "#0B4F79",
        "str": "#C41A16",
        "phone_bg": "#FFFFFF",
        "phone_border": "#C7C7CC",
        "notch": "#1C1C1E",
        "pill_bg": "#F0F0F3",
    },
}

# NDA-safe production AI & backend systems + open-source prototip.
AI_SYSTEMS = [
    {
        "slug": "workbench",
        "name": "Grounded Analytics Workbench",
        "tag": "Production",
        "accent_tag": True,
        "blurb": "Chat-first enterprise BI workbench: strict Fact Grounding, read-only Postgres MCP agent, PDF/DOCX/PPTX & Mermaid.",
        "chips": "FastAPI \u00b7 React / TypeScript \u00b7 MCP \u00b7 Docker Compose \u00b7 257+ tests",
    },
    {
        "slug": "idp",
        "name": "On-Prem Document Intelligence & RAG",
        "tag": "Production",
        "accent_tag": True,
        "blurb": "Office/PDF to canonical RAG Markdown (226+ tests) + hybrid layout, OCR & VLM extraction for scanned waybills.",
        "chips": "Python \u00b7 Docling \u00b7 OpenCV \u00b7 TrOCR ONNX \u00b7 Qwen VLM",
    },
    {
        "slug": "prototip",
        "name": "prototip \u2014 Multi-Tenant NL-to-SQL BI",
        "tag": "Open Source",
        "accent_tag": False,
        "blurb": "Natural language to guarded SQL on ClickHouse with interactive charts, dashboards, and automated reports.",
        "chips": "ClickHouse \u00b7 LangGraph \u00b7 FastAPI \u00b7 React \u00b7 RAG",
    },
]

# Shipped App Store products. Store IDs are App Store numeric ids.
APPS = [
    {
        "slug": "workouttracker",
        "name": "WorkoutTracker",
        "github": "https://github.com/Borisserz/WorkoutTracker",
        "store": "https://apps.apple.com/us/app/ai-workout-coach-gym-tracker/id6774895106",
        "blurb": "5-star gym tracker: on-device CoreML/Vision rep counting, standalone watchOS, HealthKit CNS & Gemini coach.",
        "chips": "Swift 6 \u00b7 Vision \u00b7 Core ML \u00b7 Live Activities \u00b7 watchOS",
    },
    {
        "slug": "foodtracker",
        "name": "FoodTracker",
        "github": "https://github.com/Borisserz/FoodTracker",
        "store": "https://apps.apple.com/us/app/foodtracker-ai-macro-tracker/id6778506345",
        "blurb": "v2.1 (7 locales): Vertex AI meal/menu scanning, VisionKit barcode, HealthKit & App Group sync.",
        "chips": "SwiftData \u00b7 Vertex AI \u00b7 HealthKit \u00b7 OAuth 2.0",
    },
    {
        "slug": "fitrpg",
        "name": "FitRPG",
        "github": "https://github.com/Borisserz/rpg-fitness",
        "store": "https://apps.apple.com/us/app/fitrpg-fitness-workout-rpg/id6785639478",
        "blurb": "v2.1 fitness RPG: on-device camera rep tracking powers Firebase multiplayer Arena PvP, clans & raids.",
        "chips": "SwiftUI \u00b7 Vision Camera \u00b7 HealthKit \u00b7 Firebase",
    },
    {
        "slug": "yoga",
        "name": "Yoga Coach & relax",
        "github": "https://github.com/Borisserz/Yoga",
        "store": "https://apps.apple.com/us/app/yoga-coach-relax/id6795662863",
        "blurb": "Real-time Vision pose guidance, adaptive daily flows, breath work & HealthKit mindful minutes.",
        "chips": "SwiftUI \u00b7 SwiftData \u00b7 VNHumanBodyPose \u00b7 Firebase",
    },
]

STATUS = [
    ("Minsk, BY", False),
    ("AI Engineer", True),
    ("4 App Store Apps", True),
    ("184+ OSS PRs", False),
    ("BSUIR '27", False),
]

# Every entry below is backed by code in production or public repositories.
STACK = [
    ("AI & Backend", ["Python", "FastAPI", "LLM / VLM", "RAG & IDP", "MCP",
                      "PostgreSQL", "ClickHouse", "LangGraph", "Docker", "pytest"]),
    ("Apple Platforms", ["Swift 6", "SwiftUI", "SwiftData", "UIKit", "HealthKit",
                         "watchOS", "Core ML", "Vision", "WidgetKit", "ActivityKit",
                         "Firebase"]),
    ("Web & Tooling", ["TypeScript", "React", "Vite", "Playwright", "XeLaTeX",
                       "GitHub Actions", "Xcode", "Figma"]),
]

BADGES = [
    ("telegram", "Telegram"),
    ("linkedin", "LinkedIn"),
    ("appstore", "App Store"),
    ("email", "Email"),
]

CHIP_H = 40
CHIP_PAD = 18
CHIP_GAP = 10
CHIP_FONT = 20


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text_width(s, size):
    """Approximate advance width for the system sans stack.

    Deliberately generous: an overestimate leaves a chip slightly roomy, an
    underestimate clips the label.
    """
    return len(s) * size * 0.52


def chip_width(label):
    return int(CHIP_PAD * 2 + text_width(label, CHIP_FONT))


def svg_open(height, label):
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
        'width="%d" height="%d" role="img" aria-label="%s">\n'
        % (WIDTH, height, WIDTH, height, esc(label))
    )


def chip(x, y, label, p, accent=False):
    w = chip_width(label)
    fill = p["accent"] if accent else p["panel"]
    stroke = p["accent"] if accent else p["border"]
    color = p["on_accent"] if accent else p["text"]
    out = (
        '  <rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s" stroke="%s"/>\n'
        '  <text x="%d" y="%d" font-family="%s" font-size="%d" fill="%s">%s</text>\n'
        % (x, y, w, CHIP_H, fill, stroke,
           x + CHIP_PAD, y + 26, SANS, CHIP_FONT, color, esc(label))
    )
    return out, w


def section_header(title, p):
    height = 58
    out = svg_open(height, title)
    out += ('  <path d="M6 16 L18 28 L6 40" fill="none" stroke="%s" stroke-width="4.5" '
            'stroke-linecap="round" stroke-linejoin="round"/>\n' % p["accent"])
    out += ('  <text x="34" y="38" font-family="%s" font-size="30" font-weight="600" '
            'fill="%s">%s</text>\n' % (SANS, p["text"], esc(title)))
    out += '  <rect x="0" y="53" width="%d" height="1" fill="%s"/>\n' % (WIDTH, p["border"])
    out += "</svg>\n"
    return out


def hero_svg(theme, p):
    t = HERO_THEMES[theme]
    label = (
        "Boris Serzhanovich, AI Engineer and Native iOS Developer. "
        "Xcode editor declaring an Engineer profile next to a preview of "
        "WorkoutTracker, FoodTracker, FitRPG, Yoga Coach and AI systems."
    )
    code_lines = [
        (72, '<tspan fill="%s">struct</tspan> <tspan fill="%s">Boris</tspan>: <tspan fill="%s">Engineer</tspan> {' % (t["kw"], t["type"], t["type"])),
        (114, '<tspan fill="%s">let</tspan> role  = [<tspan fill="%s">"AI Engineer"</tspan>, <tspan fill="%s">"Native iOS"</tspan>]' % (t["kw"], t["str"], t["str"])),
        (114, '<tspan fill="%s">let</tspan> base  = <tspan fill="%s">"Minsk \u00b7 BSUIR \'27"</tspan>' % (t["kw"], t["str"])),
        (114, '<tspan fill="%s">let</tspan> ai    = [.llmAgents, .ragIdp, .mcp]' % t["kw"]),
        (114, '<tspan fill="%s">let</tspan> apple = [.swiftUI, .vision, .watchOS]' % t["kw"]),
        (114, ""),
        (114, '<tspan fill="%s">var</tspan> body: <tspan fill="%s">some</tspan> <tspan fill="%s">Portfolio</tspan> {' % (t["kw"], t["kw"], t["type"])),
        (156, '<tspan fill="%s">Shipped</tspan>(apps: 4, ossPRs: 184)' % t["type"]),
        (114, "}"),
        (72, "}"),
    ]
    pills = [
        (820, 254, "WorkoutTracker"),
        (962, 254, "FoodTracker"),
        (820, 302, "FitRPG"),
        (962, 302, "Yoga Coach"),
    ]

    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 420" '
        'width="1200" height="420" role="img" aria-label="%s">' % esc(label),
        "  <title>Boris Serzhanovich \u2014 AI Engineer &amp; Native iOS Developer</title>",
        "  <defs>",
        '    <clipPath id="window">',
        '      <rect x="1" y="1" width="1198" height="418" rx="16"/>',
        "    </clipPath>",
        "  </defs>",
        '  <g clip-path="url(#window)">',
        '    <rect x="0" y="0" width="1200" height="420" fill="%s"/>' % t["bg"],
        '    <rect x="712" y="48" width="488" height="372" fill="%s"/>' % t["preview_bg"],
        '    <rect x="712" y="48" width="1" height="372" fill="%s"/>' % t["border"],
        '    <rect x="0" y="0" width="1200" height="48" fill="%s"/>' % t["titlebar"],
        '    <rect x="0" y="47" width="1200" height="1" fill="%s"/>' % t["border"],
        '    <circle cx="28" cy="24" r="7" fill="#FF5F57"/>',
        '    <circle cx="52" cy="24" r="7" fill="#FEBC2E"/>',
        '    <circle cx="76" cy="24" r="7" fill="#28C840"/>',
        '    <rect x="100" y="13" width="22" height="22" rx="6" fill="%s"/>' % p["accent"],
        '    <path d="M107 18.5 L113 24 L107 29.5" fill="none" stroke="#FFFFFF" '
        'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
        '    <text x="134" y="31" font-family="%s" font-size="20" fill="%s">Boris.swift</text>' % (SANS, t["text"]),
        '    <text x="1176" y="31" text-anchor="end" font-family="%s" font-size="18" '
        'fill="%s">AI Engineering \u00b7 Native iOS \u00b7 Swift 6 \u00b7 Python</text>' % (SANS, t["muted"]),
        '    <g font-family="%s" font-size="17" fill="%s" text-anchor="end">' % (MONO, t["gutter"]),
    ]
    for idx in range(1, 11):
        out.append('      <text x="48" y="%d">%d</text>' % (104 + (idx - 1) * 31, idx))
    out.append("    </g>")
    out.append('    <g font-family="%s" font-size="22" fill="%s">' % (MONO, t["text"]))
    for idx, (x_pos, content) in enumerate(code_lines):
        if content:
            out.append('      <text x="%d" y="%d">%s</text>' % (x_pos, 104 + idx * 31, content))
    out.extend([
        "    </g>",
        '    <text x="736" y="74" font-family="%s" font-size="18" letter-spacing="1.6" fill="%s">PREVIEW</text>' % (SANS, t["muted"]),
        '    <rect x="800" y="88" width="312" height="312" rx="34" fill="%s" stroke="%s"/>' % (t["phone_bg"], t["phone_border"]),
        '    <rect x="912" y="102" width="88" height="12" rx="6" fill="%s"/>' % t["notch"],
        '    <circle cx="956" cy="148" r="26" fill="%s"/>' % p["accent"],
        '    <text x="956" y="158" text-anchor="middle" font-family="%s" font-size="26" font-weight="600" fill="#FFFFFF">B</text>' % SANS,
        '    <text x="956" y="198" text-anchor="middle" font-family="%s" font-size="23" font-weight="600" fill="%s">Boris Serzhanovich</text>' % (SANS, t["text"]),
        '    <text x="956" y="222" text-anchor="middle" font-family="%s" font-size="16" fill="%s">AI Engineer \u00b7 Native iOS</text>' % (SANS, t["muted"]),
        '    <rect x="820" y="238" width="272" height="1" fill="%s"/>' % t["border"],
        '    <g font-family="%s" font-size="14" fill="%s">' % (SANS, t["text"]),
    ])
    for px, py, title in pills:
        out.extend([
            '      <rect x="%d" y="%d" width="130" height="38" rx="9" fill="%s"/>' % (px, py, t["pill_bg"]),
            '      <circle cx="%d" cy="%d" r="3.5" fill="%s"/>' % (px + 13, py + 19, p["accent"]),
            '      <text x="%d" y="%d">%s</text>' % (px + 24, py + 24, esc(title)),
        ])
    out.extend([
        '      <rect x="820" y="350" width="272" height="36" rx="9" fill="%s" stroke="%s"/>' % (t["pill_bg"], p["accent"]),
        '      <text x="956" y="373" text-anchor="middle" font-size="15" font-weight="600" fill="%s">AI Systems \u00b7 184+ OSS PRs</text>' % t["text"],
        "    </g>",
        "  </g>",
        '  <rect x="1" y="1" width="1198" height="418" rx="16" fill="none" stroke="%s"/>' % t["border"],
        "</svg>",
    ])
    return "\n".join(out) + "\n"


def ai_card_svg(item, p):
    height = 98
    tag_color = p["accent"] if item.get("accent_tag") else p["muted"]
    body = (
        '  <rect x="0" y="0" width="%d" height="90" rx="14" fill="%s" stroke="%s"/>\n'
        '  <rect x="18" y="20" width="5" height="50" rx="2.5" fill="%s"/>\n'
        '  <text x="38" y="32" font-family="%s" font-size="22" font-weight="600" fill="%s">%s</text>\n'
        '  <text x="38" y="54" font-family="%s" font-size="16" fill="%s">%s</text>\n'
        '  <text x="38" y="75" font-family="%s" font-size="16" fill="%s">%s</text>\n'
        '  <text x="%d" y="32" text-anchor="end" font-family="%s" font-size="16" font-weight="600" fill="%s">%s</text>\n'
        % (WIDTH, p["panel"], p["border"],
           p["accent"] if item.get("accent_tag") else p["muted"],
           SANS, p["text"], esc(item["name"]),
           SANS, p["muted"], esc(item["chips"]),
           SANS, p["text"], esc(item["blurb"]),
           WIDTH - 24, SANS, tag_color, esc(item["tag"]))
    )
    return (
        svg_open(height, "%s. %s" % (item["name"], item["blurb"]))
        + body
        + "</svg>\n"
    )


def status_bar(p):
    height = CHIP_H + 8
    out = svg_open(height, "Minsk, BY. AI Engineer. 4 App Store Apps. 184+ OSS PRs. BSUIR 2027.")
    x = 0
    for label, accent in STATUS:
        block, w = chip(x, 4, label, p, accent)
        out += block
        x += w + CHIP_GAP
    out += "</svg>\n"
    return out


def stack_board(p):
    rows = []  # (kind, payload) laid out before we know the total height
    y = 0
    for group, items in STACK:
        rows.append(("label", (group, y + 14)))
        x = 0
        line = y + 26
        for item in items:
            w = chip_width(item)
            if x and x + w > WIDTH:
                x = 0
                line += CHIP_H + CHIP_GAP
            rows.append(("chip", (x, line, item)))
            x += w + CHIP_GAP
        y = line + CHIP_H + 22

    summary = "; ".join("%s: %s" % (g, ", ".join(i)) for g, i in STACK)
    out = svg_open(y, summary)
    for kind, payload in rows:
        if kind == "label":
            group, ly = payload
            out += ('  <text x="0" y="%d" font-family="%s" font-size="18" '
                    'font-weight="600" letter-spacing="1.4" fill="%s">%s</text>\n'
                    % (ly, SANS, p["muted"], esc(group)))
        else:
            cx, cy, item = payload
            block, _ = chip(cx, cy, item, p)
            out += block
    out += "</svg>\n"
    return out


def badge(label, p):
    w = int(32 + 16 + text_width(label, CHIP_FONT))
    height = 44
    out = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
           'width="%d" height="%d" role="img" aria-label="%s">\n'
           % (w, height, w, height, esc(label)))
    out += ('  <rect x="0.5" y="0.5" width="%d" height="43" rx="11" fill="%s" stroke="%s"/>\n'
            % (w - 1, p["panel"], p["border"]))
    out += '  <circle cx="18" cy="22" r="4" fill="%s"/>\n' % p["accent"]
    out += ('  <text x="32" y="29" font-family="%s" font-size="%d" fill="%s">%s</text>\n'
            % (SANS, CHIP_FONT, p["text"], esc(label)))
    out += "</svg>\n"
    return out


def write(path, content):
    # Unicode is fine in SVG; control characters are what break GitHub's parser.
    if any(ord(c) < 32 and c not in "\n\t\r" for c in content):
        raise ValueError("control characters in %s" % path)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print("wrote %s" % path)


def main():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir)
    assets = os.path.join(root, "assets")
    os.makedirs(assets, exist_ok=True)

    for theme, p in PALETTES.items():
        write(os.path.join(assets, "hero-%s.svg" % theme), hero_svg(theme, p))
        for slug, title in SECTIONS.items():
            write(os.path.join(assets, "sec-%s-%s.svg" % (slug, theme)),
                  section_header(title, p))
        for item in AI_SYSTEMS:
            write(os.path.join(assets, "ai-%s-%s.svg" % (item["slug"], theme)),
                  ai_card_svg(item, p))
        write(os.path.join(assets, "status-%s.svg" % theme), status_bar(p))
        write(os.path.join(assets, "stack-%s.svg" % theme), stack_board(p))
        for slug, label in BADGES:
            write(os.path.join(assets, "badge-%s-%s.svg" % (slug, theme)),
                  badge(label, p))


if __name__ == "__main__":
    main()
