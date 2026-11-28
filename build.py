#!/usr/bin/env python3
"""news-image-20261127 acct1 -- Friday 27 November 2026, 40 stories, 10 regions.

PIL only, fully deterministic (fixed seeds, no clock, no network).
Renders entry.png (1024x1024, <=1 MiB) in the repository directory.
House formula: broadsheet masthead, UTC strip, numbers strip, 3 big heroes +
6 bigger small heroes, world map with numbered dots, ALSO list, DATE CHECK.
Every story below happened or was first reported on 27 Nov 2026.
"""
from PIL import Image, ImageDraw, ImageFont
import hashlib
import math
import random

W, H = 1024, 1024
MX = 14
CW = W - 2 * MX

NAVY = (16, 24, 44)
INK = (30, 30, 30)
RED = (178, 34, 34)
PAPER = (250, 246, 235)
CREAM = (252, 250, 244)
TAN = (222, 210, 185)
GREY = (110, 110, 110)
TEAL = (0, 128, 128)
BLUE = (30, 80, 160)
PURPLE = (110, 60, 160)
OCHRE = (180, 140, 40)
GREEN = (34, 120, 60)
ORANGE = (220, 110, 20)
MAGENTA = (200, 60, 120)
CYAN = (0, 140, 180)
GOLD = (200, 160, 60)
WHITE = (255, 255, 255)
YELLOW = (255, 210, 90)
SKY = (170, 205, 225)
SEA = (30, 70, 110)

LIB_DIRS = ("/usr/share/fonts/truetype/liberation/",
            "/usr/share/fonts/truetype/dejavu/")


def mk_font(size, bold=False, italic=False, serif=False):
    """Try Liberation first, fall back to DejaVu, then PIL default."""
    if serif:
        names = (("LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf") if bold else
                 (("LiberationSerif-Italic.ttf", "DejaVuSerif-Italic.ttf") if italic
                  else ("LiberationSerif-Regular.ttf", "DejaVuSerif.ttf")))
    else:
        names = (("LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf") if bold else
                 (("LiberationSans-Italic.ttf", "DejaVuSans-Italic.ttf") if italic
                  else ("LiberationSans-Regular.ttf", "DejaVuSans.ttf")))
    for d in LIB_DIRS:
        for n in names:
            try:
                return ImageFont.truetype(d + n, size)
            except Exception:
                continue
    return ImageFont.load_default()


def measure(d, text, font):
    return d.textlength(text, font=font)


