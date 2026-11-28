#!/usr/bin/env python3
"""Draw the 27 November 2026 world-news front page, 1024x1024, deterministic.

Pure PIL, no network, no randomness, no timestamps. Run from the repo root:
    python3 build.py
writes entry.png next to this file.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

CREAM = (247, 241, 222)
PAPER = (250, 246, 232)
INK = (24, 24, 24)
NAVY = (31, 51, 80)
RED = (163, 59, 46)
AMBER = (199, 125, 31)
TEAL = (47, 111, 143)
GREEN = (46, 107, 79)
PURPLE = (107, 79, 142)
PINK = (176, 58, 107)
BROWN = (122, 90, 46)
GREY = (85, 85, 85)
LIGHT_LINE = (180, 168, 140)
SKY = (176, 205, 224)
SEA = (58, 110, 150)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap using measured text length."""
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, width, max_lines):
    lines = wrap(draw, text, fnt, width)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and draw.textlength(last + "...", font=fnt) > width:
            last = last[:-1]
        lines[-1] = last + "..."
    return lines


def draw_text_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- stories
# Each hero: (number, tag, region, headline, body, source, scene, colour)
HEROES_BIG = [
    (1, "EUROPE", "EU SUMMIT FAILS",
     "EU leaders fail to agree the 2028-2034 budget and a 45bn euro loan for Ukraine after 12+ hours in Brussels",
     "24 states back the loan; a final decision is pushed to December.",
     "EU Council / Reuters", "summit", NAVY),
    (2, "ENERGY", "HORMUZ HEATS UP",
     "Attack on a tanker in the Strait of Hormuz lifts Brent to about $97.71 a barrel, its first weekly rise in four weeks",
     "Traders watch $100 as shipping through the strait tightens.",
     "Energy markets", "tanker", RED),
    (3, "UKRAINE", "RUSSIA FIRES 155 DRONES",
     "Russia launches 155 drones at Ukraine overnight; 110 shot down, 27 sites hit, one killed in Zaporizhzhia",
     "Estonia issues an air-threat warning; NATO jets scramble.",
     "Kyiv / Air Force", "drones", AMBER),
]

HEROES_SMALL = [
    (4, "MIDDLE EAST", "HOUTHI HIT ON ARAMCO",
     "Houthi strike on Aramco Jazan; one worker killed.",
     "Riyadh / Aramco", "refinery", RED),
    (5, "MIDDLE EAST", "GAZA STRIKE KILLS 10",
     "Strike in Deir al-Balah kills 10, incl. Hamas official.",
     "Gaza health officials", "gaza", NAVY),
    (6, "N. AMERICA", "US AIR FORCE CYBER BREACH",
     "Cyber-security breach involving the US Air Force.",
     "US officials", "cyber", TEAL),
    (7, "AFRICA", "EBOLA PASSES 12,000 CASES",
     "12,021 cases, 5,904 deaths; fighting drives out medics.",
     "WHO / DRC health", "ebola", GREEN),
    (8, "OCEANIA", "NZ COALITION LOSES MAJORITY",
     "Coalition falls to 65 of 130 seats, one short.",
     "Wellington", "nz", PINK),
    (9, "N. AMERICA", "THANKSGIVING STORM",
     "Storm disrupts power supplies across the US.",
     "US weather services", "storm", TEAL),
]

