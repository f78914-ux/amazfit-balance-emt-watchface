#!/usr/bin/env python3
"""
High-precision asset generator for Amazfit Balance (480x480)
"FIRE & EMT — EMERGENCY RESCUE / EMT SPECIAL EDITION" Watchface.
Faithfully recreates the technical precision bezel, Maltese Cross + Star of Life crest,
recessed ice-gray wings with curved gauge tracks, bold navy HH:MM + AM/PM + red :SS,
bilingual Chinese/English date & weekday, HR + ECG waveform, SpO2 + O2 droplet,
and curved bottom signature lettering at native 480x480 (4x supersampled).
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets", "balance")

FONT_SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SANS_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_CJK_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

# Palette matched to reference watchface
C_DIAL_WHITE = (250, 251, 253, 255)   # #FAFBFD crisp bright center
C_BEZEL_BG = (242, 245, 248, 255)     # #F2F5F8 outer scale ring
C_WING_BG = (231, 237, 243, 255)      # #E7EDF3 recessed ice-gray panels
C_WING_BORDER = (206, 216, 226, 255)  # #CED8E2 crisp panel edge
C_NAVY = (21, 37, 61, 255)            # #15253D deep tactical navy
C_NAVY_SOFT = (46, 65, 92, 255)       # #2E415C secondary navy
C_MUTED = (108, 122, 137, 255)        # #6C7A89 dividers / fallback
C_TICK_GRAY = (140, 154, 168, 255)    # #8C9AA8 minor ticks
C_RED = (214, 48, 49, 255)            # #D63031 fire rescue crimson
C_RED_ARC = (219, 54, 58, 255)        # #DB363A steps arc red
C_EMS_BLUE = (43, 102, 165, 255)      # #2B66A5 Star of Life royal blue
C_TEAL = (45, 161, 198, 255)          # #2DA1C6 battery arc teal-cyan
C_SPO2_NAVY = (35, 76, 118, 255)      # #234C76 SpO2 arc navy
C_TRACK = (204, 214, 224, 255)        # #CCD6E0 empty arc track
C_MALTESE = (156, 170, 184, 255)      # #9CAAB8 Maltese cross line art
C_WHITE = (255, 255, 255, 255)

SS = 4  # 4x supersampling


def ensure_dirs():
    for sub in ["", "time", "date", "week_zh", "week_en", "data"]:
        os.makedirs(os.path.join(ASSETS_DIR, sub), exist_ok=True)


def load_font(path, size, index=0):
    return ImageFont.truetype(path, int(size), index=index)


def draw_rotated_text(base_img, text, cx, cy, angle_deg, font, fill):
    """Draw text centered at (cx, cy) rotated clockwise by angle_deg."""
    tmp = Image.new("RGBA", (320, 120), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    bbox = td.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (tmp.width - tw) / 2 - bbox[0]
    ty = (tmp.height - th) / 2 - bbox[1]
    td.text((tx, ty), text, fill=fill, font=font)
    rot = tmp.rotate(-angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    px = int(round(cx - rot.width / 2))
    py = int(round(cy - rot.height / 2))
    base_img.alpha_composite(rot, (px, py))


def draw_curved_bottom_text(base_img, text, radius, center_x, center_y, font, fill, char_angle_deg=1.78):
    """Draw readable upright text curving along the bottom arc around 6 o'clock (90 deg)."""
    total_span = (len(text) - 1) * char_angle_deg
    start_a = 90 + total_span / 2
    for idx, ch in enumerate(text):
        if ch == " ":
            continue
        a_deg = start_a - idx * char_angle_deg
        rad = math.radians(a_deg)
        x = center_x + math.cos(rad) * radius
        y = center_y + math.sin(rad) * radius
        rot_deg = a_deg - 90
        draw_rotated_text(base_img, ch, x, y, rot_deg, font, fill)


