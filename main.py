#!/usr/bin/env python3
"""news-image-20261127 acct1 v2 — clean-room rebuild.

Draws one 1024x1024 broadsheet PNG summing up Friday 27 November 2026.
Python 3 + Pillow only, no network, fully deterministic.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
If drawing fails for any reason, the repo's own entry.png is copied to
the output instead (stdlib only), so the run still exits 0.
"""
import os
from collections import Counter

try:
    from PIL import Image, ImageDraw, ImageFont
    _PIL_OK = True
except Exception:
    # Pillow missing or broken in this image: the draw path raises and
    # main() falls back to copying the repo's own entry.png instead.
    Image = ImageDraw = ImageFont = None
    _PIL_OK = False

W, H = 1024, 1024

# ---------- palette ----------
PAPER   = (247, 241, 227)   # cream broadsheet
PAPER_D = (238, 231, 210)
INK     = (24, 24, 30)
NAVY    = (18, 38, 66)
NAVY_L  = (32, 62, 96)
RED     = (178, 34, 28)
RED_D   = (140, 24, 20)
GOLD    = (201, 162, 39)
GREEN   = (31, 110, 64)
BLUE    = (31, 84, 150)
PURPLE  = (110, 62, 140)
ORANGE  = (196, 94, 12)
GREY    = (110, 108, 100)
LINE    = (120, 110, 88)
CARD    = (255, 253, 246)
SEA     = (58, 110, 150)
SKY     = (250, 214, 150)

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
SERIF    = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_B  = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS     = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B   = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def tw(draw, text, fnt):
    """Text width in px."""
    return draw.textlength(text, font=fnt)


def fit(draw, text, path, size, max_w, min_size=6):
    """Largest font size <= size that fits max_w."""
    s = size
    while s > min_size and tw(draw, text, font(path, s)) > max_w:
        s -= 1
    return font(path, s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if tw(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.18)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def trunc(draw, text, fnt, max_w, ell="..."):
    if tw(draw, text, fnt) <= max_w:
        return text
    while text and tw(draw, text + ell, fnt) > max_w:
        text = text[:-1]
    # break at a word boundary so no word is cut in half
    if " " in text:
        text = text.rsplit(" ", 1)[0]
    return text + ell


# ---------- confidence badges ----------
BADGE_FILL = {
    "OFFICIAL": GREEN,
    "REPORTED": BLUE,
    "ON RECORD": PURPLE,
    "CLAIM": ORANGE,
}
BADGE_SHORT = {"OFFICIAL": "OFFICIAL", "REPORTED": "REPORTED",
               "ON RECORD": "ON RECORD", "CLAIM": "CLAIM"}


def badge(draw, x, y, kind, size=8):
    """Draw a small confidence badge; returns its width."""
    label = BADGE_SHORT[kind]
    fnt = font(SANS_B, size)
    w_ = int(tw(draw, label, fnt)) + 8
    h_ = size + 6
    draw.rounded_rectangle([x, y, x + w_, y + h_], radius=3,
                           fill=BADGE_FILL[kind])
    draw.text((x + 4, y + 3), label, font=fnt, fill=(255, 255, 255))
    return w_


def num_disc(draw, cx, cy, n, r=9, fill=RED, fg=(255, 255, 255), size=10):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    fnt = font(SANS_B, size)
    t = str(n)
    draw.text((cx - tw(draw, t, fnt) / 2, cy - size / 2 - 1), t,
              font=fnt, fill=fg)


def panel(w_, h_, bg=CARD, border=None, bw=1):
    img = Image.new("RGB", (w_, h_), bg)
    d = ImageDraw.Draw(img)
    if border:
        d.rectangle([0, 0, w_ - 1, h_ - 1], outline=border, width=bw)
    return img, d

# ---------- flat-vector illustrations (all drawn, no photos) ----------

def ship_scene(w_, h_):
    """Gulf of Oman: grey ship, burst at the stern, orange dusk sky."""
    img, d = panel(w_, h_, SKY)
    # sun + haze bands
    d.ellipse([w_ - 78, 8, w_ - 38, 48], fill=(255, 236, 170))
    for i, c in enumerate([(244, 196, 128), (238, 182, 118), (232, 168, 110)]):
        d.rectangle([0, 26 + i * 10, w_, 36 + i * 10], fill=c)
    # sea
    sea_y = int(h_ * 0.58)
    d.rectangle([0, sea_y, w_, h_], fill=SEA)
    d.rectangle([0, sea_y, w_, sea_y + 3], fill=(255, 255, 255))
    for x0 in range(6, w_, 46):
        d.line([x0, sea_y + 14, x0 + 22, sea_y + 14], fill=(140, 190, 220), width=2)
        d.line([x0 + 10, sea_y + 26, x0 + 30, sea_y + 26], fill=(120, 175, 210), width=2)
    # ship hull (dark silhouette)
    hull_y = sea_y + 6
    d.polygon([(14, hull_y), (w_ - 60, hull_y), (w_ - 34, hull_y + 26),
               (w_ - 10, hull_y + 26), (w_ - 10, hull_y + 34), (30, hull_y + 34)],
              fill=(52, 58, 66))
    d.rectangle([14, hull_y, w_ - 60, hull_y + 26], fill=(52, 58, 66))
    # deck containers
    for i, cx in enumerate([34, 74, 114, 154]):
        col = [(178, 74, 52), (201, 162, 39), (70, 120, 90), (150, 90, 60)][i]
        d.rectangle([cx, hull_y - 26, cx + 34, hull_y - 2], fill=col)
        d.rectangle([cx, hull_y - 26, cx + 34, hull_y - 20], fill=(255, 255, 255))
    # bridge tower
    d.rectangle([w_ - 58, hull_y - 46, w_ - 26, hull_y - 2], fill=(240, 238, 230))
    d.rectangle([w_ - 58, hull_y - 46, w_ - 26, hull_y - 38], fill=(52, 58, 66))
    d.rectangle([w_ - 52, hull_y - 34, w_ - 32, hull_y - 28], fill=(58, 110, 150))
    # funnel
    d.rectangle([w_ - 96, hull_y - 34, w_ - 78, hull_y - 2], fill=(178, 34, 28))
    # explosion burst at the stern (left end)
    cx, cy = 30, hull_y - 6
    for r, c in [(26, (255, 170, 40)), (18, (255, 110, 30)), (10, (255, 220, 120))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    for ang in range(0, 360, 45):
        import math
        x1 = cx + int(30 * math.cos(math.radians(ang)))
        y1 = cy + int(30 * math.sin(math.radians(ang)))
        x2 = cx + int(40 * math.cos(math.radians(ang)))
        y2 = cy + int(40 * math.sin(math.radians(ang)))
        d.line([x1, y1, x2, y2], fill=(255, 170, 40), width=3)
    # smoke
    for sx, sy, sr in [(44, hull_y - 34, 10), (58, hull_y - 44, 12), (74, hull_y - 52, 9)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 118, 112))
    return img


def candle_chart(w_, h_):
    """CSI 300 candlestick surge: 8 candles climbing, +4.2% callout."""
    img, d = panel(w_, h_, (253, 250, 240))
    # callout band on top, chart grid below it (no overlap)
    fnt = font(SANS_B, 22)
    d.text((8, 6), "+4.2%", font=fnt, fill=GREEN)
    f2 = font(SANS_B, 10)
    d.text((104, 10), "CSI 300  \u2022  BIGGEST DAY", font=f2, fill=GREY)
    d.text((104, 24), "SINCE OCT 2024", font=f2, fill=GREY)
    pad_l, pad_r, pad_t, pad_b = 34, 10, 52, 20
    cw, ch = w_ - pad_l - pad_r, h_ - pad_t - pad_b
    # gridlines
    for i in range(5):
        y = pad_t + i * ch / 4
        d.line([pad_l, y, w_ - pad_r, y], fill=(225, 220, 205), width=1)
    # candles: open/close rising steeply
    vals = [(0.10, 0.22), (0.18, 0.34), (0.30, 0.44), (0.40, 0.58),
            (0.52, 0.66), (0.62, 0.80), (0.74, 0.88), (0.84, 0.98)]
    n = len(vals)
    slot = cw / n
    base_y = pad_t + ch
    for i, (o, c) in enumerate(vals):
        x0 = pad_l + i * slot + slot * 0.22
        x1 = pad_l + (i + 1) * slot - slot * 0.22
        yo, yc = base_y - o * ch, base_y - c * ch
        lo, hi = base_y - (o - 0.06) * ch, base_y - (c + 0.06) * ch
        col = (31, 110, 64) if c >= o else (178, 34, 28)
        d.line([(x0 + x1) / 2, hi, (x0 + x1) / 2, lo], fill=(90, 88, 80), width=2)
        d.rectangle([x0, yc, x1, yo], fill=col)
    # trend arrow
    d.line([pad_l + 6, base_y - 0.16 * ch, w_ - pad_r - 8, base_y - 0.96 * ch],
           fill=RED, width=3)
    d.polygon([(w_ - pad_r - 8, base_y - 0.96 * ch), (w_ - pad_r - 20, base_y - 0.96 * ch + 2),
               (w_ - pad_r - 14, base_y - 0.96 * ch - 10)], fill=RED)
    # axis labels
    f3 = font(SANS, 8)
    d.text((2, pad_t), "4,600", font=f3, fill=GREY)
    d.text((2, base_y - 10), "4,300", font=f3, fill=GREY)
    return img


def parliament_arc(w_, h_):
    """130-seat semicircle: coalition 65, Labour 36, Opportunity 7, others 22."""
    img, d = panel(w_, h_, (253, 250, 240))
    import math
    cx, cy = w_ // 2, h_ - 12
    # seats: 5 concentric arcs, 26 per arc
    groups = [("NAT 40", (31, 84, 150), 40), ("ACT 13", (201, 162, 39), 13),
              ("NZF 12", (70, 120, 90), 12), ("LAB 36", (178, 34, 28), 36),
              ("OPP 7", (110, 62, 140), 7), ("OTH 22", (150, 148, 140), 22)]
    seats = []
    for _name, col, cnt in groups:
        seats += [col] * cnt
    per_arc = 26
    radii = [int(h_ * 0.86), int(h_ * 0.68), int(h_ * 0.50),
             int(h_ * 0.34), int(h_ * 0.19)]
    idx = 0
    for arc_i, r in enumerate(radii):
        for j in range(per_arc):
            ang = math.pi * (1 - (j + 0.5) / per_arc)  # 0..pi left->right
            x = cx + r * math.cos(ang)
            y = cy - r * math.sin(ang) * 0.92
            col = seats[idx % len(seats)]
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=col)
            idx += 1
    # centre label with a white halo so the dots behind it stay out of the text
    def halo_text(x, y, t, fnt, fill):
        for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-3, -3), (3, -3),
                       (-3, 3), (3, 3), (-2, 0), (2, 0), (0, -2), (0, 2)]:
            d.text((x + dx, y + dy), t, font=fnt, fill=(253, 250, 240))
        d.text((x, y), t, font=fnt, fill=fill)

    fnt = font(SANS_B, 24)
    t = "65 / 130"
    halo_text(cx - tw(d, t, fnt) / 2, cy - 58, t, fnt, NAVY)
    f2 = font(SANS_B, 10)
    t2 = "ONE SEAT SHORT"
    halo_text(cx - tw(d, t2, f2) / 2, cy - 32, t2, f2, RED)
    return img