def wrap_text(d, text, font, width):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if measure(d, trial, font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def shrink_font(d, text, maxw, start, floor=7, bold=False, italic=False,
                serif=False):
    size = start
    while size > floor and measure(d, text, mk_font(size, bold, italic,
                                                    serif)) > maxw:
        size -= 1
    return mk_font(size, bold, italic, serif)


def hline(d, x, y, w, colour, thick=2):
    d.rectangle([x, y, x + w, y + thick - 1], fill=colour)


def badge_num(d, cx, cy, n, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE,
              width=2)
    f = mk_font(13, bold=True)
    t = str(n)
    d.text((cx - measure(d, t, f) / 2, cy - 7), t, font=f, fill=WHITE)


TOPBAR = ("THE WORLD IN ONE DAY  \u00b7  40 STORIES  \u00b7  10 REGIONS  "
          "\u00b7  14 FIELDS  \u00b7  ALL FIRST REPORTED ON FRIDAY 27 NOVEMBER 2026")
TITLE = "Friday 27 November 2026"
SUBHEAD = ("EU summit fails on budget and Ukraine loan  \u00b7  Brent nears $98 "
           "after Hormuz attack  \u00b7  155 drones over Ukraine")

REGIONS = [("N. AMERICA", 6, NAVY), ("LATIN AM.", 2, TEAL),
           ("EUROPE", 9, BLUE), ("UKRAINE", 3, PURPLE),
           ("MID. EAST", 7, RED), ("N. AFRICA", 2, OCHRE),
           ("SUB-SAH. AFR.", 3, GREEN), ("S. ASIA", 1, ORANGE),
           ("E. & SE ASIA", 6, MAGENTA), ("OCEANIA", 1, CYAN)]
REGION_COLOUR = {name: col for name, _, col in REGIONS}

FIELDS = [("War", 7), ("Defence", 6), ("Security", 5), ("Politics", 5),
          ("Diplomacy", 3), ("Disaster", 3), ("Economy", 3), ("Health", 2),
          ("Energy", 1), ("Trade", 1), ("Transport", 1), ("Justice", 1),
          ("Tech", 1), ("Migration", 1)]

NUMBERS = [("40", "STORIES ON THE PAGE"), ("10", "REGIONS"),
           ("\u20ac45bn", "UKRAINE LOAN BLOCKED"), ("$97.71", "BRENT CRUDE"),
           ("155", "DRONES AT UKRAINE"), ("12,021", "EBOLA CASES, DRC")]

UTC_LABEL = "THE DAY IN UTC"
UTC_EVENTS = [("00:40", "155 DRONES OVER UKRAINE"),
              ("05:10", "BRENT TOPS $97"),
              ("09:00", "EU SUMMIT OPENS"),
              ("11:30", "HOUTHI HITS JAZAN"),
              ("13:00", "GAZA TOLL: 10 KILLED"),
              ("15:20", "EBOLA: 12,021 CASES"),
              ("18:45", "NZ COALITION FALLS"),
              ("21:30", "EU SUMMIT ENDS, NO DEAL")]

# --- 3 big heroes -----------------------------------------------------------
BIG = [
    dict(num=1, art="eu", region="EUROPE", place="BRUSSELS \u00b7 DIPLOMACY",
         status="CONFIRMED",
         head="EU SUMMIT FAILS: NO BUDGET, NO \u20ac45BN UKRAINE LOAN",
         body=("After 12+ hours in Brussels, leaders leave with no deal on "
               "the 2028\u20132034 budget or the \u20ac45bn loan; 24 states "
               "back the loan, a final decision slips to December."),
         why=("Ukraine's 2027 funding is still only a proposal \u2014 and "
              "the budget fight now runs to a December deadline."),
         src="Consilium / Euronews / Reuters"),
    dict(num=2, art="hormuz", region="MID. EAST",
         place="STRAIT OF HORMUZ \u00b7 ENERGY", status="CONFIRMED",
         head="TANKER ATTACK IN THE STRAIT SENDS BRENT TO $97.71",
         body=("An attack on a tanker lifts Brent to about $97.71 a barrel "
               "\u2014 its first weekly gain in four weeks, with $100 now "
               "in reach."),
         why=("The strait carries a fifth of the world's oil; one more "
              "incident reprices every barrel."),
         src="Reuters / Bloomberg"),
    dict(num=3, art="drones", region="UKRAINE", place="UKRAINE \u00b7 WAR",
         status="CONFIRMED",
         head="RUSSIA FIRES 155 DRONES AT UKRAINE OVERNIGHT",
         body=("83 of them jet-powered Shaheds; defences down 110, but 27 "
               "sites are hit and one person is killed in Zaporizhzhia. "
               "Estonia issues an air-threat warning; NATO jets scramble."),
         why=("Jet drones are faster and harder to stop \u2014 and the war's "
              "air campaign keeps escalating."),
         src="Reuters / Kyiv Independent"),
]

# --- 6 small heroes, drawn BIGGER -------------------------------------------
MED = [
    dict(num=4, art="refinery", region="MID. EAST",
         place="JAZAN, SAUDI ARABIA \u00b7 WAR", status="REPORTED",
         head="HOUTHI STRIKE HITS ARAMCO REFINERY; 1 KILLED",
         body=("A projectile hits the Jazan refinery; a Nepalese worker is "
               "killed and part of the plant stops."),
         src="Reuters / AP", badge="1 KILLED"),
    dict(num=5, art="gaza", region="MID. EAST", place="GAZA \u00b7 WAR",
         status="CONFIRMED",
         head="ISRAELI STRIKE KILLS 10 IN GAZA, INCLUDING HAMAS OFFICIAL",
         body=("Khaled Abu Nada is killed in Deir al-Balah in a strike that "
               "leaves 10 Palestinians dead."),
         src="Reuters / Al Jazeera", badge="10 KILLED"),
    dict(num=6, art="cyber", region="N. AMERICA",
         place="WASHINGTON \u00b7 SECURITY", status="REPORTED",
         head="CYBER BREACH REPORT HITS THE US AIR FORCE",
         body=("A reported security breach touches the US Air Force; the "
               "scope and the intruder are still unclear."),
         src="Reuters", badge="USAF"),
    dict(num=7, art="ebola", region="SUB-SAH. AFR.",
         place="DR CONGO \u00b7 HEALTH", status="CONFIRMED",
         head="EBOLA IN CONGO PASSES 12,021 CASES; 5,904 DEAD",
         body=("Fighting in Ituri drives health workers out as the outbreak "
               "reaches 12,021 confirmed cases."),
         src="WHO / Reuters", badge="12,021"),
    dict(num=8, art="nz", region="OCEANIA", place="WELLINGTON \u00b7 POLITICS",
         status="CONFIRMED",
         head="NEW ZEALAND COALITION LOSES ITS MAJORITY \u2014 BY ONE SEAT",
         body=("The governing coalition holds 65 of 130 seats \u2014 one "
               "short of a majority \u2014 after the latest count."),
         src="Reuters / RNZ", badge="65 / 130"),
    dict(num=9, art="storm", region="N. AMERICA",
         place="UNITED STATES \u00b7 WEATHER", status="REPORTED",
         head="THANKSGIVING STORM KNOCKS OUT POWER ACROSS THE US",
         body=("The holiday storm disrupts power supplies as Americans "
               "travel for Thanksgiving."),
         src="AP / CNN", badge="BLACKOUT"),
]

# --- ALSO list: stories 10-40 (2 columns x 16 rows) -------------------------
ALSO = [
    (10, "SPAIN NEARS ELECTION DAY; CAMPAIGN ENDS"),
    (11, "VENEZUELA WEIGHS LIFTING OPPOSITION BANS"),
    (12, "ASIA-PACIFIC TRADE PACT CHASES EXPANSION"),
    (13, "TRUMP REWRITES NATO TEXT; PUTIN AT G20"),
    (14, "ERDOGAN RATIFIES MECCA DEFENCE PACT"),
    (15, "CAIRO TANKER FIRE: 31 DEAD, 21 HURT"),
    (16, "KARACHI COLLAPSE: 7 DEAD, 14 MISSING"),
    (17, "US FIELDS FIRST HYPERSONIC BATTERY"),
    (18, "NORSE ATLANTIC HALTS FLIGHTS, GOES BUST"),
    (19, "BUNDESTAG PASSES 2027 BUDGET; \u20ac12BN FOR UKRAINE"),
    (20, "US APPROVES $622M F-16 PACKAGE FOR UKRAINE"),
    (21, "UKRAINE DOWNS JET DRONE WITH A LASER"),
    (22, "UKRAINE HITS OIL PLANTS IN BASHKORTOSTAN"),
    (23, "CHINA 5-YEAR PLAN EXPANDS DEFENCE TEACHING"),
    (24, "TAIWAN HOLDS LOCAL ELECTIONS SATURDAY"),
    (25, "LULA NAMES TRABUCO AS BRAZIL FINANCE CHIEF"),
    (26, "MYANMAR REJECTS ICJ RULING ON ROHINGYA"),
    (27, "KIM ORDERS WIDER NUCLEAR DEPLOYMENT"),
    (28, "SERBIA SETS PRESIDENTIAL VOTE FOR 27 DEC"),
    (29, "ECB MINUTES: ANOTHER RATE HIKE LIKELY"),
    (30, "TRUMP TO PHOENIX 4 DEC FOR TSMC EVENT"),
    (31, "UK: 100,000 RESERVISTS TOLD TO UPDATE DATA"),
    (32, "KUWAIT SUMMONS IRAN ENVOY OVER DRONE HIT"),
    (33, "ISRAEL HITS S. LEBANON; HAREDI BLOCK ROAD"),
    (34, "EGYPT IN TALKS FOR 100 FA-50 JETS"),
    (35, "ISIS ATTACK KILLS 13 SOLDIERS IN NIGER"),
    (36, "SEOUL REPATRIATES 6 N. KOREAN DEFECTORS"),
    (37, "FSB WIDENS DATA LIST; PUTIN OKs ARCTIC PLAN"),
    (38, "PARTNERS PLEDGE \u20ac70M FOR UKRAINE DEMINING"),
    (39, "US \u201cNEUTRALISES\u201d CARGO SHIP IN GULF OF OMAN"),
    (40, "UN NAMES 16 HUNGER HOTSPOTS WORLDWIDE"),
]

DATE_CHECK = ("DATE CHECK \u2014 LEFT OUT (earlier): Macy's 100th parade "
    "postponed (26 Nov); Gukesh\u2013Sindarov Game 3 draw (26 Nov); Trump "
    "tariffs on 14 economies (25 Nov); US Q3 GDP 4.3% (25 Nov); Dow 50,183 "
    "close (25 Nov); Pakistan astronaut docks at Tiangong (25 Nov); Senegal "
    "regain AFCON title (24 Nov). NOT YET (after cutoff): Taiwan local "
    "elections (Sat 28 Nov); Macy's parade itself (Sat 28 Nov); Trump "
    "Phoenix TSMC visit (4 Dec); Serbia presidential election (27 Dec).")

FOOTER_GUARANTEE = ("EVERY STORY HERE HAPPENED OR WAS FIRST REPORTED ON "
                    "FRIDAY 27 NOVEMBER 2026 \u2014 NOTHING OLDER, NOTHING LATER.")
FOOTER_SOURCES = ("Sources: Reuters, AP, CNN, Al Jazeera, AFP, DW, Euronews, "
                  "Consilium, KCNA, WHO  \u00b7  Image: 1024 \u00d7 1024  \u00b7  "
                  "40 stories, 10 regions, 14 fields.")
FOOTER_LEGEND = ("STATUS LEGEND:  CONFIRMED = verified by multiple sources   "
                 "\u00b7   REPORTED = press report, not yet independently "
                 "confirmed   \u00b7   CLAIM = one side's account")

# map dots: (story number, longitude, latitude)
MAP_DOTS = [(1, 4.4, 50.8), (2, 56.3, 26.5), (3, 30.5, 50.5), (4, 42.5, 16.9),
            (5, 34.5, 31.4), (6, -77.0, 38.9), (7, 29.5, 1.8),
            (8, 174.8, -41.3), (9, -74.0, 41.0), (10, -3.7, 40.4),
            (11, -66.9, 10.5), (12, 103.8, 1.4), (13, -80.2, 25.8),
            (14, 39.8, 21.4), (15, 31.2, 30.0), (16, 67.0, 24.9),
            (17, -100.0, 39.0), (18, 10.8, 59.9), (19, 13.4, 52.5),
            (20, -87.0, 41.0), (21, 36.2, 49.9), (22, 55.0, 54.0),
            (23, 116.4, 39.9), (24, 121.6, 25.0), (25, -47.9, -15.8),
            (26, 96.2, 19.7), (27, 125.8, 39.0), (28, 20.5, 44.8),
            (29, 8.7, 50.1), (30, -112.1, 33.4), (31, -0.1, 51.5),
            (32, 48.0, 29.4), (33, 35.5, 33.3), (34, 127.0, 37.5),
            (35, 2.1, 13.5), (36, 123.5, 38.5), (37, 37.6, 55.8),
            (38, 32.0, 49.0), (39, 58.0, 24.0), (40, 36.8, -1.3)]

# simplified smooth-coastline continent outlines (lon, lat), hand-drawn
CONTINENTS = [
    # North America
    [(-168, 66), (-152, 70), (-136, 69), (-126, 71), (-113, 68), (-101, 69),
     (-89, 68), (-81, 66), (-71, 62), (-61, 58), (-55, 52), (-53, 47),
     (-61, 43), (-69, 41), (-74, 39), (-76, 35), (-81, 31), (-84, 27),
     (-87, 24), (-90, 21), (-94, 18), (-97, 16), (-104, 20), (-110, 24),
     (-114, 29), (-120, 34), (-124, 40), (-126, 48), (-132, 56), (-148, 60),
     (-162, 60)],
    # South America
    [(-79, 9), (-72, 11), (-64, 10), (-58, 6), (-52, 4), (-50, 0), (-44, -3),
     (-38, -8), (-35, -14), (-39, -20), (-42, -25), (-48, -30), (-52, -34),
     (-58, -38), (-66, -40), (-70, -38), (-73, -32), (-71, -24), (-75, -16),
     (-78, -8), (-81, -2), (-80, 4)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (2, 51),
     (5, 53), (8, 55), (10, 58), (13, 56), (18, 56), (21, 59), (24, 60),
     (28, 62), (30, 66), (26, 69), (20, 70), (14, 71), (8, 70), (5, 68),
     (2, 64), (-2, 60), (-5, 58), (-8, 55), (-10, 52), (-10, 46), (-9, 40),
     (-6, 37)],
    # Africa
    [(-6, 35), (0, 36), (8, 37), (12, 34), (20, 32), (28, 31), (32, 31),
     (35, 28), (34, 24), (36, 20), (38, 15), (40, 11), (44, 11), (48, 11),
     (51, 12), (51, 10), (46, 5), (41, 0), (40, -6), (38, -12), (36, -18),
     (33, -26), (28, -32), (20, -35), (16, -30), (13, -22), (12, -16),
     (13, -10), (9, -2), (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8),
     (-16, 12), (-17, 15), (-16, 20), (-15, 25), (-10, 30)],
    # Arabia
    [(35, 36), (38, 36), (42, 35), (44, 32), (47, 30), (50, 29), (52, 26),
     (55, 24), (57, 22), (56, 18), (53, 15), (48, 14), (44, 13), (42, 15),
     (40, 18), (39, 22), (37, 26), (35, 30), (34, 32)],
    # South Asia
    [(66, 25), (70, 24), (72, 20), (75, 15), (77, 10), (80, 8), (80, 12),
     (84, 18), (88, 21), (91, 22), (93, 20), (94, 17), (92, 22), (89, 25),
     (86, 26), (82, 27), (78, 28), (74, 30), (70, 28)],
    # East + SE Asia
    [(95, 28), (98, 26), (100, 22), (102, 18), (104, 12), (106, 10),
     (104, 8), (101, 6), (100, 2), (98, -4), (101, -2), (104, 1), (106, 4),
     (108, 10), (110, 14), (112, 18), (114, 22), (117, 24), (120, 26),
     (122, 30), (124, 32), (127, 34), (130, 36), (132, 38), (136, 40),
     (140, 42), (142, 44), (140, 46), (136, 44), (132, 43), (128, 40),
     (124, 38), (120, 36), (116, 34), (112, 32), (108, 30), (104, 28),
     (100, 26)],
    # Australia
    [(114, -22), (118, -20), (122, -17), (126, -14), (130, -12), (134, -12),
     (136, -15), (140, -17), (142, -11), (146, -14), (150, -20), (153, -24),
     (153, -28), (150, -32), (146, -37), (140, -38), (136, -35), (132, -32),
     (128, -32), (124, -33), (120, -34), (116, -32), (114, -28)],
    # New Zealand (two small islands)
    [(167, -45), (169, -43), (172, -41), (174, -39), (176, -38), (178, -38),
     (176, -40), (174, -41), (172, -43), (169, -45), (167, -46)],
]


# --- flat-vector illustrations (each on its own layer, clipped on paste) ------

def layer(w, h, bg):
    im = Image.new("RGB", (w, h), bg)
    return im, ImageDraw.Draw(im)


def star5(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def art_eu(w, h):
    """EU summit: blue field, circle of gold stars, round table, flags."""
    im, d = layer(w, h, (22, 52, 130))
    cx, cy, rr = int(w * 0.26), int(h * 0.40), 26
    for k in range(12):
        a = -math.pi / 2 + k * math.pi / 6
        star5(d, cx + rr * math.cos(a), cy + rr * math.sin(a), 5, GOLD)
    d.ellipse([cx - 62, cy + 26, cx + 62, h - 4], fill=(235, 230, 215),
              outline=NAVY, width=2)
    d.ellipse([cx - 62, cy + 26, cx + 62, cy + 44], fill=(250, 246, 235))
    for i, col in enumerate((BLUE, RED, GREEN, ORANGE, PURPLE, TEAL)):
        x0 = cx - 50 + i * 18
        d.rectangle([x0, cy + 50, x0 + 12, cy + 62], fill=col, outline=WHITE,
                    width=1)
    # Berlaymont block on the right
    d.rectangle([int(w * 0.64), int(h * 0.50), w - 8, h - 4],
                fill=(205, 205, 212))
    for i in range(4):
        x0 = int(w * 0.66) + i * 17
        d.rectangle([x0, int(h * 0.58), x0 + 8, h - 10], fill=NAVY)
    d.rectangle([int(w * 0.64), int(h * 0.42), w - 8, int(h * 0.50)], fill=NAVY)
    d.rectangle([int(w * 0.68), int(h * 0.20), int(w * 0.92), int(h * 0.34)],
                fill=RED, outline=WHITE, width=1)
    f = mk_font(9, bold=True)
    d.text((int(w * 0.80) - measure(d, "NO DEAL", f) / 2, int(h * 0.23)),
           "NO DEAL", font=f, fill=WHITE)
    return im


def art_hormuz(w, h):
    """Tanker in the strait: sea, hull, containers, flame, price tag."""
    im, d = layer(w, h, (24, 58, 96))
    d.ellipse([int(w * 0.84), 6, int(w * 0.97), 26], fill=(240, 220, 140))
    d.rectangle([0, int(h * 0.66), w, h], fill=(18, 48, 80))
    for i in range(5):  # waves
        d.line([(0, int(h * 0.70) + i * 6), (w, int(h * 0.70) + i * 6)],
               fill=(70, 120, 165), width=1)
    # tanker hull
    d.polygon([(int(w * 0.06), int(h * 0.52)), (int(w * 0.88), int(h * 0.52)),
               (int(w * 0.80), int(h * 0.68)), (int(w * 0.12), int(h * 0.68))],
              fill=(150, 40, 40), outline=WHITE, width=1)
    for i, col in enumerate((BLUE, GOLD, GREEN, ORANGE)):
        x0 = int(w * 0.14) + i * 62
        d.rectangle([x0, int(h * 0.34), x0 + 52, int(h * 0.52)], fill=col,
                    outline=WHITE, width=1)
    d.rectangle([int(w * 0.76), int(h * 0.26), int(w * 0.86), int(h * 0.52)],
                fill=(240, 240, 235), outline=NAVY, width=1)
    # flame above the deck
    fx = int(w * 0.42)
    d.polygon([(fx, int(h * 0.34)), (fx + 9, int(h * 0.10)),
               (fx + 18, int(h * 0.34))], fill=(255, 140, 0))
    d.polygon([(fx + 5, int(h * 0.34)), (fx + 9, int(h * 0.20)),
               (fx + 13, int(h * 0.34))], fill=YELLOW)
    for i in range(3):  # smoke
        d.ellipse([int(w * 0.60) + i * 12, 4 + i * 7,
                   int(w * 0.60) + i * 12 + 16, 18 + i * 7],
                  fill=(120, 120, 128))
    # price tag on the sea, clear of the number badge
    d.rectangle([int(w * 0.04), int(h * 0.74), int(w * 0.32), int(h * 0.92)],
                fill=WHITE, outline=NAVY, width=1)
    f = mk_font(11, bold=True)
    d.text((int(w * 0.06), int(h * 0.77)), "$97.71", font=f, fill=RED)
    f2 = mk_font(7, bold=True)
    d.text((int(w * 0.06), int(h * 0.845)), "BRENT / BARREL", font=f2,
           fill=NAVY)
    return im


def art_drones(w, h):
    """Night sky, drone silhouettes with lights, interception bursts."""
    im, d = layer(w, h, (12, 14, 34))
    rnd = random.Random(27)
    for _ in range(30):
        x = rnd.randint(4, w - 4)
        y = rnd.randint(4, int(h * 0.45))
        d.ellipse([x, y, x + 2, y + 2], fill=WHITE)
    d.ellipse([int(w * 0.82), 6, int(w * 0.95), 24], fill=(240, 230, 180))
    # ground line + city silhouette
    d.rectangle([0, int(h * 0.82), w, h], fill=(8, 10, 22))
    for i, bh in enumerate((18, 26, 14, 22, 16)):
        x0 = 8 + i * 62
        d.rectangle([x0, int(h * 0.82) - bh, x0 + 44, int(h * 0.82)],
                    fill=(20, 22, 40))
        for wy in range(int(h * 0.82) - bh + 4, int(h * 0.82) - 2, 8):
            d.rectangle([x0 + 6, wy, x0 + 11, wy + 3], fill=(255, 200, 80))
    # drones: small X bodies with red/green lights
    for cx, cy, s in ((int(w * 0.20), int(h * 0.30), 10),
                      (int(w * 0.48), int(h * 0.42), 12),
                      (int(w * 0.72), int(h * 0.28), 9)):
        d.line([(cx - s, cy - s), (cx + s, cy + s)], fill=(200, 200, 210),
               width=2)
        d.line([(cx - s, cy + s), (cx + s, cy - s)], fill=(200, 200, 210),
               width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(60, 60, 70),
                  outline=WHITE, width=1)
        d.ellipse([cx - s - 2, cy - s - 2, cx - s + 2, cy - s + 2], fill=RED)
        d.ellipse([cx + s - 2, cy - s - 2, cx + s + 2, cy - s + 2], fill=GREEN)
    # interception bursts
    for cx, cy in ((int(w * 0.34), int(h * 0.55)), (int(w * 0.62), int(h * 0.60))):
        for k in range(8):
            a = k * math.pi / 4
            d.line([(cx, cy), (cx + 14 * math.cos(a), cy + 14 * math.sin(a))],
                   fill=YELLOW, width=2)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 140, 0))
    return im


