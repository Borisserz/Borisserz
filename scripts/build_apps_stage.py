#!/usr/bin/env python3
"""Builds the 2x Retina 4-iPhone Titanium showcase stage (dark & light PNGs).

Inputs are the four shipped App Store product screenshots. Output files live in
assets/apps-stage-dark.png and assets/apps-stage-light.png (2400x940).
"""

import os
import urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
ASSETS = os.path.join(ROOT, "assets")

STAGE_W = 2400
STAGE_H = 940

WT_URL = "https://raw.githubusercontent.com/Borisserz/WorkoutTracker/main/Screenshots/04_muscle_recovery.png"
WT_CACHE = "/tmp/check_WT_muscle.png"

SCREENS = [
    {
        "name": "WorkoutTracker",
        "subtitle": "5.0 Rated  \u00b7  Core ML  \u00b7  watchOS",
        "path": WT_CACHE,
        "crop_wt": True,
        "glow": (52, 211, 153),
        "lift": 0,
    },
    {
        "name": "FoodTracker",
        "subtitle": "v2.1  \u00b7  7 Locales  \u00b7  Vertex AI",
        "path": "/Users/borisserzhanovich/projects/FoodTracker/Screenshots/1_home.png",
        "crop_wt": False,
        "glow": (240, 81, 56),
        "lift": 16,
    },
    {
        "name": "FitRPG",
        "subtitle": "v2.1  \u00b7  Vision PvP  \u00b7  Firebase",
        "path": "/Users/borisserzhanovich/projects/rpg-fitness/marketing/app-store-screenshots/public/screenshots/apple/iphone/en/04-arena.png",
        "crop_wt": False,
        "glow": (45, 212, 191),
        "lift": 16,
    },
    {
        "name": "Yoga Coach",
        "subtitle": "Real-time Pose  \u00b7  SwiftData",
        "path": "/Users/borisserzhanovich/projects/Yoga1/docs/qa-screenshots/11_today_after_icons.png",
        "crop_wt": False,
        "glow": (34, 211, 238),
        "lift": 0,
    },
]

THEMES = {
    "dark": {
        "bg": (13, 17, 23, 0),
        "panel": (19, 23, 34, 255),
        "border": (36, 43, 61, 255),
        "text": (240, 244, 248, 255),
        "muted": (139, 149, 168, 255),
        "accent": (240, 81, 56, 255),
        "ti_outer": (78, 86, 104, 255),
        "ti_inner": (38, 42, 54, 255),
        "bezel": (12, 13, 16, 255),
        "shadow_alpha": 135,
        "glow_alpha": 42,
    },
    "light": {
        "bg": (255, 255, 255, 0),
        "panel": (246, 248, 250, 255),
        "border": (216, 222, 228, 255),
        "text": (17, 24, 39, 255),
        "muted": (75, 85, 99, 255),
        "accent": (217, 65, 40, 255),
        "ti_outer": (162, 170, 182, 255),
        "ti_inner": (110, 118, 130, 255),
        "bezel": (18, 20, 24, 255),
        "shadow_alpha": 58,
        "glow_alpha": 26,
    },
}


def load_font(size, bold=False):
    candidates = [
        ("/System/Library/Fonts/HelveticaNeue.ttc", 1 if bold else 0),
        ("/System/Library/Fonts/Supplemental/PTSans.ttc", 4 if bold else 0),
        ("/System/Library/Fonts/SFNS.ttf", 0),
    ]
    for path, idx in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size, index=idx)
            except Exception:
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    continue
    return ImageFont.load_default()


def rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return mask


