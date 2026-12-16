#!/usr/bin/env python3
"""Renders the static Obsidian Telemetry SVG assets for the profile README.

All output is pure, deterministic SVG with GitHub-safe CSS @keyframes motion
inside the hero. No external font fetches or script tags.
"""

import os

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

WIDTH = 1200

PALETTES = {
    "dark": {
        "bg": "#0D1117",
        "panel": "#131722",
        "panel_alt": "#1A2030",
        "border": "#242B3D",
        "text": "#F0F4F8",
        "muted": "#8B95A8",
        "subtle": "#5C667A",
        "accent": "#F05138",
        "accent_ai": "#2DD4BF",
        "live": "#34D399",
        "on_accent": "#FFFFFF",
    },
    "light": {
        "bg": "#FFFFFF",
        "panel": "#F6F8FA",
        "panel_alt": "#FFFFFF",
        "border": "#D8DEE4",
        "text": "#111827",
        "muted": "#4B5563",
        "subtle": "#6B7280",
        "accent": "#D94128",
        "accent_ai": "#0D9488",
        "live": "#059669",
        "on_accent": "#FFFFFF",
    },
}

SECTIONS = {
    "apps": ("Shipped on the App Store", "accent"),
    "systems": ("AI Systems & Open Source", "accent_ai"),
    "telemetry": ("Activity & 3D Landscape", "accent"),
    "stack": ("Stack", "accent_ai"),
    "contact": ("Contact", "accent"),
}

# NDA-safe production AI & backend systems + open-source prototip.
AI_SYSTEMS = [
    {
        "slug": "workbench",
        "name": "Grounded Analytics Workbench",
        "tag": "PROD",
        "accent_tag": True,
        "blurb": "Chat BI workbench: Fact Grounding, PDF/DOCX/PPTX, Postgres MCP.",
        "chips": "FastAPI \u00b7 React/TS \u00b7 Docker \u00b7 257+ tests \u00b7 31 ADRs",
    },
    {
        "slug": "idp",
        "name": "On-Prem Document AI & RAG",
        "tag": "PROD",
        "accent_tag": True,
        "blurb": "Office/PDF to RAG Markdown + scanned waybill OCR/VLM.",
        "chips": "Docling \u00b7 OpenCV \u00b7 TrOCR ONNX \u00b7 Qwen VLM \u00b7 226+ tests",
    },
    {
        "slug": "prototip",
        "name": "prototip \u2014 Multi-Tenant NL-to-SQL BI",
        "tag": "OSS",
        "accent_tag": False,
        "blurb": "Natural language to guarded ClickHouse SQL, charts & reports.",
        "chips": "ClickHouse \u00b7 LangGraph \u00b7 FastAPI \u00b7 React \u00b7 RAG",
    },
]

# Shipped App Store products. Kept exported for build_cards.py & unit tests.
APPS = [
    {
        "slug": "workouttracker",
        "name": "WorkoutTracker",
        "github": "https://github.com/Borisserz/WorkoutTracker",
        "store": "https://apps.apple.com/us/app/ai-workout-coach-gym-tracker/id6774895106",
        "blurb": "5.0 rated gym tracker: on-device CoreML/Vision, standalone watchOS & Gemini coach.",
        "chips": "Swift 6 \u00b7 Vision \u00b7 Core ML \u00b7 watchOS",
    },
    {
        "slug": "foodtracker",
        "name": "FoodTracker",
        "github": "https://github.com/Borisserz/FoodTracker",
        "store": "https://apps.apple.com/us/app/foodtracker-ai-macro-tracker/id6778506345",
        "blurb": "v2.1 (7 locales): Vertex AI meal scanning, VisionKit barcode & HealthKit sync.",
        "chips": "SwiftData \u00b7 Vertex AI \u00b7 HealthKit \u00b7 OAuth 2.0",
    },
    {
        "slug": "fitrpg",
        "name": "FitRPG",
        "github": "https://github.com/Borisserz/rpg-fitness",
        "store": "https://apps.apple.com/us/app/fitrpg-fitness-workout-rpg/id6785639478",
        "blurb": "v2.1 fitness RPG: camera rep tracking powers Firebase multiplayer PvP & raids.",
        "chips": "SwiftUI \u00b7 Vision Camera \u00b7 HealthKit \u00b7 Firebase",
    },
    {
        "slug": "yoga",
        "name": "Yoga Coach & relax",
        "github": "https://github.com/Borisserz/Yoga",
        "store": "https://apps.apple.com/us/app/yoga-coach-relax/id6795662863",
        "blurb": "Real-time Vision pose guidance, adaptive daily flows & mindful minutes.",
        "chips": "SwiftUI \u00b7 SwiftData \u00b7 VNHumanBodyPose \u00b7 Firebase",
    },
]