def art_refinery(w, h):
    """Jazan refinery at dusk: towers, flames, sea, smoke."""
    im, d = layer(w, h, (52, 38, 62))
    d.rectangle([0, int(h * 0.72), w, h], fill=(24, 60, 90))
    for i in range(4):
        d.line([(0, int(h * 0.78) + i * 5), (w, int(h * 0.78) + i * 5)],
               fill=(80, 130, 170), width=1)
    d.rectangle([12, int(h * 0.36), 46, int(h * 0.72)], fill=(96, 96, 100))
    d.rectangle([52, int(h * 0.50), 84, int(h * 0.72)], fill=(116, 116, 120))
    d.rectangle([90, int(h * 0.22), 104, int(h * 0.72)], fill=(136, 136, 140))
    d.rectangle([110, int(h * 0.42), 160, int(h * 0.72)], fill=(96, 96, 100))
    for i in range(3):  # flames on the tanks
        x = 20 + i * 46
        d.polygon([(x, int(h * 0.36)), (x + 8, int(h * 0.14)),
                   (x + 16, int(h * 0.36))], fill=(255, 140, 0))
        d.polygon([(x + 4, int(h * 0.36)), (x + 8, int(h * 0.24)),
                   (x + 12, int(h * 0.36))], fill=YELLOW)
    d.ellipse([int(w * 0.80), 8, int(w * 0.97), 28], fill=(240, 220, 140))
    for i in range(3):  # smoke
        d.ellipse([186 + i * 14, 6 + i * 8, 206 + i * 14, 22 + i * 8],
                  fill=(120, 120, 128))
    return im