def prepare_wt_screen(path, target_w, target_h):
    if not os.path.exists(path):
        urllib.request.urlretrieve(WT_URL, path)
    im = Image.open(path).convert("RGB")
    # Inner screen bounds verified from 759x1650 marketing mockup: x=80..679, y=508..1650
    cropped = im.crop((80, 508, 679, 1650))
    scaled_h = int(round(cropped.height * (target_w / cropped.width)))
    resized = cropped.resize((target_w, scaled_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (target_w, target_h), (12, 13, 16))
    canvas.paste(resized, (0, 0))
    # Subtle bottom gradient blend into OLED frame
    return canvas


def prepare_screen(spec, target_w, target_h):
    if spec["crop_wt"]:
        return prepare_wt_screen(spec["path"], target_w, target_h)
    im = Image.open(spec["path"]).convert("RGB")
    return ImageOps.fit(im, (target_w, target_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))


def draw_phone(screen_img, theme_cfg, has_island=True):
    scr_w, scr_h = screen_img.size
    bezel_pad = 12
    frame_pad = 4
    total_w = scr_w + 2 * (bezel_pad + frame_pad)
    total_h = scr_h + 2 * (bezel_pad + frame_pad)

    phone = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    d = ImageDraw.Draw(phone)

    # Outer titanium rim + inner black glass bezel
    d.rounded_rectangle((0, 0, total_w - 1, total_h - 1), radius=54, fill=theme_cfg["ti_outer"])
    d.rounded_rectangle(
        (2, 2, total_w - 3, total_h - 3),
        radius=52,
        fill=theme_cfg["bezel"],
        outline=theme_cfg["ti_inner"],
        width=2,
    )

    # Paste rounded screen
    scr_rgba = screen_img.convert("RGBA")
    mask = rounded_mask((scr_w, scr_h), radius=42)
    sx = bezel_pad + frame_pad
    sy = bezel_pad + frame_pad
    phone.paste(scr_rgba, (sx, sy), mask)

    if not has_island:
        # Clean subtle Dynamic Island pill matching the other devices
        pill_w, pill_h = 84, 24
        px = (total_w - pill_w) // 2
        py = sy + 11
        d.rounded_rectangle((px, py, px + pill_w, py + pill_h), radius=12, fill=(8, 9, 12, 255))

    return phone


def render_stage(theme_name, t):
    stage = Image.new("RGBA", (STAGE_W, STAGE_H), t["bg"])
    card = Image.new("RGBA", (STAGE_W, STAGE_H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle(
        (2, 2, STAGE_W - 3, STAGE_H - 3),
        radius=34,
        fill=t["panel"],
        outline=t["border"],
        width=2,
    )
    stage.alpha_composite(card)

    # Top technical bar
    font_hdr = load_font(26, bold=True)
    font_meta = load_font(23, bold=False)
    font_title = load_font(28, bold=True)
    font_sub = load_font(21, bold=False)

    d = ImageDraw.Draw(stage)
    d.ellipse((56, 46, 72, 62), fill=t["accent"])
    d.text((88, 39), "APP STORE SHOWCASE  \u00b7  IOS & WATCHOS", font=font_hdr, fill=t["text"])
    right_txt = "4 LIVE PRODUCTS  \u00b7  SWIFT 6  \u00b7  ON-DEVICE VISION  \u00b7  AI"
    rw = d.textlength(right_txt, font=font_meta)
    d.text((STAGE_W - 56 - rw, 41), right_txt, font=font_meta, fill=t["muted"])
    d.line((56, 86, STAGE_W - 56, 86), fill=t["border"], width=2)

    scr_w, scr_h = 314, 680
    # Compute 4 evenly spaced x centers
    margin_x = 120
    usable_w = STAGE_W - 2 * margin_x
    step = usable_w / 4.0

    # Ambient under-glow layer
    glow_layer = Image.new("RGBA", (STAGE_W, STAGE_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    for idx, spec in enumerate(SCREENS):
        cx = int(margin_x + step * (idx + 0.5))
        cy = 485 - spec["lift"]
        r, g, b = spec["glow"]
        gd.ellipse((cx - 210, cy - 280, cx + 210, cy + 280), fill=(r, g, b, t["glow_alpha"]))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(70))
    stage.alpha_composite(glow_layer)

    # Render devices + labels
    for idx, spec in enumerate(SCREENS):
        cx = int(margin_x + step * (idx + 0.5))
        scr = prepare_screen(spec, scr_w, scr_h)
        phone = draw_phone(scr, t, has_island=(spec["name"] != "Yoga Coach"))
        if spec["crop_wt"]:
            pd = ImageDraw.Draw(phone)
            pw_tmp, ph_tmp = phone.size
            ind_w, ind_h = 108, 4
            ix = (pw_tmp - ind_w) // 2
            iy = ph_tmp - 26
            pd.rounded_rectangle((ix, iy, ix + ind_w, iy + ind_h), radius=2, fill=(210, 214, 222, 185))
        pw, ph = phone.size
        px = cx - pw // 2
        py = 126 - spec["lift"]

        # Drop shadow
        shadow = Image.new("RGBA", (pw + 80, ph + 80), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rounded_rectangle(
            (40, 48, 40 + pw, 48 + ph),
            radius=54,
            fill=(0, 0, 0, t["shadow_alpha"]),
        )
        shadow = shadow.filter(ImageFilter.GaussianBlur(22))
        stage.alpha_composite(shadow, (px - 40, py - 32))
        stage.alpha_composite(phone, (px, py))

        # Caption below device
        d = ImageDraw.Draw(stage)
        label_y = 852
        tw = d.textlength(spec["name"], font=font_title)
        d.text((cx - tw / 2, label_y), spec["name"], font=font_title, fill=t["text"])
        sw = d.textlength(spec["subtitle"], font=font_sub)
        d.text((cx - sw / 2, label_y + 36), spec["subtitle"], font=font_sub, fill=t["muted"])

    os.makedirs(ASSETS, exist_ok=True)
    out_path = os.path.join(ASSETS, f"apps-stage-{theme_name}.png")
    # Preserve clean alpha corners with compact size
    stage.save(out_path, format="PNG", optimize=True)
    size_kb = os.path.getsize(out_path) / 1024.0
    print(f"wrote {out_path} ({size_kb:.1f} KB)")


def main():
    for theme_name, theme_cfg in THEMES.items():
        render_stage(theme_name, theme_cfg)


if __name__ == "__main__":
    main()