def draw_thick_arc(draw, cx, cy, radius, start_deg, end_deg, width, color):
    """Draw a clean rounded-cap arc from start_deg to end_deg (clockwise, 0=3 o'clock)."""
    steps = max(48, int(abs(end_deg - start_deg) * 3))
    pts = []
    for k in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * k / steps)
        pts.append((cx + math.cos(a) * radius, cy + math.sin(a) * radius))
    draw.line(pts, fill=color, width=int(width), joint="curve")
    r_cap = width / 2
    for px, py in (pts[0], pts[-1]):
        draw.ellipse([px - r_cap, py - r_cap, px + r_cap, py + r_cap], fill=color)


def draw_maltese_wings_and_star_of_life(img, cx, cy):
    """Draw Firefighter Maltese Cross behind royal-blue Star of Life with Rod of Asclepius."""
    d = ImageDraw.Draw(img)
    s = SS

    # 1. Left & right flared Maltese Cross ornamental arms
    for sign in (-1, 1):
        notch = [
            (cx + sign * 20 * s, cy - 9 * s),
            (cx + sign * 36 * s, cy - 17 * s),
            (cx + sign * 47 * s, cy - 12 * s),
            (cx + sign * 45 * s, cy - 4 * s),
            (cx + sign * 51 * s, cy + 1 * s),
            (cx + sign * 45 * s, cy + 6 * s),
            (cx + sign * 47 * s, cy + 13 * s),
            (cx + sign * 36 * s, cy + 17 * s),
            (cx + sign * 20 * s, cy + 9 * s),
        ]
        d.polygon(notch, fill=(246, 249, 252, 255), outline=C_MALTESE, width=int(1.6 * s))
        inner = [
            (cx + sign * 24 * s, cy - 6 * s),
            (cx + sign * 36 * s, cy - 12 * s),
            (cx + sign * 42 * s, cy - 8 * s),
            (cx + sign * 44 * s, cy + 0 * s),
            (cx + sign * 42 * s, cy + 8 * s),
            (cx + sign * 36 * s, cy + 12 * s),
            (cx + sign * 24 * s, cy + 6 * s),
        ]
        d.polygon(inner, outline=(192, 204, 216, 255), width=int(1.1 * s))

    # 2. Star of Life (outer blue hairline -> white frame -> royal blue star)
    for r, bw, col in [
        (28.5 * s, 14.5 * s, C_EMS_BLUE),
        (27.0 * s, 13.0 * s, C_WHITE),
        (25.2 * s, 11.0 * s, C_EMS_BLUE),
    ]:
        for deg in (0, 60, 120):
            rad = math.radians(deg + 90)
            dx, dy = math.cos(rad), math.sin(rad)
            px, py = -dy * (bw / 2), dx * (bw / 2)
            pts = [
                (cx - dx * r + px, cy - dy * r + py),
                (cx + dx * r + px, cy + dy * r + py),
                (cx + dx * r - px, cy + dy * r - py),
                (cx - dx * r - px, cy - dy * r - py),
            ]
            d.polygon(pts, fill=col)

    # 3. Rod of Asclepius
    rod_w = 2.4 * s
    d.rounded_rectangle([cx - rod_w / 2, cy - 19 * s, cx + rod_w / 2, cy + 19 * s], radius=1.2 * s, fill=C_WHITE)
    d.ellipse([cx - 2.6 * s, cy - 21 * s, cx + 2.6 * s, cy - 16 * s], fill=C_WHITE)
    serpent_pts = [
        (cx - 2.5 * s, cy - 13.5 * s),
        (cx + 4.8 * s, cy - 10.0 * s),
        (cx + 4.5 * s, cy - 5.5 * s),
        (cx - 5.2 * s, cy - 1.5 * s),
        (cx - 4.8 * s, cy + 3.5 * s),
        (cx + 4.2 * s, cy + 7.5 * s),
        (cx + 2.5 * s, cy + 12.5 * s),
        (cx - 1.0 * s, cy + 16.0 * s),
    ]
    d.line(serpent_pts, fill=C_WHITE, width=int(2.4 * s), joint="curve")
    d.ellipse([cx - 5.0 * s, cy - 15.8 * s, cx - 0.5 * s, cy - 11.8 * s], fill=C_WHITE)