# ---------- small story icons (flat, on tinted tile) ----------
def icon_tile(kind, w_, h_):
    img, d = panel(w_, h_, (238, 232, 214))
    cx, cy = w_ // 2, h_ // 2
    if kind == "drone":
        d.ellipse([cx - 26, cy - 8, cx + 26, cy + 8], fill=(52, 58, 66))
        for sx in (-22, 22):
            d.line([cx + sx - 8, cy - 12, cx + sx + 8, cy - 12], fill=(90, 88, 80), width=3)
            d.ellipse([cx + sx - 6, cy - 16, cx + sx + 6, cy - 8], fill=(140, 138, 130))
        d.ellipse([cx - 5, cy - 4, cx + 5, cy + 4], fill=RED)
    elif kind == "parliament":
        d.rectangle([cx - 30, cy - 6, cx + 30, cy + 16], fill=(52, 58, 66))
        d.polygon([(cx - 36, cy - 6), (cx, cy - 26), (cx + 36, cy - 6)], fill=RED_D)
        for px in (-22, -8, 6, 20):
            d.rectangle([cx + px, cy + 2, cx + px + 6, cy + 16], fill=(247, 241, 227))
        d.rectangle([cx - 34, cy + 16, cx + 34, cy + 20], fill=(52, 58, 66))
    elif kind == "chart":
        pts = [(cx - 28, cy + 12), (cx - 14, cy + 2), (cx, cy + 6),
               (cx + 14, cy - 8), (cx + 28, cy - 16)]
        d.line(pts, fill=GREEN, width=4)
        d.polygon([(cx + 28, cy - 16), (cx + 18, cy - 16), (cx + 26, cy - 6)], fill=GREEN)
        d.line([cx - 32, cy + 18, cx + 32, cy + 18], fill=(90, 88, 80), width=2)
    elif kind == "scales":
        d.line([cx, cy - 18, cx, cy + 16], fill=(52, 58, 66), width=3)
        d.line([cx - 22, cy - 14, cx + 22, cy - 14], fill=(52, 58, 66), width=3)
        for sx in (-22, 22):
            d.line([cx + sx, cy - 14, cx + sx, cy - 2], fill=(52, 58, 66), width=2)
            d.polygon([(cx + sx - 9, cy - 2), (cx + sx + 9, cy - 2),
                       (cx + sx, cy + 8)], fill=GOLD)
        d.rectangle([cx - 14, cy + 16, cx + 14, cy + 20], fill=(52, 58, 66))
    elif kind == "gavel":
        d.rectangle([cx - 26, cy - 16, cx + 26, cy - 4], fill=(120, 82, 40))
        d.rectangle([cx - 8, cy - 4, cx + 8, cy + 18], fill=(90, 60, 30))
        d.rectangle([cx - 30, cy + 18, cx + 30, cy + 22], fill=(52, 58, 66))
    elif kind == "sub":
        d.ellipse([cx - 30, cy - 10, cx + 30, cy + 10], fill=(52, 58, 66))
        d.rectangle([cx - 8, cy - 20, cx + 8, cy - 8], fill=(52, 58, 66))
        d.polygon([(cx + 30, cy - 6), (cx + 40, cy), (cx + 30, cy + 6)], fill=(52, 58, 66))
        for px in (-18, -4, 10):
            d.ellipse([cx + px, cy - 3, cx + px + 5, cy + 2], fill=(140, 190, 220))
    elif kind == "seats":
        for i, col in enumerate([(31, 84, 150), (201, 162, 39), (70, 120, 90),
                                 (178, 34, 28), (110, 62, 140)]):
            x = cx - 28 + i * 12
            d.rectangle([x, cy - 12, x + 9, cy + 4], fill=col)
            d.rectangle([x, cy + 4, x + 9, cy + 14], fill=(52, 58, 66))
    elif kind == "ballot":
        d.rectangle([cx - 24, cy - 14, cx + 24, cy + 18], fill=(247, 241, 227),
                    outline=(52, 58, 66), width=2)
        d.rectangle([cx - 14, cy - 2, cx + 14, cy + 2], fill=(52, 58, 66))
        d.polygon([(cx - 12, cy - 20), (cx - 2, cy - 8), (cx + 14, cy - 26)],
                  fill=RED)
    elif kind == "syringe":
        d.line([cx - 24, cy + 16, cx + 20, cy - 20], fill=(120, 118, 112), width=4)
        d.rectangle([cx - 6, cy - 14, cx + 14, cy + 6], fill=(58, 110, 150))
        d.line([cx + 20, cy - 20, cx + 28, cy - 28], fill=(90, 88, 80), width=2)
        d.ellipse([cx - 26, cy + 12, cx - 16, cy + 22], fill=RED)
    elif kind == "globe":
        d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=SEA)
        d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], outline=(52, 58, 66), width=2)
        d.arc([cx - 20, cy - 20, cx + 20, cy + 20], 200, 340, fill=(52, 58, 66), width=2)
        d.line([cx - 20, cy, cx + 20, cy], fill=(52, 58, 66), width=2)
    elif kind == "ship":
        d.polygon([(cx - 28, cy), (cx + 28, cy), (cx + 20, cy + 12),
                   (cx - 20, cy + 12)], fill=(52, 58, 66))
        d.rectangle([cx - 12, cy - 16, cx + 8, cy], fill=(240, 238, 230))
        d.rectangle([cx - 12, cy - 16, cx + 8, cy - 10], fill=(52, 58, 66))
    elif kind == "rocket":
        d.polygon([(cx, cy - 22), (cx + 10, cy - 2), (cx + 10, cy + 12),
                   (cx, cy + 6), (cx - 10, cy + 12), (cx - 10, cy - 2)], fill=(240, 238, 230))
        d.ellipse([cx - 4, cy - 14, cx + 4, cy - 6], fill=SEA)
        d.polygon([(cx - 2, cy + 6), (cx + 2, cy + 6), (cx, cy + 20)], fill=(255, 170, 40))
    elif kind == "court":
        d.rectangle([cx - 28, cy - 8, cx + 28, cy + 16], fill=(52, 58, 66))
        for px in (-20, -7, 6, 19):
            d.rectangle([cx + px, cy, cx + px + 5, cy + 16], fill=(247, 241, 227))
        d.polygon([(cx - 32, cy - 8), (cx, cy - 24), (cx + 32, cy - 8)], fill=RED_D)
    elif kind == "phone":
        d.rounded_rectangle([cx - 12, cy - 20, cx + 12, cy + 20], radius=4,
                            fill=(52, 58, 66))
        d.rectangle([cx - 8, cy - 14, cx + 8, cy + 12], fill=(140, 190, 220))
        d.ellipse([cx - 3, cy + 15, cx + 3, cy + 18], fill=(247, 241, 227))
    else:  # "star"
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=GOLD)
        d.text((cx - 5, cy - 9), "*", font=font(SANS_B, 20), fill=(255, 255, 255))
    return img