# (number, headline, detail, lon, lat, region)
ALSO = [
    (10, "Spain nears election day", "campaign ends", -3.7, 40.4, "EUROPE"),
    (11, "Venezuela weighs lifting curbs", "opposition", -66.9, 10.5, "S. AMERICA"),
    (12, "Asia-Pacific trade pact", "expansion push", 103.8, 1.35, "ASIA"),
    (13, "Trump rewrites NATO statement", "wording", 5.5, 51.5, "EUROPE"),
    (14, "Trump welcomes Putin to G20", "doubts he comes", -81.0, 27.0, "N. AMERICA"),
    (15, "Mecca defence pact", "Erdogan ratifies deal", 39.8, 21.4, "MIDDLE EAST"),
    (16, "Cairo tanker fire", "31 killed, 21 hurt", 31.2, 30.0, "AFRICA"),
    (17, "Karachi collapse", "7 dead, 14 missing", 67.0, 24.9, "ASIA"),
    (18, "US fields Dark Eagle", "first hypersonic unit", -98.0, 35.0, "N. AMERICA"),
    (19, "Norse Atlantic grounds fleet", "bankrupt", 10.75, 59.9, "EUROPE"),
    (20, "Bundestag passes 2027 budget", "12bn for Kyiv", 13.4, 52.5, "EUROPE"),
    (21, "US approves $622m F-16s", "for Ukraine", -76.0, 39.5, "N. AMERICA"),
    (22, "Ukraine laser downs jet drone", "a first", 37.0, 48.5, "UKRAINE"),
    (23, "Ukraine hits Russian oil sites", "two targets", 55.9, 54.7, "UKRAINE"),
    (24, "China five-year plan", "defence education", 116.4, 39.9, "ASIA"),
    (25, "Taiwan local elections", "voting Saturday", 121.6, 25.0, "ASIA"),
    (26, "Brazil names finance chief", "Lula picks Trabuco", -47.9, -15.8, "S. AMERICA"),
    (27, "Myanmar rejects ICJ ruling", "Rohingya case", 96.1, 19.7, "ASIA"),
    (28, "Kim orders tactical nukes push", "Pyongyang", 125.75, 39.0, "ASIA"),
    (29, "Serbia sets presidential vote", "27 December", 20.5, 44.8, "EUROPE"),
    (30, "ECB minutes point to hike", "rise likely", 8.68, 50.1, "EUROPE"),
    (31, "Trump to Phoenix 4 Dec", "TSMC groundbreaking", -112.0, 33.4, "N. AMERICA"),
    (32, "UK calls up 100,000 reservists", "records check", -0.1, 51.5, "EUROPE"),
    (33, "Kuwait summons Iran envoy", "drone attack", 47.98, 29.38, "MIDDLE EAST"),
    (34, "Israel strikes south Lebanon", "protests in Tel Aviv", 35.5, 33.9, "MIDDLE EAST"),
    (35, "Egypt eyes 100 FA-50 jets", "Korea talks", 32.0, 30.5, "AFRICA"),
    (36, "ISIS attack kills 13 soldiers", "Niger", 2.1, 13.5, "AFRICA"),
    (37, "Seoul returns six defectors", "to the North", 126.98, 37.57, "ASIA"),
    (38, "FSB widens sensitive-data list", "Arctic plan", 37.6, 55.75, "EUROPE"),
    (39, "Partners pledge 70m euros", "Ukraine demining", 31.5, 50.9, "UKRAINE"),
    (40, "US 'neutralises' cargo ship", "Gulf of Oman", 57.5, 24.5, "MIDDLE EAST"),
]

REGION_COLOUR = {
    "EUROPE": NAVY, "MIDDLE EAST": RED, "UKRAINE": AMBER, "AFRICA": GREEN,
    "ASIA": PURPLE, "N. AMERICA": TEAL, "S. AMERICA": BROWN,
    "OCEANIA": PINK, "GLOBAL": GREY,
}

UTC_EVENTS = [
    ("00:40", "Russia drone wave", 0.7),
    ("06:10", "Ebola toll update", 6.2),
    ("09:30", "EU summit deadlock", 9.5),
    ("12:15", "Hormuz tanker hit", 12.3),
    ("15:00", "Gaza strike", 15.0),
    ("18:20", "Aramco Jazan hit", 18.3),
    ("21:05", "NZ count confirmed", 21.1),
]

NUMBERS = [
    ("40", "STORIES"),
    ("8", "REGIONS"),
    ("155", "DRONES FIRED"),
    ("45bn", "EUROS BLOCKED"),
    ("$97.71", "BRENT / BARREL"),
    ("12,021", "EBOLA CASES"),
]

REGION_INDEX = [
    ("EUROPE", 9), ("MIDDLE EAST", 7), ("UKRAINE", 4), ("ASIA", 7),
    ("AFRICA", 4), ("N. AMERICA", 6), ("S. AMERICA", 2),
    ("OCEANIA", 1),
]