STACK = [
    ("AI & Backend", "accent_ai", [
        "Python", "FastAPI", "LLM / VLM", "RAG & IDP", "MCP",
        "PostgreSQL", "ClickHouse", "LangGraph", "Docker", "pytest",
    ]),
    ("Apple Platforms", "accent", [
        "Swift 6", "SwiftUI", "SwiftData", "UIKit", "HealthKit",
        "watchOS", "Core ML", "Vision", "WidgetKit", "ActivityKit", "Firebase",
    ]),
    ("Web & Tooling", "muted", [
        "TypeScript", "React", "Vite", "Playwright", "XeLaTeX",
        "GitHub Actions", "Xcode", "Figma",
    ]),
]

BADGES = [
    ("telegram", "Telegram", "accent_ai"),
    ("linkedin", "LinkedIn", "accent_ai"),
    ("appstore", "App Store", "accent"),
    ("email", "Email", "accent"),
]

CHIP_H = 38
CHIP_PAD = 13
CHIP_GAP = 8
CHIP_FONT = 17


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text_width(s, size):
    return len(s) * size * 0.53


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
    fill = p["accent"] if accent else p["panel_alt"]
    stroke = p["accent"] if accent else p["border"]
    color = p["on_accent"] if accent else p["text"]
    out = (
        '  <rect x="%d" y="%d" width="%d" height="%d" rx="10" fill="%s" stroke="%s"/>\n'
        '  <text x="%d" y="%d" font-family="%s" font-size="%g" fill="%s">%s</text>\n'
        % (x, y, w, CHIP_H, fill, stroke,
           x + CHIP_PAD, y + 25, SANS, CHIP_FONT, color, esc(label))
    )
    return out, w


def section_header(title, color_key, p, theme):
    height = 54
    grad_id = "hg-%s" % theme
    out = svg_open(height, title)
    out += (
        '  <defs>\n'
        '    <linearGradient id="%s" x1="0%%" y1="0%%" x2="100%%" y2="0%%">\n'
        '      <stop offset="0%%" stop-color="%s" stop-opacity="0.7"/>\n'
        '      <stop offset="35%%" stop-color="%s" stop-opacity="0.9"/>\n'
        '      <stop offset="100%%" stop-color="%s" stop-opacity="0"/>\n'
        '    </linearGradient>\n'
        '  </defs>\n'
        '  <path d="M4 15 L15 26 L4 37" fill="none" stroke="%s" stroke-width="3.5" '
        'stroke-linecap="round" stroke-linejoin="round"/>\n'
        '  <text x="28" y="34" font-family="%s" font-size="25" font-weight="700" '
        'letter-spacing="-0.3" fill="%s">%s</text>\n'
        '  <rect x="0" y="49" width="%d" height="1.5" fill="url(#%s)"/>\n'
        % (grad_id, p[color_key], p["border"], p["border"],
           p[color_key], SANS, p["text"], esc(title), WIDTH, grad_id)
    )
    out += "</svg>\n"
    return out