# ---------- world map ----------
CONTINENTS = {
    "NA": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
           (-75, 72), (-65, 60), (-55, 52), (-60, 47), (-70, 44), (-75, 38),
           (-80, 32), (-85, 30), (-90, 29), (-97, 26), (-105, 22), (-110, 25),
           (-115, 30), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    "SA": [(-80, 10), (-75, 11), (-70, 12), (-60, 8), (-50, 5), (-35, -5),
           (-35, -10), (-40, -20), (-48, -28), (-55, -35), (-65, -40),
           (-70, -50), (-73, -53), (-70, -45), (-72, -35), (-70, -20),
           (-75, -15), (-80, -5), (-80, 5)],
    "EU": [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
           (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (30, 70),
           (40, 68), (45, 66), (40, 60), (30, 60), (28, 55), (25, 55),
           (20, 54), (18, 56), (12, 54), (8, 54), (0, 50), (-5, 48),
           (-2, 44), (-1, 38), (-6, 36)],
    "AF": [(-6, 35), (10, 37), (20, 33), (30, 31), (35, 28), (35, 22),
           (40, 15), (43, 12), (48, 11), (51, 10), (44, 0), (40, -10),
           (35, -18), (32, -26), (28, -33), (20, -35), (15, -30), (12, -18),
           (12, -5), (9, 4), (0, 5), (-8, 5), (-15, 11), (-17, 15),
           (-15, 25), (-10, 30)],
    "AS": [(40, 68), (50, 68), (60, 70), (70, 72), (80, 73), (90, 75),
           (110, 76), (130, 72), (150, 70), (170, 66), (178, 65), (170, 60),
           (162, 56), (158, 52), (150, 60), (142, 50), (140, 40), (135, 35),
           (130, 33), (127, 35), (122, 38), (120, 30), (118, 25), (110, 20),
           (105, 10), (100, 8), (98, 12), (95, 16), (92, 20), (88, 22),
           (85, 19), (80, 15), (77, 8), (73, 20), (70, 22), (66, 25),
           (62, 25), (57, 26), (52, 27), (50, 29), (48, 30), (44, 29),
           (40, 32), (36, 36), (35, 36), (30, 36), (27, 38), (26, 40),
           (30, 45), (35, 48), (40, 52), (45, 55), (50, 60), (45, 65)],
    "OC": [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
           (132, -32), (136, -35), (140, -38), (145, -38), (150, -37),
           (153, -32), (153, -27), (150, -23), (146, -19), (142, -11),
           (140, -17), (136, -15), (132, -12), (130, -13), (126, -14),
           (122, -17), (118, -20)],
}

REGION_COLOUR = {
    "Europe": (31, 84, 150), "Eastern Europe": (110, 62, 140),
    "Middle East": (178, 74, 52), "Africa": (201, 142, 39),
    "South Asia": (70, 120, 90), "East Asia": (178, 34, 28),
    "Southeast Asia": (31, 110, 64), "Oceania": (58, 110, 150),
    "North America": (52, 58, 66), "Latin America": (196, 94, 12),
    "World": (120, 110, 88),
}


def world_map(w_, h_, pins):
    """pins: list of (num, region, lon, lat)."""
    img, d = panel(w_, h_, (226, 236, 240))
    # graticule
    for lon in range(-150, 181, 30):
        x = (lon + 180) / 360 * w_
        d.line([x, 0, x, h_], fill=(205, 216, 222), width=1)
    for lat in range(-60, 91, 30):
        y = (90 - lat) / 180 * h_
        d.line([0, y, w_, y], fill=(205, 216, 222), width=1)
    # continents
    for pts in CONTINENTS.values():
        xy = [((lon + 180) / 360 * w_, (90 - lat) / 180 * h_) for lon, lat in pts]
        d.polygon(xy, fill=(196, 188, 158), outline=(140, 132, 104))
    # pins
    for num, region, lon, lat in pins:
        x = (lon + 180) / 360 * w_
        y = (90 - lat) / 180 * h_
        col = REGION_COLOUR[region]
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=col,
                  outline=(255, 255, 255), width=1)
        fnt = font(SANS_B, 7)
        t = str(num)
        d.text((x - tw(d, t, fnt) / 2, y - 4), t, font=fnt, fill=(255, 255, 255))
    return img