def art_gaza(w, h):
    """Gaza night: stars, moon, dark skyline, minaret, smoke column."""
    im, d = layer(w, h, (14, 14, 34))
    rnd = random.Random(7)
    for _ in range(26):
        x = rnd.randint(4, w - 4)
        y = rnd.randint(4, int(h * 0.5))
        d.ellipse([x, y, x + 2, y + 2], fill=WHITE)
    d.ellipse([int(w * 0.80), 6, int(w * 0.94), 22], fill=(240, 230, 180))
    for i, bh in enumerate((28, 42, 24, 36, 30)):  # buildings
        x0 = 8 + i * 62
        d.rectangle([x0, h - bh, x0 + 50, h], fill=(10, 10, 22))
        for wy in range(h - bh + 6, h - 4, 10):
            d.rectangle([x0 + 6, wy, x0 + 12, wy + 5], fill=(255, 200, 80))
    d.rectangle([int(w * 0.90), int(h * 0.28), int(w * 0.93), h],
                fill=(10, 10, 22))  # minaret
    d.polygon([(int(w * 0.88), int(h * 0.28)), (int(w * 0.95), int(h * 0.28)),
               (int(w * 0.915), int(h * 0.14))], fill=(10, 10, 22))
    for i in range(4):  # smoke column
        d.ellipse([int(w * 0.52) + i * 8, 10 + i * 10,
                   int(w * 0.52) + i * 8 + 18, 26 + i * 10],
                  fill=(90, 90, 100))
    return im