def hero_svg(theme, p):
    label = (
        "Boris Serzhanovich, AI Engineer and Native iOS Developer. "
        "4 live App Store apps, 184+ merged OSS PRs, 257+ AI tests, 31 ADRs."
    )
    glow_ai_op = "0.14" if theme == "dark" else "0.09"
    glow_cor_op = "0.12" if theme == "dark" else "0.08"
    grid_op = "0.35" if theme == "dark" else "0.45"

    metrics = [
        ("4", "App Store", p["accent"]),
        ("184+", "OSS PRs", p["accent_ai"]),
        ("257+", "AI Tests", p["text"]),
        ("31", "ADRs", p["text"]),
    ]

    inputs = [
        (626, 82, "Docs & BI", p["accent_ai"]),
        (626, 166, "PostgreSQL", p["accent_ai"]),
        (626, 250, "iPhone Vision", p["accent"]),
    ]

    flows = [
        ("M 762 106 C 789 106, 789 124, 816 124", "flow-teal", "0s"),
        ("M 762 190 C 789 190, 789 152, 816 152", "flow-teal", "-1.1s"),
        ("M 762 264 C 792 242, 788 168, 816 168", "flow-teal", "-2.0s"),
        ("M 762 278 C 789 278, 789 258, 816 258", "flow-coral", "-0.6s"),
        ("M 972 136 L 1024 136", "flow-teal", "-0.4s"),
        ("M 972 154 C 998 154, 998 242, 1024 242", "flow-coral", "-1.6s"),
        ("M 972 258 L 1024 258", "flow-coral", "-0.9s"),
    ]

    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 380" '
        'width="1200" height="380" role="img" aria-label="%s">' % esc(label),
        "  <title>Boris Serzhanovich \u2014 AI Engineer &amp; Native iOS Developer</title>",
        "  <style>",
        "    @keyframes pulseRing {",
        "      0%, 100% { transform: scale(1); opacity: 0.75; }",
        "      50% { transform: scale(1.85); opacity: 0; }",
        "    }",
        "    @keyframes flowDash {",
        "      from { stroke-dashoffset: 100; }",
        "      to { stroke-dashoffset: 0; }",
        "    }",
        "    @keyframes nodeBreath {",
        "      0%, 100% { opacity: 0.85; }",
        "      50% { opacity: 1; }",
        "    }",
        "    .live-ring { transform-box: fill-box; transform-origin: center; animation: pulseRing 2.6s ease-out infinite; }",
        "    .flow-teal { stroke: %s; stroke-width: 2.5; stroke-linecap: round; stroke-dasharray: 18 82; fill: none; animation: flowDash 2.8s linear infinite; }" % p["accent_ai"],
        "    .flow-coral { stroke: %s; stroke-width: 2.5; stroke-linecap: round; stroke-dasharray: 18 82; fill: none; animation: flowDash 3.1s linear infinite; }" % p["accent"],
        "    .engine-node { animation: nodeBreath 3.6s ease-in-out infinite; }",
        "  </style>",
        "  <defs>",
        '    <clipPath id="hero-clip"><rect x="1" y="1" width="1198" height="378" rx="18"/></clipPath>',
        '    <radialGradient id="glow-ai" cx="76%" cy="22%" r="48%">',
        '      <stop offset="0%%" stop-color="%s" stop-opacity="%s"/>' % (p["accent_ai"], glow_ai_op),
        '      <stop offset="100%%" stop-color="%s" stop-opacity="0"/>' % p["accent_ai"],
        "    </radialGradient>",
        '    <radialGradient id="glow-coral" cx="92%" cy="85%" r="45%">',
        '      <stop offset="0%%" stop-color="%s" stop-opacity="%s"/>' % (p["accent"], glow_cor_op),
        '      <stop offset="100%%" stop-color="%s" stop-opacity="0"/>' % p["accent"],
        "    </radialGradient>",
        '    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">',
        '      <circle cx="2" cy="2" r="1" fill="%s" fill-opacity="%s"/>' % (p["border"], grid_op),
        "    </pattern>",
        "  </defs>",
        '  <g clip-path="url(#hero-clip)">',
        '    <rect x="0" y="0" width="1200" height="380" fill="%s"/>' % p["panel"],
        '    <rect x="600" y="0" width="600" height="380" fill="url(#dots)"/>',
        '    <rect x="0" y="0" width="1200" height="380" fill="url(#glow-ai)"/>',
        '    <rect x="0" y="0" width="1200" height="380" fill="url(#glow-coral)"/>',
        '    <rect x="600" y="28" width="1" height="324" fill="%s"/>' % p["border"],
        # Left column: live status pill
        '    <rect x="44" y="34" width="356" height="32" rx="16" fill="%s" stroke="%s"/>' % (p["panel_alt"], p["border"]),
        '    <circle class="live-ring" cx="64" cy="50" r="5" fill="%s"/>' % p["live"],
        '    <circle cx="64" cy="50" r="4.5" fill="%s"/>' % p["live"],
        '    <text x="80" y="55" font-family="%s" font-size="13.5" font-weight="600" letter-spacing="1.2" fill="%s">MINSK, BY \u00b7 AI ENGINEER \u00b7 BSUIR \'27</text>' % (SANS, p["muted"]),
        # Left column: title & copy
        '    <text x="44" y="122" font-family="%s" font-size="46" font-weight="700" letter-spacing="-1.0" fill="%s">Boris Serzhanovich</text>' % (SANS, p["text"]),
        '    <text x="44" y="160" font-family="%s" font-size="22" font-weight="600">'
        '<tspan fill="%s">AI Engineer</tspan>'
        '<tspan fill="%s">  \u00b7  </tspan>'
        '<tspan fill="%s">Native iOS Developer</tspan></text>' % (SANS, p["accent_ai"], p["subtle"], p["accent"]),
        '    <text x="44" y="202" font-family="%s" font-size="18.5" fill="%s">Production grounded LLM, RAG &amp; MCP systems at work.</text>' % (SANS, p["muted"]),
        '    <text x="44" y="230" font-family="%s" font-size="18.5" fill="%s">4 live App Store apps &amp; 184+ merged OSS PRs after hours.</text>' % (SANS, p["muted"]),
    ]

    # Left column: 4 metric tiles
    mx = 44
    for val, lbl, col in metrics:
        out.extend([
            '    <rect x="%d" y="268" width="122" height="74" rx="12" fill="%s" stroke="%s"/>' % (mx, p["panel_alt"], p["border"]),
            '    <text x="%d" y="305" font-family="%s" font-size="28" font-weight="700" fill="%s">%s</text>' % (mx + 16, SANS, col, esc(val)),
            '    <text x="%d" y="328" font-family="%s" font-size="15" fill="%s">%s</text>' % (mx + 16, SANS, p["muted"], esc(lbl)),
        ])
        mx += 134

    # Right column: Live Dual-Track System Architecture
    out.append(
        '    <text x="626" y="54" font-family="%s" font-size="13.5" font-weight="600" letter-spacing="1.4" fill="%s">SYSTEM ARCHITECTURE \u00b7 LIVE FLOW</text>'
        % (MONO, p["subtle"])
    )

    # Static base connector rails
    for d_path, _, _ in flows:
        out.append('    <path d="%s" fill="none" stroke="%s" stroke-width="2" stroke-opacity="0.7"/>' % (d_path, p["border"]))

    # Animated signal dashes
    for d_path, cls, delay in flows:
        out.append(
            '    <path d="%s" pathLength="100" class="%s" style="animation-delay:%s"/>'
            % (d_path, cls, delay)
        )

    # Input nodes
    for ix, iy, ititle, dot_col in inputs:
        out.extend([
            '    <rect x="%d" y="%d" width="136" height="48" rx="11" fill="%s" stroke="%s"/>' % (ix, iy, p["panel_alt"], p["border"]),
            '    <circle cx="%d" cy="%d" r="4" fill="%s"/>' % (ix + 16, iy + 24, dot_col),
            '    <text x="%d" y="%d" font-family="%s" font-size="15.5" font-weight="600" fill="%s">%s</text>' % (ix + 28, iy + 29, SANS, p["text"], esc(ititle)),
        ])

    # Core Engine nodes
    out.extend([
        '    <g class="engine-node">',
        '      <rect x="816" y="98" width="156" height="82" rx="14" fill="%s" stroke="%s" stroke-width="1.5"/>' % (p["panel_alt"], p["accent_ai"]),
        '      <text x="894" y="134" text-anchor="middle" font-family="%s" font-size="19" font-weight="700" fill="%s">AI Engine</text>' % (SANS, p["text"]),
        '      <text x="894" y="159" text-anchor="middle" font-family="%s" font-size="13.5" fill="%s">RAG \u00b7 VLM \u00b7 MCP</text>' % (MONO, p["accent_ai"]),
        "    </g>",
        '    <g class="engine-node" style="animation-delay:-1.8s">',
        '      <rect x="816" y="216" width="156" height="82" rx="14" fill="%s" stroke="%s" stroke-width="1.5"/>' % (p["panel_alt"], p["accent"]),
        '      <text x="894" y="252" text-anchor="middle" font-family="%s" font-size="19" font-weight="700" fill="%s">Apple Engine</text>' % (SANS, p["text"]),
        '      <text x="894" y="277" text-anchor="middle" font-family="%s" font-size="13.5" fill="%s">Swift 6 \u00b7 CoreML</text>' % (MONO, p["accent"]),
        "    </g>",
    ])

    # Output nodes
    out.extend([
        '    <rect x="1024" y="106" width="142" height="66" rx="12" fill="%s" stroke="%s"/>' % (p["panel_alt"], p["border"]),
        '    <rect x="1024" y="106" width="5" height="66" rx="2.5" fill="%s"/>' % p["accent_ai"],
        '    <text x="1042" y="135" font-family="%s" font-size="17" font-weight="700" fill="%s">Enterprise AI</text>' % (SANS, p["text"]),
        '    <text x="1042" y="157" font-family="%s" font-size="14" fill="%s">Analytics &amp; IDP</text>' % (SANS, p["muted"]),

        '    <rect x="1024" y="224" width="142" height="66" rx="12" fill="%s" stroke="%s"/>' % (p["panel_alt"], p["border"]),
        '    <rect x="1024" y="224" width="5" height="66" rx="2.5" fill="%s"/>' % p["accent"],
        '    <text x="1042" y="253" font-family="%s" font-size="17" font-weight="700" fill="%s">App Store</text>' % (SANS, p["text"]),
        '    <text x="1042" y="275" font-family="%s" font-size="14" fill="%s">4 Live Apps</text>' % (SANS, p["muted"]),
    ])

    out.extend([
        "  </g>",
        '  <rect x="1" y="1" width="1198" height="378" rx="18" fill="none" stroke="%s"/>' % p["border"],
        "</svg>",
    ])
    return "\n".join(out) + "\n"


