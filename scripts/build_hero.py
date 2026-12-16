#!/usr/bin/env python3
"""Builds the animated signature Hero GIFs (hero-dark.gif & hero-light.gif).

Pipeline:
1. Renders a 2x Retina (2400x800) base artboard in Headless Google Chrome so
   macOS SF Pro Display / SF Mono typography and CSS borders are razor-sharp.
2. Downsamples cleanly to 1200x400 with Lanczos.
3. Composites a choreographed 5.0s (20fps = 100 frames) pipeline telemetry loop
   with cubic ease-in-out signal comets, node illumination, live beacon pulse,
   and a 2.4s pixel-identical settled hold.
4. Encodes optimized GitHub-safe GIFs via ffmpeg palettegen/paletteuse.
"""

import math
import os
import shutil
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
ASSETS = os.path.join(ROOT, "assets")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FFMPEG = "/opt/homebrew/bin/ffmpeg"

W, H = 1200, 400
FPS = 20
DURATION = 5.0
FRAMES = int(FPS * DURATION)

# Exact coordinates (in 1200x400 space) matching the CSS console layout
NODES_AI = [
    (676, 102, 120, 64),   # Docs & SQL
    (824, 102, 144, 64),   # RAG · VLM · MCP
    (996, 102, 148, 64),   # Grounded AI
]
NODES_IOS = [
    (676, 196, 120, 64),   # Vision & Watch
    (824, 196, 144, 64),   # Swift 6 · CoreML
    (996, 196, 148, 64),   # App Store
]

TEAL = (45, 212, 191)
CORAL = (240, 81, 56)
EMERALD = (16, 185, 129)


def ease_in_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 3) / 2


def build_html(theme):
    is_dark = theme == "dark"
    outer_bg = "#0D1117" if is_dark else "#FFFFFF"
    card_bg = "linear-gradient(165deg, #121826 0%, #0E131F 100%)" if is_dark else "#FFFFFF"
    card_border = "#242E42" if is_dark else "#CBD5E1"
    title_col = "#F8FAFC" if is_dark else "#0F172A"
    sub_col = "#94A3B8" if is_dark else "#475569"
    muted_col = "#64748B" if is_dark else "#64748B"
    pill_bg = "#171F30" if is_dark else "#F1F5F9"
    pill_border = "#28344B" if is_dark else "#E2E8F0"
    divider_col = "#232D42" if is_dark else "#E2E8F0"
    coral_txt = "#F05138" if is_dark else "#E03E24"
    teal_txt = "#2DD4BF" if is_dark else "#0D9488"
    console_bg = "#0A0E17" if is_dark else "#0D1320"
    console_border = "#222C40" if is_dark else "#1E293B"

    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1200px; height: 400px; overflow: hidden;
  background: {outer_bg};
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", sans-serif;
  -webkit-font-smoothing: antialiased;
}}
.card {{
  position: relative;
  width: 1200px; height: 400px;
  border-radius: 20px;
  background: {card_bg};
  border: 1.5px solid {card_border};
  overflow: hidden;
}}
.left {{
  position: absolute;
  left: 44px; top: 36px; width: 564px; bottom: 34px;
}}
.status-pill {{
  display: inline-flex; align-items: center; gap: 10px;
  height: 30px; padding: 0 14px 0 28px;
  border-radius: 15px;
  background: {pill_bg};
  border: 1px solid {pill_border};
  font-size: 13px; font-weight: 600; color: {sub_col};
  letter-spacing: -0.01em;
}}
h1 {{
  margin-top: 22px;
  font-size: 48px; font-weight: 800;
  letter-spacing: -0.032em; line-height: 1.06;
  color: {title_col};
}}
.roles {{
  margin-top: 10px;
  font-size: 19px; font-weight: 650;
  letter-spacing: -0.015em;
}}
.roles .ai {{ color: {teal_txt}; }}
.roles .sep {{ color: {muted_col}; margin: 0 8px; font-weight: 400; }}
.roles .ios {{ color: {coral_txt}; }}
.bio {{
  margin-top: 16px;
  font-size: 16.5px; line-height: 1.5; font-weight: 450;
  color: {sub_col};
  max-width: 530px;
}}
.stats {{
  position: absolute;
  left: 0; bottom: 2px; right: 0;
  display: flex; align-items: flex-start; gap: 0;
  padding-top: 18px;
  border-top: 1px solid {divider_col};
}}
.stat {{
  flex: 1;
  padding-right: 14px;
}}
.stat + .stat {{
  padding-left: 18px;
  border-left: 1px solid {divider_col};
}}
.stat-val {{
  font-size: 28px; font-weight: 800;
  letter-spacing: -0.03em; line-height: 1.1;
  color: {title_col};
}}
.stat-val.coral {{ color: {coral_txt}; }}
.stat-val.teal {{ color: {teal_txt}; }}
.stat-lbl {{
  margin-top: 4px;
  font-size: 13px; font-weight: 500;
  color: {muted_col};
}}