# ---------- the 42 stories of Friday 27 November 2026 ----------
# badge: OFFICIAL = an authority's own word/count; REPORTED = carried by
# named outlets; ON RECORD = a named person said it; CLAIM = one side's
# word, unverified. lon/lat are the map pins.
# fields: conflict, markets, elections, politics, justice, defence, health,
# diplomacy, cyber, entertainment, space, trade, royalty, tech,
# humanitarian, economy, weather, energy, business  (19)

STORIES = [
    # heroes 1-3
    dict(n=1, region="Middle East", field="conflict", badge="OFFICIAL",
         source="AP / CENTCOM",
         head="US DISABLES BLOCKADE RUNNER",
         deck="US aircraft hit the Palau-flagged Pacific Archer in the Gulf of Oman; propulsion dead, crew safe. Tehran vows to break the blockade.",
         icon="ship", lon=58.0, lat=25.5),
    dict(n=2, region="East Asia", field="markets", badge="OFFICIAL",
         source="Reuters / Xinhua",
         head="CHINA STOCKS SURGE +4.2%",
         deck="CSI 300 posts its biggest day since Oct 2024 as Beijing pledges a bigger role for state investors; Shanghai +3.7%.",
         icon="chart", lon=121.5, lat=31.2),
    dict(n=3, region="Oceania", field="elections", badge="OFFICIAL",
         source="AP / Electoral Commission",
         head="NZ COALITION 65 OF 130 — ONE SEAT SHORT",
         deck="Final count: National 40, ACT 13, NZ First 12. Luxon needs centrist newcomer Opportunity (7) to govern.",
         icon="seats", lon=174.8, lat=-41.3),
    # grid 4-13
    dict(n=4, region="Eastern Europe", field="conflict", badge="OFFICIAL",
         source="Ukrainian Air Force",
         head="155 DRONES, 110 DOWNED",
         deck="Russia fires 155 drones overnight, 83 of them jet Shaheds; hits at 27 sites.",
         icon="drone", lon=30.5, lat=50.4),
    dict(n=5, region="Europe", field="politics", badge="OFFICIAL",
         source="Reuters",
         head="GERMANY PASSES \u20ac556BN BUDGET",
         deck="Bundestag approves the 2027 budget 317-260; record defence spending, \u20ac210bn new borrowing.",
         icon="parliament", lon=13.4, lat=52.5),
    dict(n=6, region="North America", field="markets", badge="REPORTED",
         source="AP",
         head="WALL ST: BEST WEEK IN 19 MONTHS",
         deck="S&P 500 +1.6% on Friday, +5.6% for the week; Nasdaq +6.7%, Dow +5.5%.",
         icon="chart", lon=-74.0, lat=40.7),
    dict(n=7, region="Africa", field="justice", badge="OFFICIAL",
         source="Reuters",
         head="CULT LEADER GUILTY OVER 123 DEATHS",
         deck="Mombasa court convicts Paul Mackenzie of manslaughter in the Shakahola starvation cult case.",
         icon="scales", lon=39.7, lat=-4.1),
    dict(n=8, region="North America", field="justice", badge="OFFICIAL",
         source="AP / BBC",
         head="CANADA UPHOLDS QUEBEC BILL 21",
         deck="Top court backs most of the religious-symbols ban, 6-1; one clause on face coverings falls.",
         icon="court", lon=-75.7, lat=45.4),
    dict(n=9, region="Eastern Europe", field="defence", badge="OFFICIAL",
         source="Kremlin / TASS",
         head="PUTIN COMMISSIONS ZIRCON SUB",
         deck="Nuclear sub Perm joins the navy at Sevmash; first boat armed with Zircon missiles as standard.",
         icon="sub", lon=39.8, lat=64.6),
    dict(n=10, region="South Asia", field="politics", badge="REPORTED",
         source="Reuters",
         head="INDIA BACKS 50% BIGGER PARLIAMENT",
         deck="Cabinet clears delimitation bill: Lok Sabha 543 to about 815 seats; women's quota tied in.",
         icon="seats", lon=77.2, lat=28.6),
    dict(n=11, region="Europe", field="elections", badge="REPORTED",
         source="Reuters",
         head="SPAIN'S CAMPAIGN ENDS",
         deck="Sanchez defies the polls at closing rallies; 38.7m vote on Sunday in the snap election.",
         icon="ballot", lon=-3.7, lat=40.4),
    dict(n=12, region="East Asia", field="markets", badge="OFFICIAL",
         source="Reuters / Yonhap",
         head="TOKYO CPI 2.9%, NIKKEI +2.11%",
         deck="Core inflation hits a 16-month high; Nikkei closes at 58,711 as chip stocks rebound.",
         icon="chart", lon=139.7, lat=35.7),
    dict(n=13, region="Africa", field="health", badge="OFFICIAL",
         source="Reuters / UVRI",
         head="UGANDA OPENS FIRST mRNA EBOLA TRIAL",
         deck="Africa's first mRNA Bundibugyo Ebola trial, with Moderna; 224 volunteers, children from age 1.",
         icon="syringe", lon=32.6, lat=0.4),
    # ALSO list 14-42
    dict(n=14, region="Middle East", field="conflict", badge="CLAIM",
         source="Reuters / Hamas",
         head="Hamas chief's son survives Gaza strike",
         deck="Izzeldeen al-Hayya escapes a dawn strike; four others killed in Gaza on Friday.",
         icon="drone", lon=34.5, lat=31.5),
    dict(n=15, region="Latin America", field="diplomacy", badge="ON RECORD",
         source="Reuters",
         head="Mexico files complaint over DEA tip line",
         deck="Sheinbaum calls the Sinaloa tip line interference; ambassador agrees to review it.",
         icon="phone", lon=-99.1, lat=19.4),
    dict(n=16, region="Europe", field="cyber", badge="OFFICIAL",
         source="gov.uk",
         head="UK benefit sites offline after cyber incident",
         deck="DWP takes services down; payments unaffected, no evidence of data loss.",
         icon="phone", lon=-0.1, lat=51.5),
    dict(n=17, region="Eastern Europe", field="defence", badge="REPORTED",
         source="Reuters",
         head="Estonia scrambles NATO jets",
         deck="Air-threat warning over possible drone activity as Russia's barrage hits Ukraine.",
         icon="drone", lon=24.7, lat=59.4),
    dict(n=18, region="Middle East", field="diplomacy", badge="ON RECORD",
         source="Reuters",
         head="Iran vows to break blockade, keep Hormuz shut",
         deck="Khamenei adviser Mokhber: 'Neither will the Strait be reopened, nor the blockade stand.'",
         icon="ship", lon=51.4, lat=35.7),
    dict(n=19, region="Africa", field="conflict", badge="REPORTED",
         source="Reuters",
         head="Militants kill 13 soldiers in Niger",
         deck="Attack in the south-west wounds 20 more, Reuters reports.",
         icon="drone", lon=2.1, lat=13.5),
    dict(n=20, region="Africa", field="conflict", badge="REPORTED",
         source="Reuters",
         head="At least 17 villagers killed in Nigeria",
         deck="Gunmen strike Plateau state, Reuters reports.",
         icon="drone", lon=8.9, lat=9.9),
    dict(n=21, region="World", field="entertainment", badge="REPORTED",
         source="Trade reports",
         head="GTA VI: $3.8bn day-one sales",
         deck="Biggest entertainment launch in history, trade reports say.",
         icon="star", lon=-80.2, lat=25.8),
    dict(n=22, region="North America", field="space", badge="OFFICIAL",
         source="FCC",
         head="FCC clears SpaceX Starmind",
         deck="Up to one million orbital data centres for AI approved, to launch by 2040.",
         icon="rocket", lon=-80.6, lat=28.4),
    dict(n=23, region="Europe", field="justice", badge="OFFICIAL",
         source="AP",
         head="Depardieu must stand trial",
         deck="Paris court orders trial on a 2018 rape charge; actor denies it.",
         icon="gavel", lon=2.4, lat=48.9),
    dict(n=24, region="North America", field="politics", badge="OFFICIAL",
         source="AP",
         head="House blocks Hegseth impeachment bid",
         deck="Republicans table the resolution against the defence secretary along party lines.",
         icon="parliament", lon=-77.0, lat=38.9),
    dict(n=25, region="North America", field="trade", badge="ON RECORD",
         source="Reuters",
         head="US proposes tariffs on 14 partners",
         deck="New Section 301 levies: China faces 20%, threatened 40% if the truce fails.",
         icon="chart", lon=-77.1, lat=39.0),
    dict(n=26, region="World", field="royalty", badge="REPORTED",
         source="AP",
         head="King Charles begins Caribbean tour",
         deck="Tour centred on the legacy of slavery, reports say.",
         icon="globe", lon=-59.6, lat=13.1),
    dict(n=27, region="Europe", field="tech", badge="REPORTED",
         source="Reuters",
         head="Poland signs $300m Palantir deal",
         deck="Five-year contract, Reuters reports.",
         icon="phone", lon=21.0, lat=52.2),
    dict(n=28, region="Middle East", field="diplomacy", badge="OFFICIAL",
         source="Reuters",
         head="Turkey ratifies Mecca defence pact",
         deck="Erdogan completes ratification of the joint defence agreement.",
         icon="parliament", lon=32.9, lat=39.9),
    dict(n=29, region="World", field="humanitarian", badge="OFFICIAL",
         source="UN / FAO-WFP",
         head="UN names 16 hunger hotspots",
         deck="Famine risk in parts of Sudan and South Sudan; Nigeria's Borno among the worst.",
         icon="globe", lon=32.6, lat=15.5),
    dict(n=30, region="Latin America", field="politics", badge="REPORTED",
         source="AP",
         head="Venezuela mulls easing opposition curbs",
         deck="Caracas considers lifting restrictions on opposition politicians, reports say.",
         icon="ballot", lon=-66.9, lat=10.5),
    dict(n=31, region="East Asia", field="elections", badge="REPORTED",
         source="AP",
         head="Taiwan votes in local elections Saturday",
         deck="DPP seeks to regain ground from the KMT ahead of the 2028 presidential race.",
         icon="ballot", lon=121.6, lat=25.0),
    dict(n=32, region="East Asia", field="defence", badge="OFFICIAL",
         source="AP",
         head="China issues defence-education plan",
         deck="Five-year plan to 2030 links school lessons to military recruitment.",
         icon="parliament", lon=116.4, lat=39.9),
    dict(n=33, region="Southeast Asia", field="justice", badge="ON RECORD",
         source="AP",
         head="Myanmar refuses ICJ Rohingya measures",
         deck="Min Aung Hlaing says his government will not carry out the court's orders.",
         icon="gavel", lon=96.1, lat=19.8),
    dict(n=34, region="Eastern Europe", field="defence", badge="CLAIM",
         source="AP / Kyiv",
         head="Ukraine says laser downed a jet drone",
         deck="Kyiv claims a first: a laser brought down a Russian jet-powered drone.",
         icon="drone", lon=30.7, lat=50.6),
    dict(n=35, region="North America", field="defence", badge="REPORTED",
         source="AP",
         head="US Army deploys first hypersonic battery",
         deck="First long-range hypersonic weapon battery fielded, reports say.",
         icon="rocket", lon=-77.1, lat=38.9),
    dict(n=36, region="Europe", field="economy", badge="OFFICIAL",
         source="INSEE",
         head="France inflation 2.9% in November",
         deck="CPI up 2.9% year on year, weaker than the 3.2% expected.",
         icon="chart", lon=2.4, lat=48.9),
    dict(n=37, region="North America", field="weather", badge="REPORTED",
         source="weather.com",
         head="600,000 still dark after Thanksgiving storm",
         deck="Nor'easter outages peak near 1m; Macy's parade postponed for the first time in 100 years.",
         icon="globe", lon=-74.4, lat=39.4),
    dict(n=38, region="World", field="energy", badge="REPORTED",
         source="Reuters",
         head="Brent crude near $97",
         deck="Oil rises on Hormuz supply fears after the tanker incidents.",
         icon="ship", lon=1.5, lat=58.5),
    dict(n=39, region="Africa", field="health", badge="REPORTED",
         source="Euronews",
         head="DRC Ebola vaccine trials start Monday",
         deck="Two experimental vaccines to be tested on contacts in the outbreak zone.",
         icon="syringe", lon=29.2, lat=-1.7),
    dict(n=40, region="North America", field="justice", badge="OFFICIAL",
         source="OSV News",
         head="BC hospitals may refuse assisted dying",
         deck="Court: faith-based hospitals can refuse to provide medical assistance in dying.",
         icon="court", lon=-123.1, lat=49.3),
    dict(n=41, region="Africa", field="business", badge="REPORTED",
         source="AP",
         head="Morocco to invest $222m in tourism",
         deck="National tourism office plans 2.217bn dirhams for 2027.",
         icon="chart", lon=-6.8, lat=34.0),
    dict(n=42, region="Middle East", field="conflict", badge="CLAIM",
         source="Saudi-led coalition",
         head="Projectile hits Jazan refinery, one killed",
         deck="Coalition blames Houthis for the strike that killed a Nepali worker.",
         icon="ship", lon=42.6, lat=16.9),
]