def stack_board(p):
    rows = []
    y = 20
    for group, dot_key, items in STACK:
        rows.append(("label", (group, dot_key, y + 14)))
        x = 24
        line = y + 28
        for item in items:
            w = chip_width(item)
            if x > 24 and x + w > WIDTH - 24:
                x = 24
                line += CHIP_H + CHIP_GAP
            rows.append(("chip", (x, line, item)))
            x += w + CHIP_GAP
        y = line + CHIP_H + 24

    height = y + 4
    summary = "; ".join("%s: %s" % (g, ", ".join(i)) for g, _, i in STACK)
    out = svg_open(height, summary)
    out += '  <rect x="0.5" y="0.5" width="%d" height="%d" rx="16" fill="%s" stroke="%s"/>\n' % (
        WIDTH - 1, height - 1, p["panel"], p["border"]
    )
    for kind, payload in rows:
        if kind == "label":
            group, dot_key, ly = payload
            out += '  <circle cx="30" cy="%d" r="4" fill="%s"/>\n' % (ly - 5, p[dot_key])
            out += (
                '  <text x="44" y="%d" font-family="%s" font-size="16" '
                'font-weight="700" letter-spacing="1.2" fill="%s">%s</text>\n'
                % (ly, SANS, p["muted"], esc(group.upper()))
            )
        else:
            cx, cy, item = payload
            block, _ = chip(cx, cy, item, p)
            out += block
    out += "</svg>\n"
    return out