def art_cyber(w, h):
    """Cyber breach: dark circuit board, shield, warning triangle, bits."""
    im, d = layer(w, h, (10, 18, 32))
    rnd = random.Random(11)
    # circuit traces
    for _ in range(9):
        x0 = rnd.randint(0, w // 2)
        y0 = rnd.randint(0, h)
        d.line([(x0, y0), (x0 + 40, y0), (x0 + 52, y0 + 18)],
               fill=(40, 90, 110), width=2)
        d.ellipse([x0 + 48, y0 + 14, x0 + 56, y0 + 22], fill=(60, 160, 180))
    # binary rain
    f = mk_font(8, bold=True)
    for i in range(12):
        x = rnd.randint(4, w - 10)
        y = rnd.randint(4, int(h * 0.5))
        d.text((x, y), rnd.choice(("0", "1")), font=f, fill=(60, 140, 120))
    # shield centre
    cx, cy = int(w * 0.62), int(h * 0.50)
    d.polygon([(cx, cy - 34), (cx + 30, cy - 22), (cx + 30, cy + 6),
               (cx, cy + 34), (cx - 30, cy + 6), (cx - 30, cy - 22)],
              fill=(200, 40, 40), outline=WHITE, width=2)
    d.polygon([(cx, cy - 22), (cx + 20, cy - 14), (cx + 20, cy + 4),
               (cx, cy + 22), (cx - 20, cy + 4), (cx - 20, cy - 14)],
              fill=(255, 255, 255))
    f2 = mk_font(16, bold=True)
    d.text((cx - measure(d, "!", f2) / 2, cy - 12), "!", font=f2, fill=RED)
    # warning triangle
    tx, ty = int(w * 0.18), int(h * 0.72)
    d.polygon([(tx, ty - 14), (tx + 15, ty + 10), (tx - 15, ty + 10)],
              fill=YELLOW, outline=NAVY, width=1)
    f3 = mk_font(10, bold=True)
    d.text((tx - measure(d, "!", f3) / 2, ty - 7), "!", font=f3, fill=NAVY)
    return im


def art_ebola(w, h):
    """Ebola response: clinic tent, red cross, virus spheres, hazmat dots."""
    im, d = layer(w, h, (222, 214, 190))
    # ground
    d.rectangle([0, int(h * 0.74), w, h], fill=(150, 130, 100))
    # tent
    d.polygon([(int(w * 0.10), int(h * 0.74)), (int(w * 0.38), int(h * 0.30)),
               (int(w * 0.66), int(h * 0.74))], fill=(245, 242, 232),
              outline=NAVY, width=2)
    d.rectangle([int(w * 0.33), int(h * 0.56), int(w * 0.43), int(h * 0.74)],
                fill=NAVY)
    # red cross on the tent
    cx, cy = int(w * 0.38), int(h * 0.44)
    d.rectangle([cx - 4, cy - 12, cx + 4, cy + 12], fill=RED)
    d.rectangle([cx - 12, cy - 4, cx + 12, cy + 4], fill=RED)
    # virus spheres with spikes
    for vx, vy, vr in ((int(w * 0.76), int(h * 0.26), 16),
                       (int(w * 0.88), int(h * 0.52), 12)):
        for k in range(10):
            a = k * math.pi / 5
            d.line([(vx, vy), (vx + (vr + 6) * math.cos(a),
                               vy + (vr + 6) * math.sin(a))],
                   fill=(120, 40, 40), width=2)
        d.ellipse([vx - vr, vy - vr, vx + vr, vy + vr], fill=(170, 50, 50),
                  outline=WHITE, width=1)
    # hazmat-suited workers (simple figures)
    for x0 in (int(w * 0.70), int(w * 0.82)):
        d.ellipse([x0, int(h * 0.62), x0 + 12, int(h * 0.74)], fill=YELLOW,
                  outline=NAVY, width=1)
        d.ellipse([x0 + 2, int(h * 0.56), x0 + 10, int(h * 0.64)], fill=YELLOW,
                  outline=NAVY, width=1)
    return im


def art_nz(w, h):
    """Wellington: Beehive parliament, ballot box, flag stripes."""
    im, d = layer(w, h, (196, 222, 238))
    d.rectangle([0, int(h * 0.76), w, h], fill=(90, 130, 90))
    # Beehive (round parliament building)
    d.ellipse([int(w * 0.12), int(h * 0.30), int(w * 0.52), int(h * 0.76)],
              fill=(235, 230, 215), outline=NAVY, width=2)
    for i in range(4):
        yy = int(h * 0.38) + i * 10
        d.arc([int(w * 0.14), yy, int(w * 0.50), yy + 8], 0, 180, fill=NAVY,
              width=1)
    d.rectangle([int(w * 0.28), int(h * 0.20), int(w * 0.36), int(h * 0.32)],
                fill=NAVY)
    # flag pole + flag
    d.line([(int(w * 0.62), int(h * 0.18)), (int(w * 0.62), int(h * 0.76))],
           fill=NAVY, width=2)
    d.polygon([(int(w * 0.62), int(h * 0.18)), (int(w * 0.86), int(h * 0.26)),
               (int(w * 0.62), int(h * 0.34))], fill=(30, 60, 140))
    star5(d, int(w * 0.70), int(h * 0.26), 6, RED)
    # ballot box
    d.rectangle([int(w * 0.66), int(h * 0.56), int(w * 0.90), int(h * 0.76)],
                fill=(240, 240, 235), outline=NAVY, width=2)
    d.rectangle([int(w * 0.72), int(h * 0.52), int(w * 0.84), int(h * 0.56)],
                fill=NAVY)
    d.rectangle([int(w * 0.74), int(h * 0.44), int(w * 0.82), int(h * 0.52)],
                fill=WHITE, outline=NAVY, width=1)
    return im


def art_storm(w, h):
    """Thanksgiving storm: dark clouds, rain, lightning, power lines."""
    im, d = layer(w, h, (96, 104, 128))
    rnd = random.Random(5)
    for _ in range(30):  # rain streaks
        x = rnd.randint(0, w)
        y = rnd.randint(0, h)
        d.line([(x, y), (x - 5, y + 12)], fill=(200, 210, 225), width=1)
    # clouds
    for cx, cy, r in ((int(w * 0.22), int(h * 0.18), 30),
                      (int(w * 0.55), int(h * 0.12), 36),
                      (int(w * 0.82), int(h * 0.22), 28)):
        d.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], fill=(60, 66, 84))
        d.ellipse([cx - r // 2, cy - r, cx + r // 2, cy + r // 3],
                  fill=(70, 76, 96))
    # lightning bolt
    bx = int(w * 0.58)
    d.polygon([(bx, int(h * 0.30)), (bx - 12, int(h * 0.58)),
               (bx - 2, int(h * 0.58)), (bx - 14, int(h * 0.82)),
               (bx + 6, int(h * 0.52)), (bx - 2, int(h * 0.52)),
               (bx + 10, int(h * 0.30))], fill=YELLOW, outline=(200, 160, 0),
              width=1)
    # power lines + leaning pole
    d.line([(0, int(h * 0.66)), (w, int(h * 0.60))], fill=INK, width=2)
    d.line([(int(w * 0.16), int(h * 0.56)), (int(w * 0.12), h)], fill=INK,
           width=4)
    d.line([(int(w * 0.16), int(h * 0.56)), (int(w * 0.10), int(h * 0.62))],
           fill=INK, width=2)
    # fallen tree
    d.line([(int(w * 0.78), h), (int(w * 0.92), int(h * 0.78))], fill=(90, 60, 30),
           width=5)
    d.ellipse([int(w * 0.88), int(h * 0.70), int(w * 0.99), int(h * 0.84)],
              fill=(40, 90, 50))
    return im


ART = {"eu": art_eu, "hormuz": art_hormuz, "drones": art_drones,
       "refinery": art_refinery, "gaza": art_gaza, "cyber": art_cyber,
       "ebola": art_ebola, "nz": art_nz, "storm": art_storm}


# --- page sections ------------------------------------------------------------
HERO_H = 252
MED_H = 148
BIG_ART_H = 112
MED_ART_H = 70


def draw_topbar(d, y):
    d.rectangle([MX, y, MX + CW, y + 14], fill=NAVY)
    f = shrink_font(d, TOPBAR, CW - 12, 10, bold=True)
    d.text((MX + (CW - measure(d, TOPBAR, f)) / 2, y + 2), TOPBAR, font=f,
           fill=WHITE)
    return y + 14


def draw_masthead(d, y):
    f1 = shrink_font(d, TITLE, CW - 20, 52, bold=True, serif=True)
    d.text((MX + (CW - measure(d, TITLE, f1)) / 2, y), TITLE, font=f1,
           fill=NAVY)
    f2 = shrink_font(d, SUBHEAD, CW - 20, 13, italic=True, serif=True)
    d.text((MX + (CW - measure(d, SUBHEAD, f2)) / 2, y + 52), SUBHEAD, font=f2,
           fill=RED)
    return y + 66


def draw_chips(d, y):
    size = 10
    while size > 7:
        f = mk_font(size, bold=True)
        tot = -6
        for name, n, _ in REGIONS:
            tot += measure(d, f"{name} {n}", f) + 18 + 6
        if tot <= CW:
            break
        size -= 1
    f = mk_font(size, bold=True)
    x = MX
    for name, n, col in REGIONS:
        t = f"{name} {n}"
        wd = measure(d, t, f) + 18
        d.rounded_rectangle([x, y, x + wd, y + 18], radius=9, fill=col)
        d.text((x + 9, y + (18 - size) / 2 - 1), t, font=f, fill=WHITE)
        x += wd + 6
    return y + 18


def draw_fields(d, y):
    lab = "14 FIELDS"
    fl = mk_font(10, bold=True)
    d.text((MX, y + 2), lab, font=fl, fill=RED)
    txt = "  \u00b7  ".join(f"{n} {c}" for n, c in FIELDS)
    f = shrink_font(d, txt, CW - measure(d, lab, fl) - 14, 9)
    d.text((MX + measure(d, lab, fl) + 8, y + 3), txt, font=f, fill=INK)
    return y + 15


def draw_numbers(d, y):
    hline(d, MX, y, CW, NAVY)
    colw = CW / 6
    for i, (num, lab) in enumerate(NUMBERS):
        cx = MX + colw * i + colw / 2
        f1 = mk_font(20, bold=True)
        d.text((cx - measure(d, num, f1) / 2, y + 3), num, font=f1, fill=RED)
        f2 = mk_font(8, bold=True)
        d.text((cx - measure(d, lab, f2) / 2, y + 27), lab, font=f2, fill=NAVY)
    hline(d, MX, y + 38, CW, NAVY)
    return y + 38


def draw_utc(d, y):
    d.rectangle([MX, y, MX + CW, y + 22], fill=NAVY)
    size = 9
    while size > 7:
        fl = mk_font(size, bold=True)
        tot = measure(d, UTC_LABEL, fl) + 22
        for t, ev in UTC_EVENTS:
            tot += measure(d, t, fl) + 4 + measure(d, ev, fl) + 14
        if tot <= CW - 16:
            break
        size -= 1
    fl = mk_font(size, bold=True)
    x = MX + 8
    d.text((x, y + (22 - size) / 2 - 1), UTC_LABEL, font=fl, fill=WHITE)
    x += measure(d, UTC_LABEL, fl) + 12
    for i, (t, ev) in enumerate(UTC_EVENTS):
        d.text((x, y + (22 - size) / 2 - 1), t, font=fl, fill=(255, 120, 120))
        x += measure(d, t, fl) + 4
        d.text((x, y + (22 - size) / 2 - 1), ev, font=fl, fill=WHITE)
        x += measure(d, ev, fl)
        if i < len(UTC_EVENTS) - 1:
            d.text((x, y + (22 - size) / 2 - 1), "  \u00b7  ", font=fl,
                   fill=(150, 150, 150))
            x += measure(d, "  \u00b7  ", fl)
    return y + 22


def draw_hero(d, x, y, w, hero):
    img = ART[hero["art"]](w, BIG_ART_H)
    d._image.paste(img, (x, y))
    badge_num(d, x + 16, y + 16, hero["num"])
    if hero["num"] == 1:  # TOP STORY ribbon
        rw, rh = 92, 16
        d.rectangle([x + w - rw - 4, y + 6, x + w - 4, y + 6 + rh], fill=RED,
                    outline=WHITE, width=1)
        f = mk_font(9, bold=True)
        d.text((x + w - 4 - rw / 2 - measure(d, "TOP STORY", f) / 2, y + 7),
               "TOP STORY", font=f, fill=WHITE)
    col = REGION_COLOUR[hero["region"]]
    d.rectangle([x, y + BIG_ART_H, x + w, y + BIG_ART_H + 14], fill=col)
    f = mk_font(9, bold=True)
    d.text((x + 4, y + BIG_ART_H + 2), hero["place"], font=f, fill=WHITE)
    st = hero["status"]
    sfill = WHITE if st == "CONFIRMED" else YELLOW
    d.text((x + w - 4 - measure(d, st, f), y + BIG_ART_H + 2), st, font=f,
           fill=sfill)
    yy = y + BIG_ART_H + 18
    fh = mk_font(15, bold=True, serif=True)
    for ln in wrap_text(d, hero["head"], fh, w - 8)[:2]:
        d.text((x + 4, yy), ln, font=fh, fill=NAVY)
        yy += 17
    yy += 2
    fb = mk_font(10)
    for ln in wrap_text(d, hero["body"], fb, w - 8)[:3]:
        d.text((x + 4, yy), ln, font=fb, fill=INK)
        yy += 12
    yy += 2
    d.text((x + 4, yy), "WHY IT MATTERS", font=mk_font(9, bold=True), fill=RED)
    yy += 12
    fi = mk_font(10, italic=True)
    for ln in wrap_text(d, hero["why"], fi, w - 8)[:2]:
        d.text((x + 4, yy), ln, font=fi, fill=INK)
        yy += 12
    yy += 2
    d.text((x + 4, yy), hero["src"], font=mk_font(8), fill=GREY)
    assert yy + 8 <= y + HERO_H, f"hero {hero['num']} overflows: {yy}"
    return y + HERO_H


def draw_medium(d, x, y, w, m):
    img = ART[m["art"]](w, MED_ART_H)
    d._image.paste(img, (x, y))
    badge_num(d, x + 14, y + 14, m["num"], r=10)
    fb = mk_font(8, bold=True)
    bw = measure(d, m["badge"], fb) + 8
    d.rectangle([x + w - 4 - bw, y + 4, x + w - 4, y + 17], fill=RED)
    d.text((x + w - 8 - measure(d, m["badge"], fb), y + 6), m["badge"],
           font=fb, fill=WHITE)
    col = REGION_COLOUR[m["region"]]
    d.rectangle([x, y + MED_ART_H, x + w, y + MED_ART_H + 13], fill=col)
    f = mk_font(7, bold=True)
    d.text((x + 4, y + MED_ART_H + 3), m["place"], font=f, fill=WHITE)
    st = m["status"]
    sfill = WHITE if st == "CONFIRMED" else YELLOW
    d.text((x + w - 4 - measure(d, st, f), y + MED_ART_H + 3), st, font=f,
           fill=sfill)
    yy = y + MED_ART_H + 17
    fh = mk_font(12, bold=True)
    for ln in wrap_text(d, m["head"], fh, w - 8)[:2]:
        d.text((x + 4, yy), ln, font=fh, fill=NAVY)
        yy += 13
    yy += 2
    fb2 = mk_font(9)
    for ln in wrap_text(d, m["body"], fb2, w - 8)[:2]:
        d.text((x + 4, yy), ln, font=fb2, fill=INK)
        yy += 11
    yy += 2
    d.text((x + 4, yy), m["src"], font=mk_font(8), fill=GREY)
    assert yy + 8 <= y + MED_H, f"medium {m['num']} overflows: {yy}"
    return y + MED_H


def draw_map(d, x, y, w, h):
    im = Image.new("RGB", (w, h), (238, 232, 216))
    md = ImageDraw.Draw(im)
    md.rectangle([0, 0, w - 1, h - 1], outline=(180, 170, 150), width=1)
    for lon in range(-180, 181, 30):
        px = (lon + 180) / 360 * w
        md.line([(px, 0), (px, h)], fill=(215, 208, 195), width=1)
    for lat in range(-60, 91, 30):
        py = (85 - lat) / 145 * h
        md.line([(0, py), (w, py)], fill=(215, 208, 195), width=1)

    def proj(lon, lat):
        return ((lon + 180) / 360 * w, (85 - lat) / 145 * h)

    for poly in CONTINENTS:
        md.polygon([proj(lon, lat) for lon, lat in poly], fill=TAN,
                   outline=(160, 150, 130))
    f = mk_font(6, bold=True)
    for n, lon, lat in MAP_DOTS:
        px, py = proj(lon, lat)
        md.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED, outline=WHITE,
                   width=1)
        t = str(n)
        md.text((px - measure(md, t, f) / 2, py - 3.5), t, font=f, fill=WHITE)
    d._image.paste(im, (x, y))