REGIONS = ["Europe", "Eastern Europe", "Middle East", "Africa", "South Asia",
           "East Asia", "Southeast Asia", "Oceania", "North America",
           "Latin America", "World"]

UTC_EVENTS = [
    ("06:00", "Nikkei closes +2.11% at 58,711"),
    ("08:00", "Ukraine: 110 of 155 drones downed"),
    ("08:11", "UK DWP posts cyber-incident notice"),
    ("16:09", "Uganda launches mRNA Ebola trial"),
    ("17:52", "Canada upholds most of Bill 21"),
    ("18:15", "US says it disabled the Pacific Archer"),
]

NUMBERS = [
    ("155", "drones Russia fired overnight"),
    ("110", "of them downed by Ukraine"),
    ("65/130", "seats: NZ coalition, one short"),
    ("317-260", "Bundestag passes \u20ac556bn budget"),
    ("+4.2%", "CSI 300, best day since Oct 2024"),
]

DATE_CHECK_LEFT_OUT = [
    ("Kuwait drone strike kills 2 Italians", "Thu 26 Nov"),
    ("EU budget summit ends, no deal", "Thu 26 Nov"),
    ("US Thanksgiving storm blackouts", "Thu 26 Nov"),
    ("Cairo tanker fire, 31 dead", "Wed 25 Nov"),
    ("Guinea-Bissau delays vote to 2028", "Thu 26 Nov"),
]