# ---------------------------------------------------------------- scenes
def draw_scene(layer, kind, w, h):
    d = ImageDraw.Draw(layer)
    d.rectangle([0, 0, w - 1, h - 1], fill=SKY)
    if kind == "summit":
        d.rectangle([0, h - 26, w - 1, h - 1], fill=(120, 130, 110))
        d.rectangle([w * 0.18, h * 0.18, w * 0.82, h * 0.72], fill=(235, 228, 205))
        d.rectangle([w * 0.18, h * 0.18, w * 0.82, h * 0.30], fill=NAVY)
        for i in range(5):
            cx = w * (0.26 + i * 0.12)
            d.line([cx, h * 0.30, cx, h * 0.55], fill=(90, 90, 90), width=2)
            d.ellipse([cx - 5, h * 0.30, cx + 5, h * 0.38], fill=(240, 200, 40))
        d.rectangle([w * 0.30, h * 0.58, w * 0.70, h * 0.66], fill=(90, 60, 40))
    elif kind == "tanker":
        d.rectangle([0, h * 0.55, w - 1, h - 1], fill=SEA)
        for i in range(4):
            y = h * (0.60 + i * 0.09)
            d.arc([w * 0.05, y - 6, w * 0.95, y + 6], 0, 180, fill=(220, 235, 245), width=2)
        d.rectangle([w * 0.12, h * 0.30, w * 0.85, h * 0.52], fill=(150, 40, 30))
        d.rectangle([w * 0.70, h * 0.14, w * 0.85, h * 0.32], fill=(200, 200, 200))
        d.line([w * 0.78, h * 0.14, w * 0.78, h * 0.05], fill=(90, 90, 90), width=3)
        d.ellipse([w * 0.42, h * 0.06, w * 0.58, h * 0.20], fill=(250, 180, 40))
        d.polygon([(w * 0.47, h * 0.20), (w * 0.50, h * 0.02), (w * 0.53, h * 0.20)],
                  fill=(250, 120, 30))
    elif kind == "drones":
        d.rectangle([0, 0, w - 1, h - 1], fill=(38, 52, 78))
        for sx, sy in [(0.15, 0.2), (0.4, 0.3), (0.65, 0.15), (0.85, 0.35), (0.3, 0.55)]:
            d.ellipse([w * sx - 3, h * sy - 3, w * sx + 3, h * sy + 3], fill=(220, 220, 220))
            d.line([w * sx - 9, h * sy, w * sx + 9, h * sy], fill=(220, 220, 220), width=2)
            d.line([w * sx, h * sy - 9, w * sx, h * sy + 9], fill=(220, 220, 220), width=2)
        cx, cy = w * 0.55, h * 0.62
        for ang in range(8):
            import math
            a = ang * math.pi / 4
            d.line([cx, cy, cx + 26 * math.cos(a), cy + 26 * math.sin(a)],
                   fill=(250, 180, 40), width=3)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(250, 120, 30))
        d.rectangle([0, h - 14, w - 1, h - 1], fill=(30, 30, 30))
    elif kind == "refinery":
        d.rectangle([0, h - 20, w - 1, h - 1], fill=(110, 95, 70))
        for i, x0 in enumerate([0.12, 0.34, 0.56]):
            d.rectangle([w * x0, h * (0.30 + i * 0.08), w * (x0 + 0.12), h * 0.85],
                        fill=(150, 150, 150))
            d.rectangle([w * x0, h * (0.30 + i * 0.08), w * (x0 + 0.12), h * (0.38 + i * 0.08)],
                        fill=RED)
        d.polygon([(w * 0.80, h * 0.85), (w * 0.84, h * 0.30), (w * 0.88, h * 0.85)],
                  fill=(90, 90, 90))
        d.ellipse([w * 0.78, h * 0.05, w * 0.92, h * 0.28], fill=(250, 180, 40))
    elif kind == "gaza":
        d.rectangle([0, h - 16, w - 1, h - 1], fill=(140, 125, 100))
        for i, (x0, hh) in enumerate([(0.08, 0.55), (0.30, 0.70), (0.55, 0.50), (0.76, 0.62)]):
            d.rectangle([w * x0, h * (1 - hh), w * (x0 + 0.16), h * 0.92], fill=(120, 110, 95))
            for wy in range(3):
                d.rectangle([w * (x0 + 0.03), h * (1 - hh + 0.12 + wy * 0.16),
                             w * (x0 + 0.07), h * (1 - hh + 0.20 + wy * 0.16)], fill=(250, 220, 120))
        for sx, sy, r in [(0.35, 0.18, 14), (0.45, 0.10, 18), (0.62, 0.16, 12)]:
            d.ellipse([w * sx - r, h * sy - r, w * sx + r, h * sy + r], fill=(160, 160, 160))
    elif kind == "cyber":
        d.rectangle([0, 0, w - 1, h - 1], fill=(28, 40, 60))
        d.rectangle([w * 0.14, h * 0.16, w * 0.86, h * 0.72], fill=(16, 26, 40),
                    outline=(120, 180, 220), width=3)
        for i in range(4):
            y = h * (0.28 + i * 0.12)
            d.line([w * 0.20, y, w * (0.45 + (i % 2) * 0.25), y], fill=(90, 220, 120), width=3)
        d.ellipse([w * 0.60, h * 0.30, w * 0.80, h * 0.55], fill=(250, 180, 40))
        d.text((w * 0.685, h * 0.36), "!", font=SANS_B(16), fill=(28, 40, 60))
        d.rectangle([w * 0.40, h * 0.76, w * 0.60, h * 0.82], fill=(90, 90, 90))
    elif kind == "ebola":
        d.rectangle([0, 0, w - 1, h - 1], fill=(210, 225, 210))
        d.ellipse([w * 0.30, h * 0.18, w * 0.70, h * 0.82], fill=(255, 255, 255),
                  outline=GREEN, width=3)
        d.rectangle([w * 0.45, h * 0.30, w * 0.55, h * 0.70], fill=RED)
        d.rectangle([w * 0.36, h * 0.44, w * 0.64, h * 0.56], fill=RED)
        for sx, sy in [(0.12, 0.25), (0.85, 0.20), (0.10, 0.70), (0.88, 0.68)]:
            d.ellipse([w * sx - 5, h * sy - 5, w * sx + 5, h * sy + 5], fill=GREEN)
    elif kind == "nz":
        d.rectangle([0, h - 18, w - 1, h - 1], fill=(110, 140, 90))
        d.rectangle([w * 0.30, h * 0.30, w * 0.70, h * 0.85], fill=(200, 195, 180))
        d.ellipse([w * 0.28, h * 0.18, w * 0.72, h * 0.42], fill=(220, 215, 200))
        for i in range(4):
            d.line([w * (0.36 + i * 0.09), h * 0.45, w * (0.36 + i * 0.09), h * 0.80],
                   fill=(120, 110, 90), width=2)
        d.rectangle([w * 0.08, h * 0.15, w * 0.20, h * 0.30], fill=(30, 60, 120))
        d.polygon([(w * 0.08, h * 0.15), (w * 0.20, h * 0.15), (w * 0.08, h * 0.30)],
                  fill=(200, 30, 30))
    elif kind == "storm":
        d.rectangle([0, 0, w - 1, h - 1], fill=(70, 80, 100))
        d.ellipse([w * 0.10, h * 0.10, w * 0.45, h * 0.38], fill=(220, 220, 220))
        d.ellipse([w * 0.35, h * 0.05, w * 0.70, h * 0.33], fill=(200, 200, 200))
        d.ellipse([w * 0.60, h * 0.14, w * 0.90, h * 0.38], fill=(220, 220, 220))
        d.polygon([(w * 0.45, h * 0.36), (w * 0.38, h * 0.62), (w * 0.48, h * 0.62),
                   (w * 0.40, h * 0.88), (w * 0.58, h * 0.50), (w * 0.48, h * 0.50),
                   (w * 0.55, h * 0.36)], fill=(250, 220, 40))
        d.rectangle([w * 0.08, h * 0.72, w * 0.26, h * 0.90], fill=(150, 110, 70))
        d.polygon([(w * 0.06, h * 0.72), (w * 0.17, h * 0.58), (w * 0.28, h * 0.72)],
                  fill=(120, 60, 40))


