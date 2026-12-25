#!/usr/bin/env python3
"""
v2.0 AMOLED-Optimized Ultra-Sharp Asset Generator for Amazfit Balance (480x480)
"FIRE & EMT — EMERGENCY RESCUE / EMT SPECIAL EDITION" Watchface.

Hardware-specific optimizations for Amazfit Balance 1.5" PenTile AMOLED & Zepp OS 8-bit PNG2TGA:
1. Split-layer palette budget: bg.png, crest.png (Maltese Cross + Star of Life), and ecg.png
   each get their own dedicated 256-color TGA palette for jewelry-grade sharpness.
2. 100% OPAQUE pre-blended typography sprites (baked directly onto #FFFFFF or #E8EEF4)
   eliminate semi-transparent alpha fringing and give every digit 256 full AA shades.
3. Tall condensed tactical numerals for HH:MM and :SS matching high-end rescue instruments.
4. 60-tick precision bezel with >=1.8px crisp strokes (zero PenTile sub-pixel shimmer).
5. Pre-rendered 4x-supersampled curved progress arc sequences (21 frames each) replacing
   aliased hardware ARC_PROGRESS widgets for silky-smooth rounded caps.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets", "balance")

FONT_SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_LIB_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
FONT_CJK_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

# RGB565-friendly high-contrast crisp palette (clean flat fills, zero banding)
C_WHITE = (255, 255, 255, 255)        # #FFFFFF pure crisp dial center
C_BEZEL_BG = (240, 244, 248, 255)     # #F0F4F8 outer scale ring (RGB565-exact)
C_WING_BG = (232, 238, 244, 255)      # #E8EEF4 recessed instrument wings
C_WING_BORDER = (188, 200, 214, 255)  # #BCC8D6 crisp machined bevel border
C_RIM_DARK = (156, 170, 186, 255)     # #9CAABA inner bezel ring
C_INK = (13, 27, 42, 255)             # #0D1B2A deep tactical ink navy
C_INK_SUB = (42, 60, 82, 255)         # #2A3C52 crisp secondary ink
C_MUTED = (104, 118, 134, 255)        # #687686 dividers & fallback
C_TICK_DARK = (116, 130, 146, 255)    # #748292 high-contrast 1s ticks
C_RED = (220, 38, 38, 255)            # #DC2626 vibrant Fire Rescue crimson
C_RED_HI = (244, 82, 82, 255)         # #F45252 arc subtle inner sheen
C_EMS_BLUE = (29, 94, 168, 255)       # #1D5EA8 rich Star of Life royal blue
C_EMS_DARK = (19, 64, 122, 255)       # #13407A Star of Life deep edge
C_TEAL = (14, 165, 214, 255)          # #0EA5D6 electric EMT cyan-teal
C_AMBER = (217, 119, 6, 255)          # #D97706 medium-low battery amber
C_SPO2_BLUE = (28, 72, 132, 255)      # #1C4884 deep medical SpO2 navy
C_TRACK = (204, 214, 226, 255)        # #CCD6E2 clean arc track
C_MALTESE_EDGE = (126, 142, 160, 255) # #7E8EA0 crisp Maltese Cross steel line
C_MALTESE_FILL = (244, 248, 252, 255)

SS = 4  # 4x supersampling

# Tight bounding boxes (1x coordinates) for pre-rendered smooth curved arcs
STEP_ARC_BOX = (50, 74, 152, 188)     # x0, y0, x1, y1 -> 102x114
BAT_ARC_BOX = (328, 74, 430, 188)     # 102x114 (exact horizontal mirror)
SPO2_ARC_BOX = (330, 314, 412, 398)   # 82x84

CREST_BOX = (178, 62, 302, 144)       # 124x82 strictly inside white V-crest (dedicated 256-color palette!)
ECG_BOX = (126, 344, 228, 372)        # 102x28 dedicated crisp red ECG strip


def ensure_dirs():
    for sub in ["", "time", "date", "week_zh", "week_en", "data", "arcs_step", "arcs_bat", "arcs_bat_low", "arcs_spo2"]:
        os.makedirs(os.path.join(ASSETS_DIR, sub), exist_ok=True)


def load_font(path, size, index=0):
    return ImageFont.truetype(path, int(size), index=index)


def draw_rotated_text(base_img, text, cx, cy, angle_deg, font, fill):
    tmp = Image.new("RGBA", (360, 140), (0, 0, 0, 0))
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


def draw_curved_bottom_text(base_img, text, radius, center_x, center_y, font, fill, char_angle_deg=1.82):
    total_span = (len(text) - 1) * char_angle_deg
    start_a = 90 + total_span / 2
    for idx, ch in enumerate(text):
        if ch == " ":
            continue
        a_deg = start_a - idx * char_angle_deg
        rad = math.radians(a_deg)
        x = center_x + math.cos(rad) * radius
        y = center_y + math.sin(rad) * radius
        draw_rotated_text(base_img, ch, x, y, a_deg - 90, font, fill)


def draw_thick_arc(draw, cx, cy, radius, start_deg, end_deg, width, color):
    """Draw a mathematically solid, notch-free annular polygon arc with smooth circular endcaps."""
    if end_deg <= start_deg + 0.15:
        return
    steps = max(96, int(abs(end_deg - start_deg) * 4))
    r_out = radius + width / 2.0
    r_in = radius - width / 2.0
    outer_pts = []
    inner_pts = []
    for k in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * k / steps)
        ca, sa = math.cos(a), math.sin(a)
        outer_pts.append((cx + ca * r_out, cy + sa * r_out))
        inner_pts.append((cx + ca * r_in, cy + sa * r_in))
    poly = outer_pts + list(reversed(inner_pts))
    draw.polygon(poly, fill=color)
    r_cap = width / 2.0
    for deg in (start_deg, end_deg):
        a = math.radians(deg)
        px = cx + math.cos(a) * radius
        py = cy + math.sin(a) * radius
        draw.ellipse([px - r_cap, py - r_cap, px + r_cap, py + r_cap], fill=color)


def draw_mini_star_of_life(draw, cx, cy, r, color):
    bw = r * 0.45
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
    draw.rectangle([cx - r * 0.12, cy - r * 0.65, cx + r * 0.12, cy + r * 0.65], fill=C_WHITE)


def draw_shoe_icon(draw, x, y, s, color):
    pts = [
        (x + 2 * s, y + 15 * s),
        (x + 2 * s, y + 8 * s),
        (x + 6 * s, y + 2.5 * s),
        (x + 11 * s, y + 6 * s),
        (x + 16 * s, y + 7 * s),
        (x + 22 * s, y + 10.5 * s),
        (x + 24 * s, y + 15 * s),
    ]
    draw.polygon(pts, fill=color)
    draw.line([x + 1 * s, y + 17.5 * s, x + 25 * s, y + 17.5 * s], fill=color, width=int(2.2 * s))
    draw.line([x + 11.5 * s, y + 6.5 * s, x + 13.8 * s, y + 9.0 * s], fill=C_WING_BG, width=int(1.6 * s))
    draw.line([x + 15.0 * s, y + 7.5 * s, x + 17.3 * s, y + 10.0 * s], fill=C_WING_BG, width=int(1.6 * s))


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
    lw = max(2, int(size * 0.10))
    draw.line([
        (x + size * 0.14, y + size * 0.52),
        (x + size * 0.34, y + size * 0.52),
        (x + size * 0.43, y + size * 0.27),
        (x + size * 0.53, y + size * 0.73),
        (x + size * 0.63, y + size * 0.43),
        (x + size * 0.72, y + size * 0.52),
        (x + size * 0.87, y + size * 0.52),
    ], fill=C_WHITE, width=lw, joint="curve")


def draw_o2_droplet_icon(draw, x, y, size, color):
    cx = x + size * 0.5
    r = size * 0.36
    cy = y + size * 0.60
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    draw.polygon([
        (cx, y + size * 0.03),
        (cx - r * 0.96, cy - r * 0.22),
        (cx + r * 0.96, cy - r * 0.22),
    ], fill=color)
    f_o = load_font(FONT_SANS_BOLD, size * 0.38)
    f_2 = load_font(FONT_SANS_BOLD, size * 0.27)
    draw.text((cx - size * 0.25, cy - size * 0.24), "O", fill=C_WHITE, font=f_o)
    draw.text((cx + size * 0.07, cy - size * 0.05), "2", fill=C_WHITE, font=f_2)


def generate_crest_sprite():
    """Dedicated 124x82 opaque PNG for Maltese Cross + Star of Life (gets its own 256-color TGA palette!)."""
    w = CREST_BOX[2] - CREST_BOX[0]
    h = CREST_BOX[3] - CREST_BOX[1]
    W, H = w * SS, h * SS
    s = SS
    im = Image.new("RGB", (W, H), C_WHITE[:3])
    d = ImageDraw.Draw(im)
    cx, cy = W / 2, H / 2

    # 1. Crisp steel Maltese Cross wings (fits strictly inside 124px width)
    for sign in (-1, 1):
        notch = [
            (cx + sign * 20 * s, cy - 9.5 * s),
            (cx + sign * 37 * s, cy - 19 * s),
            (cx + sign * 50 * s, cy - 13 * s),
            (cx + sign * 47 * s, cy - 4.5 * s),
            (cx + sign * 54 * s, cy + 1 * s),
            (cx + sign * 47 * s, cy + 6.5 * s),
            (cx + sign * 50 * s, cy + 14 * s),
            (cx + sign * 37 * s, cy + 19 * s),
            (cx + sign * 20 * s, cy + 9.5 * s),
        ]
        d.polygon(notch, fill=C_MALTESE_FILL[:3], outline=C_MALTESE_EDGE[:3], width=int(2.2 * s))
        inner = [
            (cx + sign * 24 * s, cy - 6.5 * s),
            (cx + sign * 37 * s, cy - 13 * s),
            (cx + sign * 44 * s, cy - 8.5 * s),
            (cx + sign * 46 * s, cy + 0.5 * s),
            (cx + sign * 44 * s, cy + 9 * s),
            (cx + sign * 37 * s, cy + 13 * s),
            (cx + sign * 24 * s, cy + 6.5 * s),
        ]
        d.polygon(inner, outline=(172, 186, 202), width=int(1.5 * s))

    # 2. Star of Life (rich royal blue with crisp double white/blue border)
    for r, bw, col in [
        (32.0 * s, 16.2 * s, C_EMS_DARK[:3]),
        (30.0 * s, 14.2 * s, C_WHITE[:3]),
        (27.8 * s, 12.0 * s, C_EMS_BLUE[:3]),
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

    # 3. Bold, razor-sharp Rod of Asclepius (2.8px staff + coiled serpent)
    rod_w = 2.8 * s
    d.rounded_rectangle([cx - rod_w / 2, cy - 20.5 * s, cx + rod_w / 2, cy + 20.5 * s], radius=1.4 * s, fill=C_WHITE[:3])
    d.ellipse([cx - 3.0 * s, cy - 22.5 * s, cx + 3.0 * s, cy - 16.5 * s], fill=C_WHITE[:3])
    serpent = [
        (cx - 2.8 * s, cy - 14.5 * s),
        (cx + 5.4 * s, cy - 10.5 * s),
        (cx + 5.0 * s, cy - 5.2 * s),
        (cx - 5.6 * s, cy - 1.5 * s),
        (cx - 5.2 * s, cy + 3.8 * s),
        (cx + 4.6 * s, cy + 8.2 * s),
        (cx + 2.6 * s, cy + 13.5 * s),
        (cx - 1.0 * s, cy + 17.2 * s),
    ]
    d.line(serpent, fill=C_WHITE[:3], width=int(2.8 * s), joint="curve")
    d.ellipse([cx - 5.4 * s, cy - 17.0 * s, cx - 0.6 * s, cy - 12.4 * s], fill=C_WHITE[:3])

    out = im.resize((w, h), Image.Resampling.LANCZOS)
    out.save(os.path.join(ASSETS_DIR, "crest.png"), optimize=True)
    return out


def generate_ecg_sprite():
    """Dedicated 102x28 opaque ice-gray PNG for crisp glowing-red ECG pulse waveform."""
    w = ECG_BOX[2] - ECG_BOX[0]
    h = ECG_BOX[3] - ECG_BOX[1]
    W, H = w * SS, h * SS
    s = SS
    im = Image.new("RGB", (W, H), C_WING_BG[:3])
    d = ImageDraw.Draw(im)
    pts = [
        (2 * s, 15 * s),
        (16 * s, 15 * s),
        (20 * s, 10.5 * s),
        (24 * s, 15 * s),
        (28 * s, 18.5 * s),
        (32.5 * s, 3 * s),
        (37 * s, 25 * s),
        (41.5 * s, 15 * s),
        (50 * s, 15 * s),
        (54.5 * s, 11 * s),
        (58.5 * s, 15 * s),
        (63 * s, 18.5 * s),
        (67.5 * s, 3.5 * s),
        (72 * s, 24 * s),
        (76.5 * s, 15 * s),
        (83 * s, 11.5 * s),
        (87.5 * s, 15 * s),
        (100 * s, 15 * s),
    ]
    d.line(pts, fill=C_RED[:3], width=int(2.6 * s), joint="curve")
    out = im.resize((w, h), Image.Resampling.LANCZOS)
    out.save(os.path.join(ASSETS_DIR, "ecg.png"), optimize=True)
    return out


def generate_smooth_arc_sequences():
    """
    Generate 21 ultra-smooth 4x-supersampled curved arc PNGs (index 0..20 = 0%..100%)
    for Steps (red), Battery (teal + low-battery red), and SpO2 (deep navy).
    Each arc blends into opaque C_WING_BG inside a tight curved mask strictly within its wing
    (zero alpha fringing on the arc itself, zero overlap onto bezel/borders!).
    """
    cx = cy = 240 * SS
    s = SS

    specs = [
        ("arcs_step", STEP_ARC_BOX, 186, 198, 238, 9.0, C_RED),
        ("arcs_bat", BAT_ARC_BOX, 186, 302, 342, 9.0, C_TEAL),
        ("arcs_bat_low", BAT_ARC_BOX, 186, 302, 342, 9.0, C_RED),
        ("arcs_spo2", SPO2_ARC_BOX, 180, 28, 54, 8.2, C_SPO2_BLUE),
    ]

    for folder, box, radius, a_start, a_end, lw, active_col in specs:
        x0, y0, x1, y1 = box
        bw, bh = x1 - x0, y1 - y0
        lcx = cx - x0 * s
        lcy = cy - y0 * s

        # Build crisp curved sector alpha mask (slightly wider than track by +2.5px, strictly inside R=194)
        mask_hi = Image.new("L", (bw * s, bh * s), 0)
        md = ImageDraw.Draw(mask_hi)
        draw_thick_arc(md, lcx, lcy, radius * s, a_start, a_end, (lw + 3.0) * s, 255)
        mask_1x = mask_hi.resize((bw, bh), Image.Resampling.NEAREST)

        for step in range(21):
            im = Image.new("RGB", (bw * s, bh * s), C_WING_BG[:3])
            d = ImageDraw.Draw(im)
            # Background track
            draw_thick_arc(d, lcx, lcy, radius * s, a_start, a_end, lw * s, C_TRACK[:3])
            # Active filled portion
            if step > 0:
                frac = step / 20.0
                fill_end = a_start + (a_end - a_start) * frac
                draw_thick_arc(d, lcx, lcy, radius * s, a_start, fill_end, lw * s, active_col[:3])
            out = im.resize((bw, bh), Image.Resampling.LANCZOS).convert("RGBA")
            out.putalpha(mask_1x)
            out.save(os.path.join(ASSETS_DIR, folder, f"{step}.png"), optimize=True)


def generate_background():
    W = 480 * SS
    cx = cy = 240 * SS
    s = SS
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 1. Outer precision bezel ring (R=240) & pure bright white inner dial (R=203)
    d.ellipse([0, 0, W - 1, W - 1], fill=C_BEZEL_BG)
    d.ellipse([2 * s, 2 * s, W - 2 * s, W - 2 * s], outline=(196, 206, 218, 255), width=int(2.0 * s))
    d.ellipse([37 * s, 37 * s, W - 37 * s, W - 37 * s], fill=C_WHITE, outline=C_RIM_DARK, width=int(2.0 * s))

    # 2. AMOLED-Optimized 60-Tick Precision Bezel (every tick >= 1.8px — zero shimmer!)
    for i in range(60):
        angle_deg = i * 6 - 90
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        r_out = 236 * s
        if i % 15 == 0:
            # 60, 15, 30, 45 bold Fire Rescue crimson cardinal blocks
            r_in = 222 * s
            w = int(4.2 * s)
            col = C_RED
        elif i % 5 == 0:
            # 05, 10, 20, 25... crisp red 5-second markers
            r_in = 223.5 * s
            w = int(2.8 * s)
            col = C_RED
        else:
            # Crisp 1-second steel ticks (>= 1.8px wide so never breaks on PenTile AMOLED)
            r_in = 227.5 * s
            w = int(1.8 * s)
            col = C_TICK_DARK
        d.line([cx + ca * r_in, cy + sa * r_in, cx + ca * r_out, cy + sa * r_out], fill=col, width=w)

    # 3. Bold Crisp Radial Bezel Numerals (60, 05, 10, ..., 55) along R = 213
    f_bezel = load_font(FONT_SANS_BOLD, 12.5 * s)
    for sec in range(0, 60, 5):
        lbl = "60" if sec == 0 else f"{sec:02d}"
        a_deg = sec * 6 - 90
        rad = math.radians(a_deg)
        tx = cx + math.cos(rad) * (213 * s)
        ty = cy + math.sin(rad) * (213 * s)
        rot = sec * 6 if sec <= 15 or sec >= 45 else sec * 6 - 180
        if sec == 15:
            rot = 90
        elif sec == 45:
            rot = -90
        elif sec == 30:
            rot = 0
        col = C_INK if sec % 15 == 0 else C_INK_SUB
        draw_rotated_text(img, lbl, tx, ty, rot, f_bezel, col)

    d = ImageDraw.Draw(img)

    # 4. Recessed Cool Steel-Ice Wings & Lower Vital Signs Tray
    panels = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panels)
    pd.rectangle([38 * s, 48 * s, 442 * s, 190 * s], fill=C_WING_BG)
    # Central pure-white V-crest cutout
    pd.polygon([(146 * s, 40 * s), (334 * s, 40 * s), (299 * s, 192 * s), (181 * s, 192 * s)], fill=(0, 0, 0, 0))
    # Lower recessed vital signs tray (y = 310..394)
    pd.rounded_rectangle([54 * s, 310 * s, 426 * s, 404 * s], radius=16 * s, fill=C_WING_BG)

    # Clip strictly inside R = 197 and cut bottom cleanly at y = 394
    clip_mask = Image.new("L", (W, W), 0)
    cmd = ImageDraw.Draw(clip_mask)
    cmd.ellipse([43 * s, 43 * s, 437 * s, 437 * s], fill=255)
    cmd.rectangle([0, 394 * s, W, W], fill=0)
    panels.putalpha(Image.composite(panels.split()[3], Image.new("L", (W, W), 0), clip_mask))
    img.alpha_composite(panels)

    d = ImageDraw.Draw(img)
    # Crisp 2px machined wing borders & dividers
    d.line([148 * s, 58 * s, 182 * s, 190 * s], fill=C_WING_BORDER, width=int(2.0 * s))
    d.line([332 * s, 58 * s, 298 * s, 190 * s], fill=C_WING_BORDER, width=int(2.0 * s))
    d.line([48 * s, 190 * s, 182 * s, 190 * s], fill=C_WING_BORDER, width=int(2.0 * s))
    d.line([298 * s, 190 * s, 432 * s, 190 * s], fill=C_WING_BORDER, width=int(2.0 * s))
    # Subtle red/blue rescue signature accents under central crest
    d.rounded_rectangle([208 * s, 188.5 * s, 238 * s, 191.5 * s], radius=1.5 * s, fill=C_RED)
    d.rounded_rectangle([242 * s, 188.5 * s, 272 * s, 191.5 * s], radius=1.5 * s, fill=C_EMS_BLUE)

    # Lower tray crisp top border & center divider
    d.line([78 * s, 310 * s, 402 * s, 310 * s], fill=C_WING_BORDER, width=int(2.0 * s))
    d.line([240 * s, 318 * s, 240 * s, 386 * s], fill=(170, 184, 198, 255), width=int(2.0 * s))

    # 5. Top Center Title Text (below dedicated crest.png at y=62..144)
    f_fire = load_font(FONT_SANS_BOLD, 17.5 * s)
    f_sub = load_font(FONT_SANS_BOLD, 9.4 * s)
    for txt, fnt, ty in [("FIRE & EMT", f_fire, 147), ("EMERGENCY RESCUE", f_sub, 169)]:
        bb = d.textbbox((0, 0), txt, font=fnt)
        tw = bb[2] - bb[0]
        d.text((cx - tw / 2 - bb[0], ty * s), txt, fill=C_INK, font=fnt)

    # 6. Upper-Left Steps Wing Static Icon & Bold Clear Label
    draw_shoe_icon(d, 114 * s, 115 * s, s, C_INK)
    f_wlbl_en = load_font(FONT_SANS_BOLD, 11.5 * s)
    f_wlbl_zh = load_font(FONT_CJK_BOLD, 11.5 * s, index=2)
    d.text((88 * s, 169 * s), "STEPS", fill=C_INK_SUB, font=f_wlbl_en)
    d.text((135 * s, 168 * s), "步數", fill=C_INK_SUB, font=f_wlbl_zh)

    # 7. Upper-Right Battery Wing Static Icon & Bold Clear Label
    d.rounded_rectangle([342 * s, 119 * s, 370 * s, 134 * s], radius=3 * s, outline=C_INK, width=int(2.4 * s))
    d.rounded_rectangle([370 * s, 123 * s, 374 * s, 130 * s], radius=1.2 * s, fill=C_INK)
    d.text((316 * s, 169 * s), "BATTERY", fill=C_INK_SUB, font=f_wlbl_en)
    d.text((378 * s, 168 * s), "電量", fill=C_INK_SUB, font=f_wlbl_zh)

    # 8. Crisp Red Colon before Seconds (`:56`)
    r_col = 4.2 * s
    d.ellipse([343 * s - r_col, 245 * s - r_col, 343 * s + r_col, 245 * s + r_col], fill=C_RED)
    d.ellipse([343 * s - r_col, 265 * s - r_col, 343 * s + r_col, 265 * s + r_col], fill=C_RED)

    # 9. Crisp Vertical Divider `|` between Chinese & English Date
    d.line([240 * s, 286 * s, 240 * s, 304 * s], fill=C_TICK_DARK, width=int(2.0 * s))

    # 10. Bottom-Left HR Static Elements (Bold Red Heart + BPM + Bold Label; ECG is separate crisp sprite!)
    draw_heart_ecg_icon(d, 108 * s, 317 * s, 25 * s, C_RED)
    f_bpm = load_font(FONT_SANS_BOLD, 14 * s)
    d.text((189 * s, 325 * s), "BPM", fill=C_INK, font=f_bpm)
    f_blbl_en = load_font(FONT_SANS_BOLD, 11.2 * s)
    f_blbl_zh = load_font(FONT_CJK_BOLD, 11.2 * s, index=2)
    d.text((126 * s, 374 * s), "HEART RATE", fill=C_INK_SUB, font=f_blbl_en)
    d.text((206 * s, 373 * s), "心率", fill=C_INK_SUB, font=f_blbl_zh)

    # 11. Bottom-Right SpO2 Static Elements (Bold O2 Droplet + SpO2 Labels)
    draw_o2_droplet_icon(d, 323 * s, 316 * s, 27 * s, C_SPO2_BLUE)
    f_spo2_mid = load_font(FONT_SANS_BOLD, 14 * s)
    d.text((274 * s, 348 * s), "SpO2", fill=C_INK, font=f_spo2_mid)
    d.text((261 * s, 374 * s), "SpO2", fill=C_INK_SUB, font=f_blbl_en)
    d.text((298 * s, 373 * s), "血氧", fill=C_INK_SUB, font=f_blbl_zh)

    # 12. Bottom Mini Star of Life & Crisp Bolder Curved Signature Text
    draw_mini_star_of_life(d, cx, 408 * s, 8.6 * s, (132, 146, 162, 255))
    f_sig = load_font(FONT_SANS_BOLD, 9.2 * s)
    draw_curved_bottom_text(
        img,
        "AMAZFIT BALANCE  |  EMT SPECIAL EDITION",
        radius=191 * s,
        center_x=cx,
        center_y=cy,
        font=f_sig,
        fill=C_INK_SUB,
        char_angle_deg=1.78,
    )

    # Strict circular alpha clip at R = 240
    mask = Image.new("L", (W, W), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, W - 1, W - 1], fill=255)
    img.putalpha(Image.composite(img.split()[3], Image.new("L", (W, W), 0), mask))

    out = img.resize((480, 480), Image.Resampling.LANCZOS)
    out.save(os.path.join(ASSETS_DIR, "bg.png"), optimize=True)
    return out


def render_opaque_glyph_png(
    text,
    font_path,
    font_size,
    width,
    height,
    fg_color,
    bg_color,
    out_path,
    font_index=0,
    y_offset=0,
    align_left=False,
    condense_x=1.0,
):
    """
    Render a 100% OPAQUE pre-blended RGB glyph (ZERO semi-transparent alpha edge!).
    Optional condense_x (< 1.0) produces tall, sleek tactical condensed numerals.
    """
    bg_rgb = bg_color[:3]
    fg_rgb = fg_color[:3]
    W, H = width * SS, height * SS
    f = load_font(font_path, font_size * SS, index=font_index)

    if condense_x < 0.99:
        # Render wider onto opaque bg, then horizontally condense smoothly
        wide_w = int(round(W / condense_x))
        im_w = Image.new("RGB", (wide_w, H), bg_rgb)
        dw = ImageDraw.Draw(im_w)
        bbox = dw.textbbox((0, 0), text, font=f)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = (wide_w - tw) / 2 - bbox[0]
        ty = (H - th) / 2 - bbox[1] + y_offset * SS
        dw.text((tx, ty), text, fill=fg_rgb, font=f)
        im = im_w.resize((width, height), Image.Resampling.LANCZOS)
    else:
        im_hi = Image.new("RGB", (W, H), bg_rgb)
        d = ImageDraw.Draw(im_hi)
        bbox = d.textbbox((0, 0), text, font=f)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = (2 * SS - bbox[0]) if align_left else ((W - tw) / 2 - bbox[0])
        ty = (H - th) / 2 - bbox[1] + y_offset * SS
        d.text((tx, ty), text, fill=fg_rgb, font=f)
        im = im_hi.resize((width, height), Image.Resampling.LANCZOS)

    im.save(out_path, optimize=True)


def generate_time_sprites():
    # Tall, sleek condensed tactical HH:MM digits: 54x88 on opaque pure white!
    for i in range(10):
        render_opaque_glyph_png(
            str(i), FONT_SANS_BOLD, 86, 54, 88, C_INK, C_WHITE,
            os.path.join(ASSETS_DIR, "time", f"{i}.png"),
            condense_x=0.84,
        )

    # Crisp opaque white colon: 18x88 with bold rounded square-dot pips
    W, H = 18 * SS, 88 * SS
    im = Image.new("RGB", (W, H), C_WHITE[:3])
    d = ImageDraw.Draw(im)
    r = 5.4 * SS
    cx = W / 2
    d.rounded_rectangle([cx - r, 27 * SS - r, cx + r, 27 * SS + r], radius=3.0 * SS, fill=C_INK[:3])
    d.rounded_rectangle([cx - r, 61 * SS - r, cx + r, 61 * SS + r], radius=3.0 * SS, fill=C_INK[:3])
    im.resize((18, 88), Image.Resampling.LANCZOS).save(os.path.join(ASSETS_DIR, "time", "colon.png"), optimize=True)

    # Tall sleek Fire Rescue Red seconds digits: 32x48 on opaque pure white!
    for i in range(10):
        render_opaque_glyph_png(
            str(i), FONT_SANS_BOLD, 48, 32, 48, C_RED, C_WHITE,
            os.path.join(ASSETS_DIR, "time", f"s{i}.png"),
            condense_x=0.86,
        )

    # Bold AM / PM badges on opaque white: 46x24
    render_opaque_glyph_png("AM", FONT_SANS_BOLD, 21, 46, 24, C_INK, C_WHITE, os.path.join(ASSETS_DIR, "time", "am.png"), condense_x=0.90)
    render_opaque_glyph_png("PM", FONT_SANS_BOLD, 21, 46, 24, C_INK, C_WHITE, os.path.join(ASSETS_DIR, "time", "pm.png"), condense_x=0.90)


def generate_date_and_week_sprites():
    # Crisp larger opaque-white date digits: 13x22
    for i in range(10):
        render_opaque_glyph_png(
            str(i), FONT_SANS_BOLD, 18.5, 13, 22, C_INK, C_WHITE,
            os.path.join(ASSETS_DIR, "date", f"{i}.png"),
            condense_x=0.90,
        )
    render_opaque_glyph_png("月", FONT_CJK_BOLD, 17, 19, 22, C_INK, C_WHITE, os.path.join(ASSETS_DIR, "date", "month.png"), font_index=2, y_offset=-1)
    render_opaque_glyph_png("日", FONT_CJK_BOLD, 17, 19, 22, C_INK, C_WHITE, os.path.join(ASSETS_DIR, "date", "day.png"), font_index=2, y_offset=-1)

    months_en = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    for idx, m in enumerate(months_en, start=1):
        render_opaque_glyph_png(
            m, FONT_SANS_BOLD, 17, 46, 22, C_INK, C_WHITE,
            os.path.join(ASSETS_DIR, "date", f"en_m{idx}.png"),
            align_left=True,
        )

    weekdays_zh = ["週一", "週二", "週三", "週四", "週五", "週六", "週日"]
    for idx, w in enumerate(weekdays_zh):
        col = C_RED if idx >= 5 else C_INK
        render_opaque_glyph_png(
            w, FONT_CJK_BOLD, 17, 38, 22, col, C_WHITE,
            os.path.join(ASSETS_DIR, "week_zh", f"{idx}.png"), font_index=2, y_offset=-1,
        )

    weekdays_en = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    for idx, w in enumerate(weekdays_en):
        col = C_RED if idx >= 5 else C_INK
        render_opaque_glyph_png(
            w, FONT_SANS_BOLD, 17, 46, 22, col, C_WHITE,
            os.path.join(ASSETS_DIR, "week_en", f"{idx}.png"),
        )


def generate_data_sprites():
    # Wing metrics (Steps & Battery) — opaque C_WING_BG (#E8EEF4) for ZERO fringing!
    for i in range(10):
        render_opaque_glyph_png(
            str(i), FONT_SANS_BOLD, 22.5, 14, 24, C_INK, C_WING_BG,
            os.path.join(ASSETS_DIR, "data", f"wing_{i}.png"),
            condense_x=0.88,
        )
    render_opaque_glyph_png("%", FONT_SANS_BOLD, 20, 20, 24, C_INK, C_WING_BG, os.path.join(ASSETS_DIR, "data", "wing_pct.png"))

    # Vital metrics (Heart Rate & SpO2) — larger 17x28 opaque C_WING_BG (#E8EEF4)!
    for i in range(10):
        render_opaque_glyph_png(
            str(i), FONT_SANS_BOLD, 26, 17, 28, C_INK, C_WING_BG,
            os.path.join(ASSETS_DIR, "data", f"vital_{i}.png"),
            condense_x=0.88,
        )
    render_opaque_glyph_png("%", FONT_SANS_BOLD, 21, 21, 28, C_INK, C_WING_BG, os.path.join(ASSETS_DIR, "data", "vital_pct.png"))
    render_opaque_glyph_png("--", FONT_SANS_BOLD, 22, 30, 28, C_MUTED, C_WING_BG, os.path.join(ASSETS_DIR, "data", "vital_dash.png"))

    # Transparent 8x8 click target for IMG_CLICK
    Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(os.path.join(ASSETS_DIR, "data", "empty.png"))


def generate_composite_preview_and_icon(bg_img):
    """Compose a pixel-exact 480x480 preview using the real split-layer & opaque sprites."""
    comp = bg_img.copy()

    def paste(rel_path, x, y):
        sp = Image.open(os.path.join(ASSETS_DIR, rel_path)).convert("RGBA")
        comp.alpha_composite(sp, (int(x), int(y)))
        return sp.width

    # Split-layer high-palette sprites
    paste("crest.png", CREST_BOX[0], CREST_BOX[1])
    paste("ecg.png", ECG_BOX[0], ECG_BOX[1])

    # Pre-rendered ultra-smooth arcs (Step 85% = 17, Bat 85% = 17, SpO2 98% = 20)
    paste("arcs_step/17.png", STEP_ARC_BOX[0], STEP_ARC_BOX[1])
    paste("arcs_bat/17.png", BAT_ARC_BOX[0], BAT_ARC_BOX[1])
    paste("arcs_spo2/20.png", SPO2_ARC_BOX[0], SPO2_ARC_BOX[1])

    # Battery icon inner fill (85% -> 18px of 21px)
    d = ImageDraw.Draw(comp)
    d.rounded_rectangle([345, 122, 345 + 18, 131], radius=2, fill=C_INK)

    # Steps: 8426 centered in upper-left wing
    x = 97
    for p in ["data/wing_8.png", "data/wing_4.png", "data/wing_2.png", "data/wing_6.png"]:
        x += paste(p, x, 139) + 1

    # Battery: 85% centered in upper-right wing
    x = 333
    for p in ["data/wing_8.png", "data/wing_5.png", "data/wing_pct.png"]:
        x += paste(p, x, 139) + 1

    # Hero Time: 12:34 (x=82, y=194)
    x = 82
    for p in ["time/1.png", "time/2.png", "time/colon.png", "time/3.png", "time/4.png"]:
        x += paste(p, x, 194) + 2

    # PM badge above seconds (x=356, y=202)
    paste("time/pm.png", 356, 202)

    # Red Seconds: 56 (x=351, y=230)
    x = 351
    for p in ["time/s5.png", "time/s6.png"]:
        x += paste(p, x, 230) + 1

    # Chinese Date + Weekday: 12月24日 週四
    x = 92
    for p in ["date/1.png", "date/2.png", "date/month.png", "date/2.png", "date/4.png", "date/day.png"]:
        x += paste(p, x, 284) + 1
    paste("week_zh/3.png", 194, 284)

    # English Date + Weekday: DEC 24 THU
    x = 250
    for p in ["date/en_m12.png", "date/2.png", "date/4.png"]:
        x += paste(p, x, 284) + 1
    paste("week_en/3.png", 331, 284)

    # Heart Rate: 74 (right-aligned next to BPM x=189)
    x = 149
    for p in ["data/vital_7.png", "data/vital_4.png"]:
        x += paste(p, x, 315) + 1

    # SpO2: 98% (right-aligned next to O2 droplet x=323)
    x = 263
    for p in ["data/vital_9.png", "data/vital_8.png", "data/vital_pct.png"]:
        x += paste(p, x, 315) + 1

    comp.save(os.path.join(ROOT_DIR, "preview_480.png"), optimize=True)
    comp.resize((324, 324), Image.Resampling.LANCZOS).save(os.path.join(ASSETS_DIR, "icon.png"), optimize=True)


def main():
    ensure_dirs()
    bg = generate_background()
    generate_crest_sprite()
    generate_ecg_sprite()
    generate_smooth_arc_sequences()
    generate_time_sprites()
    generate_date_and_week_sprites()
    generate_data_sprites()
    generate_composite_preview_and_icon(bg)
    print("v2.0 Ultra-Sharp AMOLED EMT Special Edition assets generated successfully!")


if __name__ == "__main__":
    main()