def draw_mini_star_of_life(draw, cx, cy, r, color):
    bw = r * 0.44
    for deg in (0, 60, 120):
        rad = math.radians(deg + 90)
        dx, dy = math.cos(rad), math.sin(rad)
        px, py = -dy * (bw / 2), dx * (bw / 2)
        pts = [
            (cx - dx * r + px, cy - dy * r + py),
            (cx + dx * r + px, cy + dy * r + py),
            (cx + dx * r - px, cy + dy * r - py),
            (cx - dx * r - px, cy - dy * r - py),
        ]
        draw.polygon(pts, fill=color)
    draw.rectangle([cx - r * 0.1, cy - r * 0.65, cx + r * 0.1, cy + r * 0.65], fill=C_DIAL_WHITE)


def draw_shoe_icon(draw, x, y, s, color):
    pts = [
        (x + 2 * s, y + 14 * s),
        (x + 2 * s, y + 8 * s),
        (x + 6 * s, y + 3 * s),
        (x + 10 * s, y + 6 * s),
        (x + 15 * s, y + 7 * s),
        (x + 20 * s, y + 10 * s),
        (x + 22 * s, y + 14 * s),
    ]
    draw.polygon(pts, fill=color)
    draw.line([x + 1 * s, y + 16 * s, x + 23 * s, y + 16 * s], fill=color, width=int(1.8 * s))
    draw.line([x + 11 * s, y + 6.5 * s, x + 13 * s, y + 8.5 * s], fill=C_WING_BG, width=int(1.2 * s))
    draw.line([x + 14 * s, y + 7.5 * s, x + 16 * s, y + 9.5 * s], fill=C_WING_BG, width=int(1.2 * s))


def draw_heart_ecg_icon(draw, x, y, size, color):
    cx = x + size * 0.5
    r = size * 0.27
    draw.ellipse([cx - r * 1.9, y + size * 0.12, cx + r * 0.1, y + size * 0.12 + r * 2], fill=color)
    draw.ellipse([cx - r * 0.1, y + size * 0.12, cx + r * 1.9, y + size * 0.12 + r * 2], fill=color)
    draw.polygon([
        (cx - r * 1.82, y + size * 0.44),
        (cx + r * 1.82, y + size * 0.44),
        (cx, y + size * 0.94),
    ], fill=color)
    lw = max(2, int(size * 0.09))
    draw.line([
        (x + size * 0.15, y + size * 0.52),
        (x + size * 0.34, y + size * 0.52),
        (x + size * 0.43, y + size * 0.28),
        (x + size * 0.53, y + size * 0.72),
        (x + size * 0.63, y + size * 0.43),
        (x + size * 0.72, y + size * 0.52),
        (x + size * 0.86, y + size * 0.52),
    ], fill=C_WHITE, width=lw, joint="curve")


def draw_o2_droplet_icon(draw, x, y, size, color):
    cx = x + size * 0.5
    r = size * 0.36
    cy = y + size * 0.60
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    draw.polygon([
        (cx, y + size * 0.04),
        (cx - r * 0.96, cy - r * 0.22),
        (cx + r * 0.96, cy - r * 0.22),
    ], fill=color)
    f_o = load_font(FONT_SANS_BOLD, size * 0.36)
    f_2 = load_font(FONT_SANS_BOLD, size * 0.26)
    draw.text((cx - size * 0.24, cy - size * 0.22), "O", fill=C_WHITE, font=f_o)
    draw.text((cx + size * 0.06, cy - size * 0.05), "2", fill=C_WHITE, font=f_2)