def draw_bottom(d, y, h):
    fT = mk_font(10, bold=True)
    d.text((MX, y), "WHERE IT HAPPENED", font=fT, fill=NAVY)
    ax = MX + 310
    aw = CW - 310
    d.text((ax, y), "ALSO ON 27 NOVEMBER \u2014 31 MORE STORIES", font=fT,
           fill=NAVY)
    hline(d, MX, y + 13, CW, NAVY)
    map_h = h - 15 - 45
    draw_map(d, MX, y + 16, 300, map_h)
    ly = y + 16 + map_h + 4
    d.text((MX, ly), "DOTS = STORY NUMBERS \u00b7 COLOURS = REGIONS",
           font=mk_font(7, bold=True), fill=GREY)
    ly += 11
    f7 = mk_font(7)
    for row in (REGIONS[:4], REGIONS[4:8], REGIONS[8:]):
        xx = MX
        for name, n, col in row:
            d.rectangle([xx, ly + 1, xx + 7, ly + 8], fill=col)
            xx += 8
            t = f"{name} {n}"
            d.text((xx, ly), t, font=f7, fill=INK)
            xx += measure(d, t, f7) + 4
        ly += 10
    colw = (aw - 8) // 2
    for ci in range(2):
        cx = ax + ci * (colw + 8)
        for ri in range(16):
            idx = ci * 16 + ri
            if idx >= len(ALSO):
                break
            n, head = ALSO[idx]
            yy = y + 16 + ri * 9
            fn = mk_font(8, bold=True)
            d.text((cx, yy), f"{n}", font=fn, fill=RED)
            fh = mk_font(8)
            if measure(d, head, fh) > colw - 18:
                fh = mk_font(7)
            d.text((cx + 16, yy), head, font=fh, fill=INK)
    return y + h