# ---------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-115, 68), (-105, 68),
     (-95, 69), (-85, 66), (-80, 73), (-75, 72), (-70, 62), (-65, 60),
     (-60, 55), (-55, 52), (-60, 47), (-65, 45), (-70, 42), (-75, 35),
     (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-95, 19), (-100, 16),
     (-105, 20), (-110, 23), (-115, 29), (-120, 34), (-125, 40), (-125, 49),
     (-130, 55), (-140, 60), (-150, 60), (-158, 58), (-165, 60), (-168, 66)],
    [(-58, 64), (-45, 60), (-32, 68), (-22, 70), (-30, 76), (-45, 76), (-58, 74)],
    [(-80, 10), (-77, 7), (-72, 12), (-62, 9), (-55, 6), (-50, 0), (-44, -3),
     (-38, -5), (-35, -8), (-40, -20), (-48, -27), (-55, -34), (-62, -41),
     (-66, -47), (-70, -52), (-73, -44), (-73, -37), (-72, -20), (-77, -12),
     (-81, -5), (-80, 10)],
    [(-17, 15), (-16, 21), (-10, 30), (-5, 35), (0, 36), (10, 37), (15, 32),
     (20, 32), (30, 31), (33, 27), (37, 22), (39, 18), (43, 12), (48, 11),
     (51, 11), (48, 5), (44, 0), (40, -5), (40, -12), (36, -18), (33, -26),
     (28, -33), (20, -35), (16, -29), (14, -22), (12, -18), (12, -10),
     (9, -1), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 15)],
    [(-10, 36), (-9, 38), (-8, 43), (-2, 44), (-1, 46), (0, 48), (3, 51),
     (5, 53), (8, 55), (8, 57), (12, 56), (18, 56), (21, 58), (24, 59),
     (28, 60), (30, 62), (30, 66), (32, 68), (40, 68), (48, 69), (55, 69),
     (62, 70), (70, 72), (78, 72), (85, 74), (95, 76), (105, 77), (113, 73),
     (120, 73), (128, 72), (135, 72), (142, 72), (150, 70), (158, 69),
     (162, 66), (170, 66), (178, 65), (173, 64), (170, 60), (162, 58),
     (158, 53), (156, 51), (150, 59), (144, 60), (142, 52), (141, 46),
     (140, 40), (137, 36), (133, 34), (130, 33), (127, 35), (124, 38),
     (122, 38), (120, 32), (118, 25), (113, 22), (109, 19), (108, 13),
     (105, 9), (103, 8), (100, 7), (98, 10), (97, 16), (94, 17), (92, 21),
     (89, 22), (86, 20), (83, 18), (80, 15), (77, 8), (76, 10), (74, 13),
     (73, 17), (72, 20), (70, 22), (67, 24), (64, 25), (61, 25), (58, 26),
     (56, 27), (54, 27), (52, 28), (50, 29), (48, 30), (46, 30), (44, 29),
     (42, 30), (40, 31), (38, 34), (36, 36), (34, 36), (32, 36), (30, 36),
     (28, 37), (26, 38), (23, 36), (22, 38), (20, 40), (19, 42), (16, 44),
     (14, 45), (12, 44), (10, 44), (8, 44), (5, 43), (3, 43), (0, 40),
     (-2, 37), (-6, 36), (-9, 37), (-10, 36)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 58), (0, 53), (-1, 51)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (140, 39),
     (141, 41), (142, 43), (144, 44), (142, 45), (140, 42), (138, 38),
     (135, 35), (132, 33), (130, 31)],
    [(113, -22), (114, -28), (115, -33), (118, -35), (122, -34), (126, -32),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (144, -38),
     (147, -39), (150, -37), (153, -32), (153, -27), (151, -24), (149, -20),
     (146, -19), (143, -15), (142, -11), (140, -14), (137, -12), (135, -12),
     (132, -12), (130, -13), (127, -14), (124, -15), (121, -17), (118, -20),
     (115, -21), (113, -22)],
    [(167, -45), (169, -43), (172, -41), (174, -41), (176, -38), (178, -38),
     (176, -40), (174, -42), (172, -43), (169, -46), (167, -45)],
    [(109, 1), (112, 3), (115, 5), (117, 6), (119, 3), (118, 0), (116, -3),
     (113, -3), (110, -2), (109, 1)],
    [(95, 5), (97, 4), (99, 2), (101, 0), (103, -2), (105, -4), (106, -6),
     (104, -6), (102, -4), (100, -1), (98, 2), (95, 5)],
    [(131, -1), (134, -2), (137, -3), (140, -3), (143, -4), (146, -6),
     (148, -8), (150, -9), (147, -9), (144, -8), (141, -8), (138, -8),
     (135, -6), (132, -3), (131, -1)],
    [(44, -16), (46, -15), (48, -16), (50, -16), (49, -19), (48, -22),
     (47, -24), (45, -25), (44, -22), (43, -20), (44, -16)],
]


