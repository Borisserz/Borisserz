#!/usr/bin/env python3
"""Renders static Studio Editorial SVG assets (Stack board & uniform 36px Pills).

Pure Python stdlib so GitHub Actions (ubuntu-latest) runs it in <0.1s with
zero external dependencies. Uses proportional per-glyph advance widths so
chips and pills have balanced horizontal padding.
"""

import os

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

WIDTH = 1200

PALETTES = {
    "dark": {
        "bg": "#0D1117",
        "panel": "#101521",
        "panel_alt": "#151D2E",
        "border": "#242E42",
        "divider": "#1F293D",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "subtle": "#64748B",
        "accent": "#F05138",
        "accent_ai": "#2DD4BF",
        "live": "#10B981",
        "on_accent": "#FFFFFF",
    },
    "light": {
        "bg": "#FFFFFF",
        "panel": "#FFFFFF",
        "panel_alt": "#F8FAFC",
        "border": "#CBD5E1",
        "divider": "#E2E8F0",
        "text": "#0F172A",
        "muted": "#475569",
        "subtle": "#64748B",
        "accent": "#E03E24",
        "accent_ai": "#0D9488",
        "live": "#059669",
        "on_accent": "#FFFFFF",
    },
}

# NDA-safe production AI & backend systems + open-source prototip.
AI_SYSTEMS = [
    {
        "slug": "workbench",
        "name": "Grounded Analytics Workbench",
        "tag": "Production",
        "accent_tag": True,
        "blurb": "Chat BI workspace: Fact Grounding, PDF/DOCX/PPTX & Postgres MCP.",
        "chips": "FastAPI \u00b7 React/TS \u00b7 Docker \u00b7 257+ tests \u00b7 31 ADRs",
    },
    {
        "slug": "idp",
        "name": "On-Prem Document AI & RAG",
        "tag": "Production",
        "accent_tag": True,
        "blurb": "Office/PDF to canonical RAG Markdown + scanned waybill OCR/VLM.",
        "chips": "Docling \u00b7 OpenCV \u00b7 TrOCR ONNX \u00b7 Qwen VLM \u00b7 226+ tests",
    },
    {
        "slug": "prototip",
        "name": "prototip \u2014 Multi-Tenant NL-to-SQL BI",
        "tag": "Open Source",
        "accent_tag": False,
        "blurb": "Natural language to guarded ClickHouse SQL, interactive charts & reports.",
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

APP_PILLS = [
    ("pill-workouttracker", "WorkoutTracker", "App Store", "accent"),
    ("pill-foodtracker", "FoodTracker", "App Store", "accent"),
    ("pill-fitrpg", "FitRPG", "App Store", "accent"),
    ("pill-yoga", "Yoga Coach", "App Store", "accent"),
]

REPO_PILLS = [
    ("pill-prototip", "prototip", "NL-to-SQL BI", "accent_ai"),
    ("pill-interview", "iOS Interview", "458 Q&A", "accent"),
    ("pill-onebusaway", "OneBusAway", "77 PRs", "accent"),
    ("pill-allprs", "All External PRs", "184+", "accent_ai"),
]

BADGES = [
    ("badge-telegram", "Telegram", "@borisserz", "accent_ai"),
    ("badge-linkedin", "LinkedIn", "Profile", "accent_ai"),
    ("badge-appstore", "App Store", "4 Apps", "accent"),
    ("badge-email", "Email", "Contact", "accent"),
]

CHIP_H = 36
CHIP_PAD = 14
CHIP_GAP = 8
CHIP_FONT = 16

_NARROW = set("iIl!.,:;'| ")
_SEMI_NARROW = set("ftjr()[]{}-/\u00b7")
_WIDE = set("mwMWGOQ@%&+\u2197")
_UPPER = set("ABCDEFHKLNPRSTUVXYZ")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text_width(s, size, bold=False):
    total = 0.0
    for ch in s:
        if ch in _NARROW:
            total += 0.27
        elif ch in _SEMI_NARROW:
            total += 0.36
        elif ch in _WIDE:
            total += 0.79
        elif ch in _UPPER:
            total += 0.63
        else:
            total += 0.53
    if bold:
        total *= 1.04
    return total * size


def chip_width(label):
    return int(round(CHIP_PAD * 2 + text_width(label, CHIP_FONT)))


def svg_open(height, label, title=None):
    t = title or label
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
        'width="%d" height="%d" role="img" aria-label="%s">\n'
        '  <title>%s</title>\n'
        % (WIDTH, height, WIDTH, height, esc(label), esc(t))
    )


def chip(x, y, label, p):
    w = chip_width(label)
    out = (
        '  <rect x="%d" y="%d" width="%d" height="%d" rx="9" fill="%s" stroke="%s"/>\n'
        '  <text x="%d" y="%d" text-anchor="middle" font-family="%s" font-size="%d" '
        'font-weight="500" fill="%s">%s</text>\n'
        % (x, y, w, CHIP_H, p["panel_alt"], p["divider"],
           x + w // 2, y + 23, SANS, CHIP_FONT, p["text"], esc(label))
    )
    return out, w


def stack_board(p):
    rows = []
    y = 74
    for group, dot_key, items in STACK:
        rows.append(("label", (group, dot_key, y + 14)))
        x = 32
        line = y + 26
        for item in items:
            w = chip_width(item)
            if x > 32 and x + w > WIDTH - 32:
                x = 32
                line += CHIP_H + CHIP_GAP
            rows.append(("chip", (x, line, item)))
            x += w + CHIP_GAP
        y = line + CHIP_H + 20

    height = y + 10
    summary = "; ".join("%s: %s" % (g, ", ".join(i)) for g, _, i in STACK)
    out = svg_open(height, summary, title="Technical Stack")
    out += (
        '  <rect x="0.75" y="0.75" width="%.1f" height="%.1f" rx="20" '
        'fill="%s" stroke="%s" stroke-width="1.5"/>\n'
        % (WIDTH - 1.5, height - 1.5, p["panel"], p["border"])
    )
    out += (
        '  <text x="32" y="39" font-family="%s" font-size="20" font-weight="750" '
        'letter-spacing="-0.3" fill="%s">Technical Stack</text>\n'
        '  <text x="%d" y="39" text-anchor="end" font-family="%s" font-size="13.5" '
        'font-weight="500" fill="%s">Production languages, frameworks &amp; tooling</text>\n'
        '  <rect x="32" y="54" width="%d" height="1" fill="%s"/>\n'
        % (SANS, p["text"], WIDTH - 32, SANS, p["muted"], WIDTH - 64, p["divider"])
    )

    for kind, payload in rows:
        if kind == "label":
            group, dot_key, ly = payload
            out += '  <circle cx="37" cy="%d" r="4" fill="%s"/>\n' % (ly - 5, p[dot_key])
            out += (
                '  <text x="49" y="%d" font-family="%s" font-size="14" '
                'font-weight="700" fill="%s">%s</text>\n'
                % (ly, SANS, p["muted"], esc(group))
            )
        else:
            cx, cy, item = payload
            block, _ = chip(cx, cy, item, p)
            out += block
    out += "</svg>\n"
    return out


def pill_svg(label, meta, dot_key, p):
    height = 36
    font_main = 13.5
    font_meta = 12.5
    w_main = text_width(label, font_main, bold=True)
    w_meta = text_width(meta + " \u2197", font_meta, bold=False)
    # Layout: [14px pad] [dot 7px] [8px] [label] [8px] [·] [8px] [meta ↗] [15px pad]
    x_dot = 16
    x_main = 28
    x_sep = int(round(x_main + w_main + 7))
    x_meta = x_sep + 9
    total_w = int(round(x_meta + w_meta + 16))

    full_title = "%s (%s)" % (label, meta)
    out = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
        'width="%d" height="%d" role="img" aria-label="%s">\n'
        '  <title>%s</title>\n'
        '  <rect x="0.75" y="0.75" width="%.1f" height="%.1f" rx="18" '
        'fill="%s" stroke="%s" stroke-width="1.25"/>\n'
        '  <circle cx="%d" cy="18" r="3.5" fill="%s"/>\n'
        '  <text x="%d" y="22.5" font-family="%s" font-size="%.1f" font-weight="650" fill="%s">%s</text>\n'
        '  <text x="%d" y="22.5" font-family="%s" font-size="12" fill="%s">\u00b7</text>\n'
        '  <text x="%d" y="22.5" font-family="%s" font-size="%.1f" font-weight="500" fill="%s">%s \u2197</text>\n'
        '</svg>\n'
        % (total_w, height, total_w, height, esc(full_title), esc(full_title),
           total_w - 1.5, height - 1.5, p["panel"], p["border"],
           x_dot, p[dot_key],
           x_main, SANS, font_main, p["text"], esc(label),
           x_sep, SANS, p["subtle"],
           x_meta, SANS, font_meta, p["muted"], esc(meta))
    )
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
        write(os.path.join(assets, "stack-%s.svg" % theme), stack_board(p))
        for slug, label, meta, dot_key in APP_PILLS + REPO_PILLS + BADGES:
            write(os.path.join(assets, "%s-%s.svg" % (slug, theme)),
                  pill_svg(label, meta, dot_key, p))


if __name__ == "__main__":
    main()