def generate_background():
    W = 480 * SS
    cx = cy = 240 * SS
    s = SS
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 1. Outer bezel cool-silver disc (R=240) & crisp bright white inner dial (R=204)
    d.ellipse([0, 0, W - 1, W - 1], fill=C_BEZEL_BG)
    d.ellipse([2 * s, 2 * s, W - 2 * s, W - 2 * s], outline=(218, 224, 232, 255), width=int(1.2 * s))
    d.ellipse([36 * s, 36 * s, W - 36 * s, W - 36 * s], fill=C_DIAL_WHITE, outline=(198, 208, 220, 255), width=int(1.3 * s))

    # 2. High-density Precision Outer Bezel Ticks (240 sub-ticks = 4 per second, crisp chronograph feel)
    for k in range(240):
        angle_deg = k * 1.5 - 90
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        r_out = 236.5 * s
        if k % 60 == 0:
            # 00, 15, 30, 45 cardinal bold red markers
            r_in = 223 * s
            w = int(3.4 * s)
            col = C_RED
        elif k % 20 == 0:
            # 05, 10, 20, 25... 5-second red major markers
            r_in = 224 * s
            w = int(2.2 * s)
            col = C_RED
        elif k % 4 == 0:
            # 1-second medium gray ticks
            r_in = 227.5 * s
            w = int(1.3 * s)
            col = C_TICK_GRAY
        else:
            # Fine quarter-second precision ticks
            r_in = 230.5 * s
            w = int(0.85 * s)
            col = (182, 193, 205, 255)
        d.line([cx + ca * r_in, cy + sa * r_in, cx + ca * r_out, cy + sa * r_out], fill=col, width=w)

    # 3. Radial Bezel Numerals (60, 05, 10, ..., 55) along R = 213
    f_bezel = load_font(FONT_SANS_REG, 11.2 * s)
    for sec in range(0, 60, 5):
        lbl = "60" if sec == 0 else f"{sec:02d}"
        a_deg = sec * 6 - 90
        rad = math.radians(a_deg)
        tx = cx + math.cos(rad) * (213.5 * s)
        ty = cy + math.sin(rad) * (213.5 * s)
        rot = sec * 6 if sec <= 15 or sec >= 45 else sec * 6 - 180
        if sec == 15:
            rot = 90
        elif sec == 45:
            rot = -90
        elif sec == 30:
            rot = 0
        draw_rotated_text(img, lbl, tx, ty, rot, f_bezel, C_NAVY_SOFT)

    d = ImageDraw.Draw(img)

    # 4. Recessed Ice-Gray Upper Wings & Lower Vital Signs Tray
    panels = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panels)

    # Upper recessed wings (y = 50..188) with crisp central white V-crest cutout
    pd.rectangle([38 * s, 50 * s, 442 * s, 188 * s], fill=C_WING_BG)
    crest_poly = [
        (146 * s, 40 * s),
        (334 * s, 40 * s),
        (292 * s, 190 * s),
        (188 * s, 190 * s),
    ]
    pd.polygon(crest_poly, fill=(0, 0, 0, 0))

    # Lower recessed vital signs tray (y = 310..394) — stops cleanly above bottom curved text!
    pd.rounded_rectangle([58 * s, 310 * s, 422 * s, 400 * s], radius=16 * s, fill=C_WING_BG)

    # Clip panels cleanly to circle R = 197 and cut bottom strictly at y = 394
    clip_mask = Image.new("L", (W, W), 0)
    cmd = ImageDraw.Draw(clip_mask)
    cmd.ellipse([43 * s, 43 * s, 437 * s, 437 * s], fill=255)
    cmd.rectangle([0, 392 * s, W, W], fill=0)

    panels.putalpha(Image.composite(panels.split()[3], Image.new("L", (W, W), 0), clip_mask))
    img.alpha_composite(panels)

    d = ImageDraw.Draw(img)
    # Crisp wing borders
    d.line([149 * s, 58 * s, 189 * s, 188 * s], fill=C_WING_BORDER, width=int(1.4 * s))
    d.line([331 * s, 58 * s, 291 * s, 188 * s], fill=C_WING_BORDER, width=int(1.4 * s))
    d.line([50 * s, 188 * s, 189 * s, 188 * s], fill=C_WING_BORDER, width=int(1.4 * s))
    d.line([291 * s, 188 * s, 430 * s, 188 * s], fill=C_WING_BORDER, width=int(1.4 * s))
    d.line([189 * s, 188 * s, 291 * s, 188 * s], fill=(224, 230, 238, 255), width=int(1.1 * s))

    # Lower tray top edge & center divider between HR and SpO2
    d.line([82 * s, 310 * s, 398 * s, 310 * s], fill=C_WING_BORDER, width=int(1.3 * s))
    d.line([240 * s, 318 * s, 240 * s, 384 * s], fill=(186, 198, 210, 255), width=int(1.4 * s))

    # 5. Curved Gauge Background Tracks (R = 187 for upper arcs, R = 180 for SpO2 arc)
    # Upper-Left Steps Track: 198° -> 238° (clockwise UP)
    draw_thick_arc(d, cx, cy, 187 * s, 198, 238, 7.5 * s, C_TRACK)
    # Upper-Right Battery Track: 302° -> 342° (clockwise DOWN)
    draw_thick_arc(d, cx, cy, 187 * s, 302, 342, 7.5 * s, C_TRACK)
    # Lower-Right SpO2 Track: 28° -> 52° at R = 180 (sits cleanly inside lower-right wing, above curved text!)
    draw_thick_arc(d, cx, cy, 180 * s, 28, 52, 6.8 * s, C_TRACK)

    # 6. Top Center Crest: Maltese Cross + Star of Life + FIRE & EMT / EMERGENCY RESCUE
    draw_maltese_wings_and_star_of_life(img, cx, 102 * s)
    d = ImageDraw.Draw(img)
    f_fire = load_font(FONT_SANS_BOLD, 16.5 * s)
    f_sub = load_font(FONT_SANS_BOLD, 9.2 * s)
    for txt, fnt, ty in [("FIRE & EMT", f_fire, 140), ("EMERGENCY RESCUE", f_sub, 162)]:
        bb = d.textbbox((0, 0), txt, font=fnt)
        tw = bb[2] - bb[0]
        d.text((cx - tw / 2 - bb[0], ty * s), txt, fill=C_NAVY, font=fnt)

    # 7. Upper-Left Steps Wing Static Icon & Label
    draw_shoe_icon(d, 111 * s, 121 * s, s, C_NAVY)
    f_wlbl_en = load_font(FONT_SANS_BOLD, 10.5 * s)
    f_wlbl_zh = load_font(FONT_CJK_BOLD, 10.5 * s, index=2)
    d.text((92 * s, 168 * s), "STEPS", fill=C_NAVY_SOFT, font=f_wlbl_en)
    d.text((134 * s, 167 * s), "步數", fill=C_NAVY_SOFT, font=f_wlbl_zh)

    # 8. Upper-Right Battery Wing Static Icon & Label
    d.rounded_rectangle([344 * s, 125 * s, 370 * s, 139 * s], radius=3 * s, outline=C_NAVY, width=int(2.0 * s))
    d.rounded_rectangle([370 * s, 129 * s, 373 * s, 135 * s], radius=1 * s, fill=C_NAVY)
    d.text((322 * s, 168 * s), "BATTERY", fill=C_NAVY_SOFT, font=f_wlbl_en)
    d.text((378 * s, 167 * s), "電量", fill=C_NAVY_SOFT, font=f_wlbl_zh)

    # 9. Red Colon before Seconds (`:56`)
    r_col = 3.8 * s
    d.ellipse([343 * s - r_col, 246 * s - r_col, 343 * s + r_col, 246 * s + r_col], fill=C_RED)
    d.ellipse([343 * s - r_col, 266 * s - r_col, 343 * s + r_col, 266 * s + r_col], fill=C_RED)

    # 10. Vertical Divider `|` between Chinese Date & English Date
    d.line([240 * s, 285 * s, 240 * s, 302 * s], fill=C_TICK_GRAY, width=int(1.6 * s))

    # 11. Bottom-Left HR Static Elements (Red Heart + BPM + Crisp Red ECG + Label)
    draw_heart_ecg_icon(d, 112 * s, 320 * s, 23 * s, C_RED)
    f_bpm = load_font(FONT_SANS_BOLD, 13 * s)
    d.text((186 * s, 327 * s), "BPM", fill=C_NAVY, font=f_bpm)

    # Crisp red ECG pulse waveform under HR (x=136..224, y=346..368)
    ecg_pts = [
        (136 * s, 358 * s),
        (149 * s, 358 * s),
        (153 * s, 354 * s),
        (157 * s, 358 * s),
        (161 * s, 361 * s),
        (165 * s, 346 * s),
        (169 * s, 367 * s),
        (173 * s, 358 * s),
        (180 * s, 358 * s),
        (184 * s, 355 * s),
        (188 * s, 358 * s),
        (192 * s, 361 * s),
        (196 * s, 347 * s),
        (200 * s, 366 * s),
        (204 * s, 358 * s),
        (210 * s, 355 * s),
        (214 * s, 358 * s),
        (224 * s, 358 * s),
    ]
    d.line(ecg_pts, fill=C_RED, width=int(1.9 * s), joint="curve")

    f_blbl_en = load_font(FONT_SANS_BOLD, 10.2 * s)
    f_blbl_zh = load_font(FONT_CJK_BOLD, 10.2 * s, index=2)
    d.text((134 * s, 372 * s), "HEART RATE", fill=C_NAVY_SOFT, font=f_blbl_en)
    d.text((206 * s, 371 * s), "心率", fill=C_NAVY_SOFT, font=f_blbl_zh)

    # 12. Bottom-Right SpO2 Static Elements (O2 Droplet + SpO2 Labels)
    draw_o2_droplet_icon(d, 326 * s, 319 * s, 25 * s, C_SPO2_NAVY)
    f_spo2_mid = load_font(FONT_SANS_BOLD, 13 * s)
    d.text((280 * s, 349 * s), "SpO2", fill=C_NAVY, font=f_spo2_mid)
    d.text((266 * s, 372 * s), "SpO2", fill=C_NAVY_SOFT, font=f_blbl_en)
    d.text((299 * s, 371 * s), "血氧", fill=C_NAVY_SOFT, font=f_blbl_zh)

    # 13. Bottom Signature: Mini Star of Life (y=406) + Curved "AMAZFIT BALANCE | EMT SPECIAL EDITION" at R=192
    draw_mini_star_of_life(d, cx, 407 * s, 8.2 * s, (148, 163, 178, 255))
    f_sig = load_font(FONT_SANS_BOLD, 8.0 * s)
    draw_curved_bottom_text(
        img,
        "AMAZFIT BALANCE  |  EMT SPECIAL EDITION",
        radius=191 * s,
        center_x=cx,
        center_y=cy,
        font=f_sig,
        fill=C_NAVY_SOFT,
        char_angle_deg=1.68,
    )

    # Strict circular alpha clip at R = 240
    mask = Image.new("L", (W, W), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, W - 1, W - 1], fill=255)
    img.putalpha(Image.composite(img.split()[3], Image.new("L", (W, W), 0), mask))

    out = img.resize((480, 480), Image.Resampling.LANCZOS)
    out.save(os.path.join(ASSETS_DIR, "bg.png"), optimize=True)
    return out