def badge(label, dot_key, p):
    w = int(36 + 18 + text_width(label, CHIP_FONT))
    height = 44
    out = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
        'width="%d" height="%d" role="img" aria-label="%s">\n'
        % (w, height, w, height, esc(label))
    )
    out += (
        '  <rect x="0.5" y="0.5" width="%d" height="43" rx="11" fill="%s" stroke="%s"/>\n'
        % (w - 1, p["panel"], p["border"])
    )
    out += '  <circle cx="19" cy="22" r="4.5" fill="%s"/>\n' % p[dot_key]
    out += (
        '  <text x="33" y="29" font-family="%s" font-size="%d" font-weight="600" fill="%s">%s</text>\n'
        % (SANS, CHIP_FONT, p["text"], esc(label))
    )
    out += "</svg>\n"
    return out


def write(path, content):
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
        for slug, (title, color_key) in SECTIONS.items():
            write(os.path.join(assets, "sec-%s-%s.svg" % (slug, theme)),
                  section_header(title, color_key, p, theme))
        write(os.path.join(assets, "stack-%s.svg" % theme), stack_board(p))
        for slug, label, dot_key in BADGES:
            write(os.path.join(assets, "badge-%s-%s.svg" % (slug, theme)),
                  badge(label, dot_key, p))


if __name__ == "__main__":
    main()