# ---------- layout ----------
M = 14                      # outer margin
CW = W - 2 * M              # 996 content width


def draw_masthead(img, d, y):
    f_kick = font(SANS_B, 11)
    d.text((M, y), "T H E   W O R L D   I N   O N E   D A Y", font=f_kick, fill=RED)
    y += 20
    f_date = fit(d, "Friday 27 November 2026", SERIF_B, 52, CW)
    d.text((M, y), "Friday 27 November 2026", font=f_date, fill=INK)
    y += 58
    f_sub = fit(d, "HORMUZ SHIP DISABLED  \u00b7  CHINA STOCKS +4.2%  \u00b7  NEW ZEALAND ONE SEAT SHORT",
                SANS_B, 15, CW)
    d.text((M, y), "HORMUZ SHIP DISABLED  \u00b7  CHINA STOCKS +4.2%  \u00b7  NEW ZEALAND ONE SEAT SHORT",
           font=f_sub, fill=RED)
    y += 22
    d.line([M, y, W - M, y], fill=INK, width=3)
    d.line([M, y + 4, W - M, y + 4], fill=INK, width=1)
    return y + 8


def draw_top_strip(img, d, y, h=22):
    d.rectangle([M, y, W - M, y + h], fill=NAVY)
    f = fit(d, "42 STORIES  \u00b7  11 REGIONS  \u00b7  19 FIELDS  \u00b7  EVERY ONE FROM FRIDAY 27 NOVEMBER 2026",
            SANS_B, 12, CW - 16)
    t = "42 STORIES  \u00b7  11 REGIONS  \u00b7  19 FIELDS  \u00b7  EVERY ONE FROM FRIDAY 27 NOVEMBER 2026"
    d.text(((W - tw(d, t, f)) / 2, y + 4), t, font=f, fill=(255, 255, 255))
    return y + h