def render_glyph_png(text, font_path, font_size, width, height, color, out_path, font_index=0, y_offset=0, align_left=False):
    W, H = width * SS, height * SS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = load_font(font_path, font_size * SS, index=font_index)
    bbox = d.textbbox((0, 0), text, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (2 * SS - bbox[0]) if align_left else ((W - tw) / 2 - bbox[0])
    ty = (H - th) / 2 - bbox[1] + y_offset * SS
    d.text((tx, ty), text, fill=color, font=f)
    im.resize((width, height), Image.Resampling.LANCZOS).save(out_path, optimize=True)


def generate_time_sprites():
    # Main HH:MM digits: 56x82, bold deep navy
    for i in range(10):
        render_glyph_png(
            str(i), FONT_SANS_BOLD, 76, 56, 82, C_NAVY,
            os.path.join(ASSETS_DIR, "time", f"{i}.png"),
        )
    # Navy colon: 16x82
    W, H = 16 * SS, 82 * SS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = 5.0 * SS
    cx = W / 2
    d.ellipse([cx - r, 26 * SS - r, cx + r, 26 * SS + r], fill=C_NAVY)
    d.ellipse([cx - r, 56 * SS - r, cx + r, 56 * SS + r], fill=C_NAVY)
    im.resize((16, 82), Image.Resampling.LANCZOS).save(os.path.join(ASSETS_DIR, "time", "colon.png"), optimize=True)

    # Seconds digits (Fire Rescue Red): 32x46
    for i in range(10):
        render_glyph_png(
            str(i), FONT_SANS_BOLD, 44, 32, 46, C_RED,
            os.path.join(ASSETS_DIR, "time", f"s{i}.png"),
        )

    # AM / PM badges (bold deep navy): 42x24
    render_glyph_png("AM", FONT_SANS_BOLD, 20, 42, 24, C_NAVY, os.path.join(ASSETS_DIR, "time", "am.png"))
    render_glyph_png("PM", FONT_SANS_BOLD, 20, 42, 24, C_NAVY, os.path.join(ASSETS_DIR, "time", "pm.png"))


def generate_date_and_week_sprites():
    # Date digits: 12x20
    for i in range(10):
        render_glyph_png(
            str(i), FONT_SANS_BOLD, 17, 12, 20, C_NAVY,
            os.path.join(ASSETS_DIR, "date", f"{i}.png"),
        )
    render_glyph_png("月", FONT_CJK_BOLD, 16, 19, 20, C_NAVY, os.path.join(ASSETS_DIR, "date", "month.png"), font_index=2, y_offset=-1)
    render_glyph_png("日", FONT_CJK_BOLD, 16, 19, 20, C_NAVY, os.path.join(ASSETS_DIR, "date", "day.png"), font_index=2, y_offset=-1)

    months_en = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    for idx, m in enumerate(months_en, start=1):
        render_glyph_png(
            m, FONT_SANS_BOLD, 16, 46, 20, C_NAVY,
            os.path.join(ASSETS_DIR, "date", f"en_m{idx}.png"), align_left=True,
        )

    weekdays_zh = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
    for idx, w in enumerate(weekdays_zh):
        col = C_RED if idx >= 5 else C_NAVY
        render_glyph_png(
            w, FONT_CJK_BOLD, 16, 38, 20, col,
            os.path.join(ASSETS_DIR, "week_zh", f"{idx}.png"), font_index=2, y_offset=-1,
        )

    weekdays_en = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    for idx, w in enumerate(weekdays_en):
        col = C_RED if idx >= 5 else C_NAVY
        render_glyph_png(
            w, FONT_SANS_BOLD, 16, 44, 20, col,
            os.path.join(ASSETS_DIR, "week_en", f"{idx}.png"),
        )


def generate_data_sprites():
    # Wing metrics (Steps & Battery): 14x22
    for i in range(10):
        render_glyph_png(
            str(i), FONT_SANS_BOLD, 20, 14, 22, C_NAVY,
            os.path.join(ASSETS_DIR, "data", f"wing_{i}.png"),
        )
    render_glyph_png("%", FONT_SANS_BOLD, 18, 19, 22, C_NAVY, os.path.join(ASSETS_DIR, "data", "wing_pct.png"))

    # Vital metrics (Heart Rate & SpO2): 16x26
    for i in range(10):
        render_glyph_png(
            str(i), FONT_SANS_BOLD, 23, 16, 26, C_NAVY,
            os.path.join(ASSETS_DIR, "data", f"vital_{i}.png"),
        )
    render_glyph_png("%", FONT_SANS_BOLD, 20, 21, 26, C_NAVY, os.path.join(ASSETS_DIR, "data", "vital_pct.png"))
    render_glyph_png("--", FONT_SANS_BOLD, 20, 28, 26, C_MUTED, os.path.join(ASSETS_DIR, "data", "vital_dash.png"))

    # Transparent 8x8 click target for IMG_CLICK
    Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(os.path.join(ASSETS_DIR, "data", "empty.png"))


def generate_composite_preview_and_icon(bg_img):
    """Compose a realistic 480x480 preview and official 324x324 icon.png."""
    comp = bg_img.copy()

    ov = Image.new("RGBA", (480 * SS, 480 * SS), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    cx = cy = 240 * SS
    # Steps arc (84% of 198..238 -> 198..232)
    draw_thick_arc(od, cx, cy, 187 * SS, 198, 232, 7.5 * SS, C_RED_ARC)
    # Battery arc (85% of 302..342 -> 302..336)
    draw_thick_arc(od, cx, cy, 187 * SS, 302, 336, 7.5 * SS, C_TEAL)
    # SpO2 arc (98% of 28..52 -> 28..51.5)
    draw_thick_arc(od, cx, cy, 180 * SS, 28, 51.5, 6.8 * SS, C_SPO2_NAVY)
    # Battery icon fill (85% -> 17px of 20px)
    od.rounded_rectangle([347 * SS, 128 * SS, (347 + 17) * SS, 136 * SS], radius=1.5 * SS, fill=C_NAVY)
    comp.alpha_composite(ov.resize((480, 480), Image.Resampling.LANCZOS))

    def paste(rel_path, x, y):
        sp = Image.open(os.path.join(ASSETS_DIR, rel_path)).convert("RGBA")
        comp.alpha_composite(sp, (int(x), int(y)))
        return sp.width

    # Steps: 8426 centered in upper-left wing (x=88..164, y=142)
    x = 97
    for p in ["data/wing_8.png", "data/wing_4.png", "data/wing_2.png", "data/wing_6.png"]:
        x += paste(p, x, 142) + 1

    # Battery: 85% centered in upper-right wing (x=326..390, y=142)
    x = 334
    for p in ["data/wing_8.png", "data/wing_5.png", "data/wing_pct.png"]:
        x += paste(p, x, 142) + 1

    # Main Time: 12:34 (x=76, y=196)
    x = 76
    for p in ["time/1.png", "time/2.png", "time/colon.png", "time/3.png", "time/4.png"]:
        x += paste(p, x, 196) + 2

    # PM badge above seconds (x=358, y=204)
    paste("time/pm.png", 358, 204)

    # Red Seconds: 56 (x=351, y=232)
    x = 351
    for p in ["time/s5.png", "time/s6.png"]:
        x += paste(p, x, 232) + 1

    # Chinese Date + Weekday (left of divider x=240): 12月24日 週四
    x = 96
    for p in ["date/1.png", "date/2.png", "date/month.png", "date/2.png", "date/4.png", "date/day.png"]:
        x += paste(p, x, 283) + 1
    paste("week_zh/3.png", 194, 283)

    # English Date + Weekday (right of divider x=240): DEC 24 THU
    x = 250
    for p in ["date/en_m12.png", "date/2.png", "date/4.png"]:
        x += paste(p, x, 283) + 1
    paste("week_en/3.png", 329, 283)

    # Heart Rate: 74 (x=144, y=319)
    x = 144
    for p in ["data/vital_7.png", "data/vital_4.png"]:
        x += paste(p, x, 319) + 1

    # SpO2: 98% (x=265, y=319)
    x = 265
    for p in ["data/vital_9.png", "data/vital_8.png", "data/vital_pct.png"]:
        x += paste(p, x, 319) + 1

    comp.save(os.path.join(ROOT_DIR, "preview_480.png"), optimize=True)
    comp.resize((324, 324), Image.Resampling.LANCZOS).save(os.path.join(ASSETS_DIR, "icon.png"), optimize=True)


def main():
    ensure_dirs()
    bg = generate_background()
    generate_time_sprites()
    generate_date_and_week_sprites()
    generate_data_sprites()
    generate_composite_preview_and_icon(bg)
    print("EMT Special Edition watchface assets regenerated cleanly!")


if __name__ == "__main__":
    main()
