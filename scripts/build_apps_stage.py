#!/usr/bin/env python3
"""Renders the 2x Retina 4-iPhone Studio Showcase via Headless Google Chrome.

Outputs assets/apps-stage-dark.png and assets/apps-stage-light.png (2400x1000)
with native macOS SF Pro typography, multi-stop titanium bezels, realistic
studio elevation shadows, and self-contained sentence-case header.
"""

import base64
import io
import os
import shutil
import subprocess
import tempfile
import urllib.request
from PIL import Image, ImageDraw, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
ASSETS = os.path.join(ROOT, "assets")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

WT_URL = "https://raw.githubusercontent.com/Borisserz/WorkoutTracker/main/Screenshots/05_ai_coach.png"
WT_CACHE = "/tmp/app_candidates/wt/05_ai_coach.png"

APPS_DATA = [
    {
        "name": "WorkoutTracker",
        "meta": "AI Coach · Core ML · v2.0",
        "path": WT_CACHE,
        "crop": (100, 514, 659, 1650),
        "pad_bottom_bg": (0, 0, 0),
        "glow": "rgba(139, 92, 246, 0.22)",
        "lift": False,
        "add_island": False,
    },
    {
        "name": "FoodTracker",
        "meta": "AI Vision Scanner · v2.1",
        "path": "/Users/borisserzhanovich/projects/FoodTracker/Screenshots/AppStore/02_smart_scanner.png",
        "crop": (184, 720, 1136, 2652),
        "pad_bottom_bg": (10, 10, 13),
        "glow": "rgba(16, 185, 129, 0.22)",
        "lift": True,
        "add_island": False,
    },
    {
        "name": "FitRPG",
        "meta": "World Boss · Vision PvP · v2.1",
        "path": "/Users/borisserzhanovich/projects/rpg-fitness/marketing/app-store-screenshots/public/screenshots/apple/iphone/en/09-worldboss.png",
        "crop": None,
        "pad_bottom_bg": None,
        "glow": "rgba(240, 81, 56, 0.22)",
        "lift": True,
        "add_island": False,
    },
    {
        "name": "Yoga Coach",
        "meta": "Camera Pose Coach · Vision",
        "path": "/Users/borisserzhanovich/projects/Yoga1/docs/app-store-screenshots/iphone-6.9/08-pose-guide.png",
        "crop": (96, 516, 1224, 2796),
        "pad_bottom_bg": (3, 3, 6),
        "glow": "rgba(56, 189, 248, 0.22)",
        "lift": False,
        "add_island": False,
    },
]