def project(lon, lat, mx, my, mw, mh):
    x = mx + (lon + 180.0) / 360.0 * mw
    y = my + (85.0 - lat) / 145.0 * mh
    return (x, y)


def draw_map(draw, mx, my, mw, mh, dots):
    draw.rectangle([mx, my, mx + mw, my + mh], fill=(214, 230, 238),
                   outline=NAVY, width=1)
    for lon in range(-180, 181, 30):
        x = mx + (lon + 180.0) / 360.0 * mw
        draw.line([x, my, x, my + mh], fill=(190, 205, 215), width=1)
    for lat in range(-60, 91, 30):
        x1, y1 = project(-180, lat, mx, my, mw, mh)
        draw.line([mx, y1, mx + mw, y1], fill=(190, 205, 215), width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx, my, mw, mh) for lon, lat in poly]
        draw.polygon(pts, fill=(235, 222, 190), outline=(120, 100, 70))
    for num, lon, lat, region in dots:
        cx, cy = project(lon, lat, mx, my, mw, mh)
        col = REGION_COLOUR[region]
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 255, 255),
                     outline=col, width=2)
        fnt = SANS_B(7)
        tw = draw.textlength(str(num), font=fnt)
        draw.text((cx - tw / 2, cy - 5), str(num), font=fnt, fill=INK)