def draw_datecheck(d, y):
    d.rectangle([MX, y, MX + CW, y + 46], outline=RED, width=1)
    lines = wrap_text(d, DATE_CHECK, mk_font(8), CW - 12)
    yy = y + 3
    for ln in lines[:4]:
        d.text((MX + 6, yy), ln, font=mk_font(8), fill=INK)
        yy += 10
    return y + 46


def draw_footer(d, y):
    f1 = mk_font(9, bold=True)
    d.text((MX + (CW - measure(d, FOOTER_GUARANTEE, f1)) / 2, y),
           FOOTER_GUARANTEE, font=f1, fill=NAVY)
    f2 = mk_font(8)
    d.text((MX + (CW - measure(d, FOOTER_SOURCES, f2)) / 2, y + 11),
           FOOTER_SOURCES, font=f2, fill=GREY)
    d.text((MX + (CW - measure(d, FOOTER_LEGEND, f2)) / 2, y + 22),
           FOOTER_LEGEND, font=f2, fill=INK)
    return y + 32


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    y = 8
    y = draw_topbar(d, y)
    y += 2
    y = draw_masthead(d, y)
    y += 2
    y = draw_chips(d, y)
    y += 2
    y = draw_fields(d, y)
    y += 2
    y = draw_numbers(d, y)
    y += 2
    y = draw_utc(d, y)
    y += 3
    hw = (CW - 12) // 3
    for i, hero in enumerate(BIG):
        draw_hero(d, MX + i * (hw + 6), y, hw, hero)
    y += HERO_H
    y += 4
    mw = (CW - 12) // 3
    for row in (MED[:3], MED[3:]):
        for i, m in enumerate(row):
            draw_medium(d, MX + i * (mw + 6), y, mw, m)
        y += MED_H
        if row is MED[:3]:
            y += 4
    y += 3
    footer_y = H - 34
    datecheck_y = footer_y - 2 - 46
    bottom_h = datecheck_y - 2 - y
    y = draw_bottom(d, y, bottom_h)
    y += 2
    y = draw_datecheck(d, y)
    y += 2
    y = draw_footer(d, y)
    assert y <= H, f"final y {y} exceeds {H}"
    print("final y:", y)
    img.save("entry.png", format="PNG", optimize=True)
    data = open("entry.png", "rb").read()
    print("size:", len(data), "sha256:", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    build()