def prepare_screen_data_uri(spec, target_w=340, target_h=736):
    if spec["path"] == WT_CACHE and not os.path.exists(spec["path"]):
        os.makedirs(os.path.dirname(spec["path"]), exist_ok=True)
        urllib.request.urlretrieve(WT_URL, spec["path"])

    im = Image.open(spec["path"]).convert("RGB")
    if spec["crop"] is not None:
        cropped = im.crop(spec["crop"])
        scaled_h = int(round(cropped.height * (target_w / cropped.width)))
        if scaled_h < target_h:
            resized = cropped.resize((target_w, scaled_h), Image.Resampling.LANCZOS)
            canvas = Image.new("RGB", (target_w, target_h), spec["pad_bottom_bg"] or (10, 10, 13))
            canvas.paste(resized, (0, 0))
            d = ImageDraw.Draw(canvas)
            # Only draw a synthetic home bar when the cropped poster lacks one near the bottom.
            if target_h - scaled_h > 22:
                ind_w = 114
                ix = (target_w - ind_w) // 2
                d.rounded_rectangle((ix, target_h - 14, ix + ind_w, target_h - 10), radius=2, fill=(210, 214, 222))
            screen = canvas
        else:
            screen = ImageOps.fit(cropped, (target_w, target_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    else:
        screen = ImageOps.fit(im, (target_w, target_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))

    buf = io.BytesIO()
    screen.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_html(theme, screens):
    is_dark = theme == "dark"
    outer_bg = "#0D1117" if is_dark else "#FFFFFF"
    card_bg = (
        "radial-gradient(ellipse at 50% 52%, #292A30 0%, #1F1F24 72%, #1B1B1F 100%)"
        if is_dark
        else "linear-gradient(180deg, #FFFFFF 0%, #F7F7F9 100%)"
    )
    card_border = "#3B3B41" if is_dark else "#D8D8DC"
    hdr_border = "#3B3B41" if is_dark else "#E1E1E5"
    title_col = "#DFDFE0" if is_dark else "#262626"
    sub_col = "#8E8E93" if is_dark else "#6E6E73"
    pill_bg = "rgba(240, 81, 56, 0.14)" if is_dark else "rgba(240, 81, 56, 0.10)"
    pill_col = "#FF7A62" if is_dark else "#D9381E"
    pill_border = "rgba(240, 81, 56, 0.32)" if is_dark else "rgba(240, 81, 56, 0.25)"
    rim_bg = (
        "linear-gradient(145deg, #646670 0%, #3A3B42 45%, #52545E 100%)"
        if is_dark
        else "linear-gradient(145deg, #9497A1 0%, #4E515C 48%, #6D707B 100%)"
    )
    phone_shadow = (
        "0 22px 42px -10px rgba(0,0,0,0.72), 0 4px 12px rgba(0,0,0,0.45)"
        if is_dark
        else "0 20px 38px -10px rgba(15,23,42,0.24), 0 4px 12px rgba(15,23,42,0.10)"
    )

    devices_html = []
    for item, uri in zip(APPS_DATA, screens):
        lift_cls = "lifted" if item["lift"] else ""
        island_html = '<div class="island"></div>' if item["add_island"] else ""
        glow_style = f"background: radial-gradient(circle, {item['glow']} 0%, rgba(0,0,0,0) 70%);"
        devices_html.append(f"""
        <div class="col {lift_cls}">
          <div class="glow" style="{glow_style}"></div>
          <div class="titanium">
            <div class="bezel">
              <img src="{uri}" alt="{item['name']}">
              {island_html}
              <div class="sheen"></div>
            </div>
          </div>
          <div class="app-name">{item['name']}</div>
          <div class="app-meta">{item['meta']}</div>
        </div>
        """)

    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 1200px; height: 496px; overflow: hidden;
  background: {outer_bg};
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", sans-serif;
  -webkit-font-smoothing: antialiased;
}}
.card {{
  width: 1200px; height: 496px;
  border-radius: 20px;
  background: {card_bg};
  border: 1.5px solid {card_border};
  padding: 20px 34px 22px;
  display: flex; flex-direction: column;
  overflow: hidden;
}}
.hdr {{
  display: flex; align-items: center; justify-content: space-between;
  padding-bottom: 14px;
  border-bottom: 1px solid {hdr_border};
}}
.hdr-left {{ display: flex; align-items: center; gap: 12px; }}
.hdr-title {{
  font-size: 20px; font-weight: 750; color: {title_col};
  letter-spacing: -0.02em;
}}
.hdr-pill {{
  font-size: 12px; font-weight: 650;
  color: {pill_col}; background: {pill_bg};
  border: 1px solid {pill_border};
  padding: 3px 10px; border-radius: 12px;
}}
.hdr-right {{
  font-size: 13.5px; font-weight: 500; color: {sub_col};
  letter-spacing: -0.005em;
}}
.stage {{
  flex: 1;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 24px;
  align-items: end;
  padding: 16px 10px 0;
}}
.col {{
  position: relative;
  display: flex; flex-direction: column; align-items: center;
}}
.col.lifted {{
  transform: translateY(-8px);
}}
.glow {{
  position: absolute;
  width: 240px; height: 280px;
  top: 40px; left: 50%; transform: translateX(-50%);
  pointer-events: none;
  z-index: 0;
}}
.titanium {{
  position: relative; z-index: 1;
  padding: 2.5px;
  border-radius: 30px;
  background: {rim_bg};
  box-shadow: {phone_shadow};
}}
.bezel {{
  position: relative;
  padding: 5.5px;
  border-radius: 27.5px;
  background: #0B0C0F;
}}
.bezel img {{
  display: block;
  width: 158px; height: 342px;
  border-radius: 22px;
  object-fit: cover;
}}
.island {{
  position: absolute;
  top: 11px; left: 50%; transform: translateX(-50%);
  width: 42px; height: 12px;
  border-radius: 6px;
  background: #060709;
}}
.sheen {{
  position: absolute; inset: 5.5px;
  border-radius: 22px;
  background: linear-gradient(135deg, rgba(255,255,255,0.08) 0%, rgba(255,255,255,0) 38%);
  pointer-events: none;
}}
.app-name {{
  position: relative; z-index: 1;
  margin-top: 12px;
  font-size: 15.5px; font-weight: 700; color: {title_col};
  letter-spacing: -0.015em;
}}
.app-meta {{
  position: relative; z-index: 1;
  margin-top: 2px;
  font-size: 12.5px; font-weight: 500; color: {sub_col};
}}
</style>
</head>
<body>
  <div class="card">
    <div class="hdr">
      <div class="hdr-left">
        <span class="hdr-title">Shipped on the App Store</span>
        <span class="hdr-pill">4 live iOS apps</span>
      </div>
      <div class="hdr-right">Swift 6 · SwiftUI · On-Device Vision · watchOS</div>
    </div>
    <div class="stage">
      {''.join(devices_html)}
    </div>
  </div>
</body>
</html>
"""


def main():
    os.makedirs(ASSETS, exist_ok=True)
    screens = [prepare_screen_data_uri(s) for s in APPS_DATA]
    tmp_dir = tempfile.mkdtemp(prefix="showcase_")
    try:
        for theme in ("dark", "light"):
            html_path = os.path.join(tmp_dir, f"stage_{theme}.html")
            raw_png = os.path.join(tmp_dir, f"raw_{theme}.png")
            with open(html_path, "w", encoding="utf-8") as fh:
                fh.write(build_html(theme, screens))
            subprocess.run(
                [
                    CHROME,
                    "--headless",
                    "--disable-gpu",
                    "--hide-scrollbars",
                    "--force-device-scale-factor=2",
                    "--window-size=1200,496",
                    f"--screenshot={raw_png}",
                    f"file://{html_path}",
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            im = Image.open(raw_png).convert("RGB")
            out_path = os.path.join(ASSETS, f"apps-stage-{theme}.png")
            im.save(out_path, format="PNG", optimize=True)
            kb = os.path.getsize(out_path) / 1024.0
            print(f"wrote {out_path} ({kb:.1f} KB, size={im.size})")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