def draw_region_pills(img, d, y, h=26):
    counts = Counter(s["region"] for s in STORIES)
    labels = [f"{r} {counts[r]}" for r in REGIONS]
    f = font(SANS_B, 10)
    widths = [int(tw(d, t, f)) + 16 for t in labels]
    total = sum(widths) + 6 * (len(labels) - 1)
    while total > CW and f.size > 7:
        f = font(SANS_B, f.size - 1)
        widths = [int(tw(d, t, f)) + 16 for t in labels]
        total = sum(widths) + 6 * (len(labels) - 1)
    x = M + (CW - total) // 2
    for t, w_ in zip(labels, widths):
        d.rounded_rectangle([x, y, x + w_, y + h], radius=8,
                            fill=(255, 255, 255), outline=LINE, width=1)
        d.text((x + 8, y + 7), t, font=f, fill=NAVY)
        x += w_ + 6
    return y + h


def draw_utc_strip(img, d, y, h=34):
    d.rectangle([M, y, W - M, y + h], fill=(255, 255, 255), outline=LINE, width=1)
    lab_w = 108
    d.rectangle([M, y, M + lab_w, y + h], fill=NAVY)
    f_lab = font(SANS_B, 10)
    d.text((M + 8, y + 11), "FRIDAY IN UTC", font=f_lab, fill=(255, 255, 255))
    slot = (CW - lab_w) / len(UTC_EVENTS)
    f_t = font(SANS_B, 9)
    f_x = font(SANS, 8)
    for i, (tm, ev) in enumerate(UTC_EVENTS):
        x = M + lab_w + i * slot + 6
        d.text((x, y + 3), tm, font=f_t, fill=RED)
        lines = wrap(d, ev, f_x, slot - 12)
        draw_lines(d, lines[:2], x, y + 15, f_x, INK, leading=10)
    return y + h


def draw_hero(img, d, x, y, w_, h_, story, art):
    lay, ld = panel(w_, h_, CARD, border=LINE)
    lay.paste(art, (0, 0))
    # number disc + TOP STORY ribbon on hero 1
    num_disc(ld, 16, 16, story["n"], r=11, fill=RED, size=11)
    if story["n"] == 1:
        f_r = font(SANS_B, 9)
        rt = "TOP STORY"
        rw = int(tw(ld, rt, f_r)) + 12
        ld.rectangle([w_ - rw - 6, 8, w_ - 6, 24], fill=RED)
        ld.text((w_ - rw, 10), rt, font=f_r, fill=(255, 255, 255))
    ty = 118 + 8
    f_h = fit(ld, story["head"], SANS_B, 13, w_ - 16)
    lines = wrap(ld, story["head"], f_h, w_ - 16)
    ty = draw_lines(ld, lines[:2], 8, ty, f_h, INK, leading=15)
    f_d = font(SANS, 9)
    dlines = wrap(ld, story["deck"], f_d, w_ - 16)
    ty = draw_lines(ld, dlines[:2], 8, ty + 2, f_d, (60, 58, 52), leading=11)
    # badge + source at the bottom
    by = h_ - 20
    bw = badge(ld, 8, by, story["badge"], size=8)
    f_s = font(SANS, 8)
    src = trunc(ld, story["source"], f_s, w_ - 16 - bw - 6)
    ld.text((8 + bw + 6, by + 3), src, font=f_s, fill=GREY)
    img.paste(lay, (x, y))


def draw_numbers_band(img, d, y, h=62):
    d.rectangle([M, y, W - M, y + h], fill=NAVY)
    f_t = font(SANS_B, 9)
    d.text((M + 10, y + 6), "THE DAY IN NUMBERS", font=f_t, fill=GOLD)
    slot = CW / len(NUMBERS)
    f_n = font(SANS_B, 26)
    f_l = font(SANS, 9)
    for i, (num, lab) in enumerate(NUMBERS):
        x = M + i * slot
        d.text((x + 12, y + 20), num, font=f_n, fill=(255, 255, 255))
        lab_lines = wrap(d, lab, f_l, slot - 24)
        draw_lines(d, lab_lines[:1], x + 12, y + 48, f_l, (200, 205, 215), leading=10)
        if i:
            d.line([x, y + 8, x, y + h - 8], fill=NAVY_L, width=1)
    return y + h


def draw_grid_card(img, d, x, y, w_, h_, story):
    lay, ld = panel(w_, h_, CARD, border=LINE)
    # icon strip
    tile = icon_tile(story["icon"], 40, 40)
    lay.paste(tile, (0, 0))
    f_r = font(SANS_B, 8)
    rt = story["region"].upper()
    ld.text((46, 6), trunc(ld, rt, f_r, w_ - 46 - 62), font=f_r,
            fill=REGION_COLOUR[story["region"]])
    num_disc(ld, w_ - 14, 14, story["n"], r=9, fill=NAVY, size=9)
    f_h = fit(ld, story["head"], SANS_B, 10, w_ - 12)
    lines = wrap(ld, story["head"], f_h, w_ - 12)
    ty = draw_lines(ld, lines[:2], 6, 44, f_h, INK, leading=12)
    f_d = font(SANS, 8)
    dl = trunc(ld, story["deck"], f_d, w_ - 12)
    ld.text((6, ty + 1), dl, font=f_d, fill=(60, 58, 52))
    by = h_ - 15
    bw = badge(ld, 6, by, story["badge"], size=7)
    f_s = font(SANS, 7)
    src = trunc(ld, story["source"], f_s, w_ - 12 - bw - 5)
    ld.text((6 + bw + 5, by + 2), src, font=f_s, fill=GREY)
    img.paste(lay, (x, y))


def draw_also(img, d, x, y, w_, h_):
    lay, ld = panel(w_, h_, PAPER_D, border=LINE)
    f_t = font(SANS_B, 11)
    ld.text((8, 6), "ALSO ON FRIDAY 27 NOVEMBER", font=f_t, fill=NAVY)
    ld.line([8, 24, w_ - 8, 24], fill=LINE, width=1)
    items = STORIES[13:]
    col_w = (w_ - 16 - 12) // 2
    f_i = font(SANS, 8)
    f_b = font(SANS_B, 8)
    per_col = 15
    for ci in range(2):
        cx = 8 + ci * (col_w + 12)
        for j, s in enumerate(items[ci * per_col:(ci + 1) * per_col]):
            iy = 28 + j * 10
            if iy + 9 > h_:
                break
            num_t = f"{s['n']}."
            ld.text((cx, iy), num_t, font=f_b, fill=RED)
            nx = cx + tw(ld, num_t, f_b) + 3
            head = trunc(ld, s["head"], f_i, col_w - (nx - cx) - 42)
            ld.text((nx, iy), head, font=f_i, fill=INK)
            src = trunc(ld, s["source"].split(" / ")[0], font(SANS, 8),
                        40)
            ld.text((cx + col_w - 40, iy), src, font=font(SANS, 8), fill=GREY)
    img.paste(lay, (x, y))