# ---------------------------------------------------------------- heroes
def draw_hero(draw, x, y, w, h, hero, big):
    if len(hero) == 7:
        num, region, kick, body, src, scene, col = hero
        head = ""
    else:
        num, region, kick, head, body, src, scene, col = hero
    text = (head + " " + body).strip()
    draw.rectangle([x, y, x + w, y + h], fill=(255, 255, 255),
                   outline=NAVY, width=1)
    illu_h = 78 if big else 48
    layer = Image.new("RGBA", (w, illu_h), (0, 0, 0, 0))
    draw_scene(layer, scene, w, illu_h)
    base = draw._image
    base.paste(layer, (x + 1, y + 1), layer)
    ty = y + illu_h + 4
    badge = SANS_B(11 if big else 10)
    draw.rectangle([x + 6, ty, x + 26, ty + 16], fill=RED)
    tw = draw.textlength(str(num), font=badge)
    draw.text((x + 6 + (20 - tw) / 2, ty + 2), str(num), font=badge, fill=(255, 255, 255))
    draw.text((x + 30, ty + 2), region, font=SANS_B(10 if big else 9), fill=col)
    ty += 19
    head_f = SERIF_B(15 if big else 12)
    lines = fit_lines(draw, kick, head_f, w - 12, 2 if big else 1)
    ty = draw_text_block(draw, x + 6, ty, lines, head_f, INK, 17 if big else 14)
    body_f = SANS(10 if big else 9)
    blines = fit_lines(draw, text, body_f, w - 12, 3 if big else 1)
    ty = draw_text_block(draw, x + 6, ty + 1, blines, body_f, (60, 60, 60),
                         12 if big else 11)
    draw.text((x + 6, y + h - 13), "Source: " + src, font=SANS(8), fill=GREY)
    if big and num == 1:
        draw.rectangle([x, y + 1, x + 74, y + 17], fill=RED)
        draw.text((x + 7, y + 4), "TOP STORY", font=SANS_B(10), fill=(255, 255, 255))