/* Right Telemetry Console */
.console {{
  position: absolute;
  left: 650px; top: 24px; width: 522px; height: 352px;
  border-radius: 16px;
  background: {console_bg};
  border: 1px solid {console_border};
  box-shadow: inset 0 1px 0 rgba(255,255,255,0.06);
}}
.cbar {{
  height: 38px;
  padding: 0 16px;
  display: flex; align-items: center; justify-content: space-between;
  border-bottom: 1px solid #1B2436;
}}
.dots {{ display: flex; gap: 7px; }}
.dot {{ width: 10px; height: 10px; border-radius: 50%; }}
.ctitle {{
  font-family: "SF Mono", ui-monospace, Menlo, monospace;
  font-size: 11.5px; color: #7C8BA1; letter-spacing: 0.02em;
}}
.chealth {{
  font-family: "SF Mono", ui-monospace, Menlo, monospace;
  font-size: 11px; font-weight: 600; color: #10B981;
  background: rgba(16,185,129,0.12);
  border: 1px solid rgba(16,185,129,0.28);
  padding: 2px 8px; border-radius: 10px;
}}

/* Nodes positioned in exact card coordinates (console is at 650,24) */
.node {{
  position: absolute;
  border-radius: 11px;
  background: #131B2B;
  border: 1px solid #243049;
  padding: 11px 12px;
  display: flex; flex-direction: column; justify-content: center;
}}
.node-title {{
  font-size: 13.5px; font-weight: 700; color: #F1F5F9;
  letter-spacing: -0.01em; white-space: nowrap;
}}
.node-sub {{
  margin-top: 4px;
  font-family: "SF Mono", ui-monospace, Menlo, monospace;
  font-size: 10.8px; color: #8B9BB4; white-space: nowrap;
}}
.node.ai-core {{ border-color: rgba(45,212,191,0.42); background: linear-gradient(180deg, #13222E 0%, #121A2A 100%); }}
.node.ai-core .node-sub {{ color: #2DD4BF; }}
.node.ios-core {{ border-color: rgba(240,81,56,0.42); background: linear-gradient(180deg, #251820 0%, #121A2A 100%); }}
.node.ios-core .node-sub {{ color: #FF7A63; }}

.rail {{
  position: absolute;
  height: 2px;
  background: #23304A;
}}

.trace {{
  position: absolute;
  left: 26px; right: 28px; bottom: 20px; height: 68px;
  border-radius: 11px;
  background: #0F1624;
  border: 1px solid #1E293E;
  padding: 11px 14px;
}}
.trace-top {{
  display: flex; align-items: center; justify-content: space-between;
  font-family: "SF Mono", ui-monospace, Menlo, monospace;
  font-size: 11.5px;
}}
.cmd {{ color: #CBD5E1; }}
.cmd span {{ color: #2DD4BF; }}
.ok-tag {{ color: #10B981; font-weight: 600; font-size: 11px; }}
</style>
</head>
<body>
  <div class="card">
    <div class="left">
      <div class="status-pill">Minsk · BSUIR ’27 · Full-time &amp; Indie</div>
      <h1>Boris Serzhanovich</h1>
      <div class="roles">
        <span class="ai">Applied AI Engineer</span><span class="sep">/</span><span class="ios">Native iOS Developer</span>
      </div>
      <p class="bio">
        Building fact-grounded LLM workbenches, document OCR pipelines, and four native SwiftUI apps live on the App Store.
      </p>
      <div class="stats">
        <div class="stat">
          <div class="stat-val coral">4</div>
          <div class="stat-lbl">App Store apps</div>
        </div>
        <div class="stat">
          <div class="stat-val teal">184</div>
          <div class="stat-lbl">Merged OSS PRs</div>
        </div>
        <div class="stat">
          <div class="stat-val">480+</div>
          <div class="stat-lbl">Automated tests</div>
        </div>
        <div class="stat">
          <div class="stat-val">31</div>
          <div class="stat-lbl">System ADRs</div>
        </div>
      </div>
    </div>

    <div class="console">
      <div class="cbar">
        <div class="dots">
          <div class="dot" style="background:#FF5F57"></div>
          <div class="dot" style="background:#FEBC2E"></div>
          <div class="dot" style="background:#28C840"></div>
        </div>
        <div class="ctitle">production · architecture flow</div>
        <div class="chealth">● live</div>
      </div>

      <!-- Connector rails inside console (console offset: x-650, y-24) -->
      <div class="rail" style="left:146px; top:109px; width:28px;"></div>
      <div class="rail" style="left:318px; top:109px; width:28px;"></div>
      <div class="rail" style="left:146px; top:203px; width:28px;"></div>
      <div class="rail" style="left:318px; top:203px; width:28px;"></div>

      <!-- Track 1: AI (y_card=102 -> y_console=78) -->
      <div class="node" style="left:26px; top:78px; width:120px; height:64px;">
        <div class="node-title">Docs &amp; SQL</div>
        <div class="node-sub">PDF · BI · Postgres</div>
      </div>
      <div class="node ai-core" style="left:174px; top:78px; width:144px; height:64px;">
        <div class="node-title">RAG · VLM · MCP</div>
        <div class="node-sub">FastAPI · Docling</div>
      </div>
      <div class="node" style="left:346px; top:78px; width:148px; height:64px;">
        <div class="node-title">Grounded AI</div>
        <div class="node-sub">257+ tests · 0 leaks</div>
      </div>

      <!-- Track 2: iOS (y_card=196 -> y_console=172) -->
      <div class="node" style="left:26px; top:172px; width:120px; height:64px;">
        <div class="node-title">Vision &amp; Watch</div>
        <div class="node-sub">Camera · HealthKit</div>
      </div>
      <div class="node ios-core" style="left:174px; top:172px; width:144px; height:64px;">
        <div class="node-title">Swift 6 · CoreML</div>
        <div class="node-sub">Actors · SwiftData</div>
      </div>
      <div class="node" style="left:346px; top:172px; width:148px; height:64px;">
        <div class="node-title">App Store</div>
        <div class="node-sub">4 shipped releases</div>
      </div>

      <div class="trace">
        <div class="trace-top">
          <div class="cmd"><span>$</span> verify --fact-grounding --ios-release</div>
          <div class="ok-tag">✓ 100% verified</div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def render_base_png(theme, tmp_dir):
    html_path = os.path.join(tmp_dir, f"hero_{theme}.html")
    raw_png = os.path.join(tmp_dir, f"base_{theme}_2x.png")
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(build_html(theme))
    subprocess.run(
        [
            CHROME,
            "--headless",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            f"--window-size={W},{H}",
            f"--screenshot={raw_png}",
            f"file://{html_path}",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    im = Image.open(raw_png).convert("RGBA")
    if im.size != (W, H):
        im = im.resize((W, H), Image.Resampling.LANCZOS)
    return im


def draw_comet(overlay, x_head, y_center, color, nodes, trail_len=46, alpha_scale=1.0):
    if alpha_scale <= 0.01:
        return
    r, g, b = color
    comet_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    a_halo = int(130 * alpha_scale)
    gd.ellipse((x_head - 16, y_center - 10, x_head + 16, y_center + 10), fill=(r, g, b, a_halo))
    glow = glow.filter(ImageFilter.GaussianBlur(6))
    comet_layer.alpha_composite(glow)

    d = ImageDraw.Draw(comet_layer)
    steps = 12
    for i in range(steps):
        frac0 = i / steps
        frac1 = (i + 1) / steps
        sx0 = x_head - trail_len * (1.0 - frac0)
        sx1 = x_head - trail_len * (1.0 - frac1)
        seg_a = int(235 * (frac1 ** 1.6) * alpha_scale)
        d.line((sx0, y_center, sx1, y_center), fill=(r, g, b, seg_a), width=3)
    d.ellipse((x_head - 4, y_center - 4, x_head + 4, y_center + 4), fill=(255, 255, 255, int(250 * alpha_scale)))

    # Mask node interiors so the signal shoots across connector gaps & glows behind glass cards
    alpha = comet_layer.getchannel("A")
    ad = ImageDraw.Draw(alpha)
    for nx, ny, nw, nh in nodes:
        ad.rounded_rectangle((nx + 2, ny + 2, nx + nw - 2, ny + nh - 2), radius=10, fill=0)
    comet_layer.putalpha(alpha)
    overlay.alpha_composite(comet_layer)


def draw_node_highlight(overlay, rect, color, strength):
    if strength <= 0.02:
        return
    x, y, nw, nh = rect
    r, g, b = color
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle(
        (x - 2, y - 2, x + nw + 2, y + nh + 2),
        radius=13,
        outline=(r, g, b, int(130 * strength)),
        width=3,
    )
    glow = glow.filter(ImageFilter.GaussianBlur(4))
    overlay.alpha_composite(glow)

    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle(
        (x, y, x + nw, y + nh),
        radius=11,
        outline=(r, g, b, int(215 * strength)),
        width=2,
    )


def node_pulse(progress, center, width=0.26):
    dist = abs(progress - center)
    if dist > width:
        return 0.0
    return 0.5 * (1.0 + math.cos(math.pi * dist / width))


def compose_frame(base_im, frame_idx):
    t = frame_idx / FPS  # 0.0 .. 5.0s
    frame = base_im.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # 1. Left status pill live emerald dot (center at x=59, y=51)
    bx, by = 59, 51
    if t < 1.8:
        p = t / 1.8
        ring_r = 4.0 + 7.5 * ease_in_out_cubic(p)
        ring_a = int(170 * (1.0 - p))
        if ring_a > 4:
            d.ellipse((bx - ring_r, by - ring_r, bx + ring_r, by + ring_r), outline=(16, 185, 129, ring_a), width=2)
    d.ellipse((bx - 4, by - 4, bx + 4, by + 4), fill=(16, 185, 129, 255))

    # 2. Track A (Teal AI) & Track B (Coral iOS) motion
    # Active travel phase: 0.0s .. 1.7s, settled hold: 1.8s .. 4.3s, smooth reset: 4.3s .. 5.0s
    x_start, x_end = 690, 1126

    if t <= 1.65:
        p_ai = ease_in_out_cubic(t / 1.50)
        fade_ai = 1.0 if t < 1.35 else max(0.0, (1.65 - t) / 0.30)
        cx_ai = x_start + (x_end - x_start) * p_ai
        draw_node_highlight(ov, NODES_AI[0], TEAL, node_pulse(p_ai, 0.14))
        draw_node_highlight(ov, NODES_AI[1], TEAL, node_pulse(p_ai, 0.52))
        draw_comet(ov, cx_ai, 134, TEAL, NODES_AI, alpha_scale=fade_ai)

    if 0.18 <= t <= 1.85:
        p_ios = ease_in_out_cubic((t - 0.18) / 1.50)
        fade_ios = min(1.0, (t - 0.18) / 0.2) * (1.0 if t < 1.55 else max(0.0, (1.85 - t) / 0.30))
        cx_ios = x_start + (x_end - x_start) * p_ios
        draw_node_highlight(ov, NODES_IOS[0], CORAL, node_pulse(p_ios, 0.14))
        draw_node_highlight(ov, NODES_IOS[1], CORAL, node_pulse(p_ios, 0.52))
        draw_comet(ov, cx_ios, 228, CORAL, NODES_IOS, alpha_scale=fade_ios)

    # Destination output cards settle illuminated during the hold, then gently ease down
    if t < 1.15:
        out_ai_s = 0.0
    elif t < 1.60:
        out_ai_s = ease_in_out_cubic((t - 1.15) / 0.45)
    elif t <= 4.30:
        out_ai_s = 1.0  # pixel-identical hold!
    else:
        out_ai_s = 1.0 - ease_in_out_cubic((t - 4.30) / 0.70)

    if t < 1.33:
        out_ios_s = 0.0
    elif t < 1.78:
        out_ios_s = ease_in_out_cubic((t - 1.33) / 0.45)
    elif t <= 4.30:
        out_ios_s = 1.0  # pixel-identical hold!
    else:
        out_ios_s = 1.0 - ease_in_out_cubic((t - 4.30) / 0.70)

    draw_node_highlight(ov, NODES_AI[2], TEAL, out_ai_s * 0.9)
    draw_node_highlight(ov, NODES_IOS[2], CORAL, out_ios_s * 0.9)

    # 3. Bottom console verification progress bar (inside trace box: x=690..1130, y=340)
    bar_x, bar_y, bar_w, bar_h = 690, 337, 438, 6
    d.rounded_rectangle((bar_x, bar_y, bar_x + bar_w, bar_y + bar_h), radius=3, fill=(26, 36, 56, 255))

    if t <= 1.75:
        fill_frac = 0.18 + 0.82 * ease_in_out_cubic(t / 1.75)
    elif t <= 4.30:
        fill_frac = 1.0  # pixel-identical hold!
    else:
        fill_frac = 1.0 - 0.82 * ease_in_out_cubic((t - 4.30) / 0.70)

    fw = max(12, int(round(bar_w * fill_frac)))
    bar_col = EMERALD if fill_frac > 0.94 else TEAL
    d.rounded_rectangle((bar_x, bar_y, bar_x + fw, bar_y + bar_h), radius=3, fill=(*bar_col, 245))

    frame.alpha_composite(ov)
    return frame


def encode_gif(base_im, out_gif, tmp_dir, theme):
    frames_dir = os.path.join(tmp_dir, f"frames_{theme}")
    os.makedirs(frames_dir, exist_ok=True)
    for idx in range(FRAMES):
        im = compose_frame(base_im, idx)
        # Flatten onto theme outer bg so GIF has clean anti-aliased corners
        bg_rgb = (13, 17, 23) if theme == "dark" else (255, 255, 255)
        flat = Image.new("RGB", (W, H), bg_rgb)
        flat.paste(im, (0, 0), im)
        flat.save(os.path.join(frames_dir, f"frame_{idx:03d}.png"), format="PNG")

    pattern = os.path.join(frames_dir, "frame_%03d.png")
    vf = (
        "split[s0][s1];"
        "[s0]palettegen=max_colors=256:stats_mode=full:reserve_transparent=0[p];"
        "[s1][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle"
    )
    subprocess.run(
        [FFMPEG, "-y", "-framerate", str(FPS), "-i", pattern, "-vf", vf, out_gif],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    kb = os.path.getsize(out_gif) / 1024.0
    print(f"wrote {out_gif} ({kb:.1f} KB)")


def main():
    os.makedirs(ASSETS, exist_ok=True)
    tmp_dir = tempfile.mkdtemp(prefix="hero_gif_")
    try:
        for theme in ("dark", "light"):
            base_im = render_base_png(theme, tmp_dir)
            out_gif = os.path.join(ASSETS, f"hero-{theme}.gif")
            encode_gif(base_im, out_gif, tmp_dir, theme)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