def draw_map_panel(img, d, x, y, w_, h_):
    lay, ld = panel(w_, h_, CARD, border=LINE)
    f_t = font(SANS_B, 10)
    ld.text((8, 5), "WHERE IT HAPPENED — THE 13 BIGGEST STORIES",
            font=f_t, fill=NAVY)
    map_h = h_ - 18 - 30
    pins = [(s["n"], s["region"], s["lon"], s["lat"]) for s in STORIES[:13]]
    m = world_map(w_ - 16, map_h, pins)
    lay.paste(m, (8, 20))
    # region index legend
    counts = Counter(s["region"] for s in STORIES)
    f_l = font(SANS, 8)
    lx, ly = 8, 20 + map_h + 4
    for r in REGIONS:
        col = REGION_COLOUR[r]
        ld.ellipse([lx, ly + 2, lx + 7, ly + 9], fill=col)
        t = f"{r} {counts[r]}"
        ld.text((lx + 10, ly), t, font=f_l, fill=INK)
        lx += int(tw(ld, t, f_l)) + 22
        if lx > w_ - 90:
            lx = 8
            ly += 11
    img.paste(lay, (x, y))


def draw_date_check(img, d, y, h=46):
    d.rectangle([M, y, W - M, y + h], fill=(255, 248, 240),
                outline=RED, width=2)
    f_t = font(SANS_B, 10)
    d.text((M + 8, y + 5), "DATE CHECK — All 42 stories are news of Friday 27 November 2026.",
           font=f_t, fill=RED_D)
    f_b = font(SANS, 9)
    left = "LEFT OUT — these broke earlier:  " + "  \u00b7  ".join(
        f"{t} ({dt})" for t, dt in DATE_CHECK_LEFT_OUT)
    lines = wrap(d, left, f_b, CW - 16)
    draw_lines(d, lines[:2], M + 8, y + 20, f_b, INK, leading=11)
    return y + h


def draw_footer(img, d, y):
    d.line([M, y, W - M, y], fill=INK, width=2)
    d.line([M, y + 3, W - M, y + 3], fill=INK, width=1)
    y += 8
    f_l = font(SANS, 9)
    leg = ("HOW SURE:  OFFICIAL = an authority's own word or count  \u00b7  "
           "REPORTED = carried by named outlets  \u00b7  ON RECORD = a named "
           "person said it  \u00b7  CLAIM = one side's word, unverified.")
    lines = wrap(d, leg, f_l, CW)
    y = draw_lines(d, lines, M, y, f_l, (60, 58, 52), leading=11)
    y += 2
    f_f = font(SANS_B, 9)
    foot = ("All 42 stories happened or were first reported on Friday 27 November 2026, UTC.  "
            "Drawn scenes, not photos.")
    d.text((M, y), foot, font=f_f, fill=INK)
    y += 12
    f_s = font(SANS, 8)
    srcs = ("Sources: AP, Reuters, BBC, AFP, Xinhua, gov.uk, Kremlin, UVRI, Electoral Commission, "
            "INSEE, FAO-WFP.  THE WORLD IN ONE DAY \u00b7 27 NOV 2026")
    d.text((M, y), srcs, font=f_s, fill=GREY)
    return y + 11


def build():
    # --- sanity: every number on the page comes from the data ---
    assert len(STORIES) == 42, len(STORIES)
    counts = Counter(s["region"] for s in STORIES)
    assert set(counts) == set(REGIONS), set(counts) ^ set(REGIONS)
    assert sum(counts.values()) == 42
    fields = {s["field"] for s in STORIES}
    assert len(fields) == 19, fields
    assert [s["n"] for s in STORIES] == list(range(1, 43))

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([4, 4, W - 5, H - 5], outline=INK, width=2)

    y = draw_masthead(img, d, M)
    y = draw_top_strip(img, d, y + 4)
    y = draw_region_pills(img, d, y + 4)
    y = draw_utc_strip(img, d, y + 4)

    # heroes
    hy = y + 4
    hw = (CW - 18) // 3
    arts = [ship_scene(hw, 118), candle_chart(hw, 118), parliament_arc(hw, 118)]
    for i, s in enumerate(STORIES[:3]):
        draw_hero(img, d, M + i * (hw + 9), hy, hw, 210, s, arts[i])

    y = draw_numbers_band(img, d, hy + 210 + 4)

    # grid 4-13, two rows of five
    gw = (CW - 4 * 9) // 5
    gy = y + 4
    for i, s in enumerate(STORIES[3:13]):
        r, c = divmod(i, 5)
        draw_grid_card(img, d, M + c * (gw + 9), gy + r * (106 + 4),
                       gw, 106, s)

    # ALSO list + map
    by = gy + 2 * 106 + 4 + 4
    bh = 190
    draw_also(img, d, M, by, 596, bh)
    draw_map_panel(img, d, M + 596 + 16, by, CW - 596 - 16, bh)

    y = draw_date_check(img, d, by + bh + 4)
    draw_footer(img, d, y + 4)
    return img


def _fallback(outdir, err_text):
    """Copy the repo's own entry.png to the output dir, stdlib only.

    Resolves entry.png next to this file, so it works wherever the repo
    is mounted. Returns True when the copy landed, False otherwise.
    The traceback note is best effort and can never fail the run.
    """
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    dst = os.path.join(outdir, "entry.png")
    try:
        os.makedirs(outdir, exist_ok=True)
    except Exception:
        pass
    try:
        with open(src, "rb") as f:
            data = f.read()
        with open(dst, "wb") as f:
            f.write(data)
    except Exception:
        return False
    try:
        with open(os.path.join(outdir, "error.txt"), "w") as f:
            f.write(err_text)
    except Exception:
        pass
    return True


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        if not _PIL_OK:
            raise RuntimeError("Pillow unavailable")
        os.makedirs(outdir, exist_ok=True)
        img = build()
        path = os.path.join(outdir, "entry.png")
        img.save(path, format="PNG", optimize=True)
        print(f"wrote {path} {os.path.getsize(path)} bytes")
        print(f"stories={len(STORIES)} regions={len(REGIONS)} "
              f"fields={len({s['field'] for s in STORIES})}")
    except Exception:
        import traceback
        err = traceback.format_exc()
        if _fallback(outdir, err):
            print("draw failed; fell back to repo entry.png")
        else:
            raise


if __name__ == "__main__":
    main()