# ---------------------------------------------------------------- build
def build():
    W, H, M = 1024, 1024, 16
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, H - 1], outline=NAVY, width=3)
    d.rectangle([5, 5, W - 6, H - 6], outline=NAVY, width=1)
    cw = W - 2 * M

    # ---- masthead
    y = 12
    d.text((M, y), "THE WORLD IN ONE DAY", font=SERIF_B(30), fill=NAVY)
    right = "No. 331  |  PRICE: ONE DAY OF NEWS"
    tw = d.textlength(right, font=SANS(10))
    d.text((W - M - tw, y + 10), right, font=SANS(10), fill=GREY)
    y = 46
    title = "FRIDAY 27 NOVEMBER 2026"
    tf = SERIF_B(44)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, y), title, font=tf, fill=INK)
    y = 96
    d.line([M, y, W - M, y], fill=NAVY, width=3)
    d.line([M, y + 4, W - M, y + 4], fill=NAVY, width=1)

    # ---- UTC strip
    y = 106
    d.text((M, y), "THE DAY IN UTC", font=SANS_B(11), fill=NAVY)
    d.text((M + 130, y), "all times approximate, as reported on 27 November",
           font=SANS(9), fill=GREY)
    axis_y = y + 30
    ax0, ax1 = M + 8, W - M - 8
    d.line([ax0, axis_y, ax1, axis_y], fill=NAVY, width=2)
    for hh in range(0, 25, 4):
        xx = ax0 + (ax1 - ax0) * hh / 24.0
        d.line([xx, axis_y - 3, xx, axis_y + 3], fill=NAVY, width=1)
        lab = "%02d:00" % hh
        lw = d.textlength(lab, font=SANS(8))
        d.text((xx - lw / 2, axis_y + 5), lab, font=SANS(8), fill=GREY)
    for tstr, lab, hh in UTC_EVENTS:
        xx = ax0 + (ax1 - ax0) * hh / 24.0
        d.ellipse([xx - 4, axis_y - 4, xx + 4, axis_y + 4], fill=RED,
                  outline=(255, 255, 255), width=1)
        lw = d.textlength(lab, font=SANS_B(8))
        lx = min(max(xx - lw / 2, M), W - M - lw)
        d.text((lx, y + 11), lab, font=SANS_B(8), fill=RED)
    y = 152

    # ---- numbers strip
    d.rectangle([M, y, W - M, y + 46], fill=NAVY)
    cell = cw / 6.0
    for i, (num, lab) in enumerate(NUMBERS):
        cx = M + cell * i + cell / 2
        nf = SERIF_B(22)
        nw = d.textlength(num, font=nf)
        d.text((cx - nw / 2, y + 3), num, font=nf, fill=(255, 255, 255))
        lw = d.textlength(lab, font=SANS_B(8))
        d.text((cx - lw / 2, y + 29), lab, font=SANS_B(8), fill=(200, 205, 215))
        if i:
            d.line([M + cell * i, y + 6, M + cell * i, y + 40], fill=(90, 110, 140), width=1)
    y = 204

    # ---- 3 big heroes
    gap = 8
    colw = (cw - 2 * gap) // 3
    for i, hero in enumerate(HEROES_BIG):
        x = M + i * (colw + gap)
        draw_hero(d, x, y, colw, 188, hero, True)
    y = 398

    # ---- 6 small heroes, two rows
    for row in range(2):
        for i in range(3):
            hero = HEROES_SMALL[row * 3 + i]
            x = M + i * (colw + gap)
            draw_hero(d, x, y, colw, 110, hero, False)
        y += 116
    # y is now 630

    # ---- map (left) + ALSO list (right)
    map_x, map_w = M, 330
    d.text((map_x, y), "WHERE IT HAPPENED", font=SANS_B(12), fill=NAVY)
    d.text((map_x, y + 15), "Numbered dots = story numbers", font=SANS(9), fill=GREY)
    map_y = y + 30
    dots = []
    hero_pos = {
        1: (4.35, 50.85, "EUROPE"), 2: (56.5, 26.5, "MIDDLE EAST"),
        3: (30.5, 50.45, "UKRAINE"), 4: (42.5, 16.9, "MIDDLE EAST"),
        5: (34.35, 31.42, "MIDDLE EAST"), 6: (-77.0, 38.9, "N. AMERICA"),
        7: (29.5, 1.5, "AFRICA"), 8: (174.8, -41.3, "OCEANIA"),
        9: (-75.0, 40.0, "N. AMERICA"),
    }
    for num, (lon, lat, region) in hero_pos.items():
        dots.append((num, lon, lat, region))
    for num, head, detail, lon, lat, region in ALSO:
        dots.append((num, lon, lat, region))
    draw_map(d, map_x, map_y, map_w, 148, dots)
    leg_y = map_y + 154
    d.text((map_x, leg_y), "REGION INDEX", font=SANS_B(10), fill=NAVY)
    leg_y += 14
    for i, (name, count) in enumerate(REGION_INDEX):
        lx = map_x + (i % 2) * 170
        ly = leg_y + (i // 2) * 13
        col = REGION_COLOUR[name]
        d.rectangle([lx, ly + 2, lx + 8, ly + 10], fill=col)
        d.text((lx + 12, ly), "%s  %d" % (name, count), font=SANS(9), fill=INK)

    also_x = map_x + map_w + 12
    also_w = W - M - also_x
    d.text((also_x, y), "ALSO ON FRIDAY 27 NOVEMBER", font=SANS_B(12), fill=NAVY)
    d.text((also_x, y + 15), "Stories 10-40, in brief", font=SANS(9), fill=GREY)
    col2_w = (also_w - 12) // 2
    ay = y + 30
    row_h = 14
    for i, (num, head, detail, lon, lat, region) in enumerate(ALSO):
        col_i = i // 16
        row_i = i % 16
        ax = also_x + col_i * (col2_w + 12)
        ayy = ay + row_i * row_h
        col = REGION_COLOUR[region]
        d.rectangle([ax, ayy + 1, ax + 3, ayy + 10], fill=col)
        txt = "%d. %s - %s" % (num, head, detail)
        lines = fit_lines(d, txt, SANS(9), col2_w - 8, 1)
        d.text((ax + 7, ayy), lines[0], font=SANS(9), fill=INK)

    # ---- date check
    y = 892
    d.rectangle([M, y, W - M, y + 42], fill=(235, 228, 205), outline=NAVY, width=1)
    d.text((M + 8, y + 4), "DATE CHECK", font=SANS_B(11), fill=RED)
    check = ("Every story above happened or was first reported on Friday 27 November 2026. "
             "Left out: items dated 26 Nov or earlier, and the Taiwan vote itself, "
             "which is on Saturday 28 Nov (only the campaign is counted here).")
    lines = fit_lines(d, check, SANS(10), cw - 110, 2)
    draw_text_block(d, M + 108, y + 4, lines, SANS(10), INK, 13)
    d.text((M + 8, y + 27), "No story is invented.", font=SANS_B(9), fill=NAVY)

    # ---- footer
    y = 940
    d.line([M, y, W - M, y], fill=NAVY, width=3)
    d.line([M, y + 4, W - M, y + 4], fill=NAVY, width=1)
    y += 10
    foot1 = ("THE WORLD IN ONE DAY  |  Friday 27 November 2026  |  40 stories, 8 regions  |  "
             "All illustrations are original flat-vector drawings.")
    lines = fit_lines(d, foot1, SANS_B(10), cw, 2)
    y = draw_text_block(d, M, y, lines, SANS_B(10), INK, 13)
    foot2 = ("Sources: EU Council, Reuters, Kyiv Air Force, WHO, DRC health ministry, "
             "Aramco, Gaza health officials, US officials, Wellington, energy markets, "
             "US weather services. Tags: CONFIRMED = officially confirmed; REPORTED = as reported.")
    lines = fit_lines(d, foot2, SANS(9), cw, 2)
    y = draw_text_block(d, M, y + 2, lines, SANS(9), (60, 60, 60), 12)
    d.text((M, 1002), "Made for make.fun news-image-20261127  |  entry by arminalyun",
           font=SANS(8), fill=GREY)

    img.save(os.path.join(HERE, "entry.png"), optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    build()
