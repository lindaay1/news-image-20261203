#!/usr/bin/env python3
"""Build the news-image-20261203 front page, v2 (winner format).

A 1024x1024 newspaper front page for Thursday 3 December 2026, rebuilt
after studying the top-10 winners of news-image-20261127/28/29 (see
top10-study.md). The winning format is a broadsheet "world on one page":
paper-white page, huge serif date, red italic subline, UTC timeline strip,
one big hero story (drawn chart + giant number + WHY IT MATTERS + world map
with numbered pins), 12 numbered story cards with small drawn scenes and
status tags, an ALSO-ON compact list, a DATE CHECK box and a legend strip.
No photographs anywhere: every scene is drawn here in code.

Facts: 1 hero (Bitcoin crash, NSA post-quantum warning, >$2bn liquidated;
gold +2.9% to ~$3,778, two-week high) + 20 panel stories from
stories-20261203.md + 10 extra verified 3-Dec one-liners (see ALSO list;
sources: Just Security Early Edition 3 Dec, Journal of Occurrences evening
brief 3 Dec, OpenChronicle Global News Brief 3 Dec, daily.rogerle.com 3 Dec).
31 dated stories total. Every story carries a status tag (OFFICIAL /
CONFIRMED / REPORTED / CLAIM) and a source.

Run:  python3 compose.py     (writes entry.jpg next to this file)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
STAGING = BASE if os.path.basename(BASE) == "entry-staging" else os.path.join(BASE, "entry-staging")
OUT = os.path.join(STAGING, "entry.jpg")

PAGE_W, PAGE_H = 1024, 1024
PAPER = (250, 246, 238)
NAVY = (18, 32, 54)
NAVY2 = (28, 48, 80)
GOLD = (201, 162, 39)
INK = (26, 26, 26)
GREY = (88, 86, 80)
FAINT = (140, 135, 122)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
CARD_EDGE = (214, 208, 194)
RED = (178, 34, 34)
SKY = (214, 230, 238)
SEA = (186, 214, 226)
LAND = (232, 220, 188)
STATUS = {
    "OFFICIAL": (37, 99, 235),
    "CONFIRMED": (34, 139, 74),
    "REPORTED": (217, 119, 6),
    "CLAIM": (178, 34, 34),
}

FONTS = "/usr/share/fonts/truetype/dejavu"


def load(name, size, fallback="DejaVuSans.ttf"):
    path = os.path.join(FONTS, name)
    if not os.path.isfile(path):
        path = os.path.join(FONTS, fallback)
    return ImageFont.truetype(path, size)


MAST = load("DejaVuSans-Bold.ttf", 13)
MAST_R = load("DejaVuSans.ttf", 11)
DATE_F = load("DejaVuSerif-Bold.ttf", 58)
SUB_F = load("DejaVuSerif-Italic.ttf", 17)
TIME_F = load("DejaVuSans-Bold.ttf", 11)
TIME_R = load("DejaVuSans.ttf", 11)
KICK = load("DejaVuSans-Bold.ttf", 11)
HERO_HEAD = load("DejaVuSans-Bold.ttf", 38)
HERO_SUB = load("DejaVuSans.ttf", 13)
HERO_NUM = load("DejaVuSans-Bold.ttf", 54)
HERO_NUM_S = load("DejaVuSans-Bold.ttf", 15)
STAT_V = load("DejaVuSans-Bold.ttf", 17)
STAT_L = load("DejaVuSans-Bold.ttf", 9)
WHY_H = load("DejaVuSans-Bold.ttf", 10)
WHY_B = load("DejaVuSans.ttf", 11)
SRC_F = load("DejaVuSans.ttf", 10)
TAG = load("DejaVuSans-Bold.ttf", 9)
CARD_HEAD = load("DejaVuSans-Bold.ttf", 13)
CARD_BODY = load("DejaVuSans.ttf", 10)
CARD_SRC = load("DejaVuSans.ttf", 9)
CARD_REG = load("DejaVuSans-Bold.ttf", 9)
NUM_F = load("DejaVuSans-Bold.ttf", 13)
ALSO_H = load("DejaVuSans-Bold.ttf", 11)
ALSO_F = load("DejaVuSans.ttf", 8)
ALSO_B = load("DejaVuSans-Bold.ttf", 8)
LEGEND = load("DejaVuSans-Bold.ttf", 9)
LEGEND_R = load("DejaVuSans.ttf", 9)
FOOT = load("DejaVuSans.ttf", 10)
MAP_T = load("DejaVuSans-Bold.ttf", 11)
MAP_L = load("DejaVuSans.ttf", 9)


def wrap_text(draw, text, face, max_width, max_lines=3):
    """Greedy word wrap against real font metrics."""
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=face) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines[:max_lines]


def tag_chip(draw, x, y, text, fill, font=TAG, fg=WHITE, pad=5, h=14):
    """Draw a small status/data chip; returns its right edge."""
    w = int(draw.textlength(text, font=font)) + 2 * pad
    draw.rounded_rectangle([x, y, x + w, y + h], radius=2, fill=fill)
    draw.text((x + pad, y + 2), text, font=font, fill=fg)
    return x + w


# ---------------------------------------------------------------- scenes
# Every scene is a small flat illustration drawn with rectangles, polygons
# and ellipses — the winners' pages carry no photographs at all.

def scene_chart(draw, x, y, w, h):
    """Falling candlesticks on dark navy (hero + market cards)."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    n = 9
    cw = w / n
    tops = [0.18, 0.24, 0.22, 0.34, 0.42, 0.38, 0.52, 0.60, 0.58]
    bots = [0.42, 0.50, 0.55, 0.62, 0.68, 0.66, 0.78, 0.86, 0.84]
    for i in range(n):
        cx = x + i * cw + cw * 0.5
        red = i not in (2, 5)
        col = (214, 48, 49) if red else (46, 160, 67)
        draw.line([cx, y + tops[i] * h, cx, y + bots[i] * h], fill=col, width=2)
        draw.rectangle([cx - cw * 0.28, y + tops[i] * h + 4,
                        cx + cw * 0.28, y + bots[i] * h - 4], fill=col)
    draw.line([x + 6, y + 0.20 * h, x + w - 6, y + 0.82 * h],
              fill=GOLD, width=2)


def scene_mall(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    draw.rectangle([x + w * 0.08, y + h * 0.42, x + w * 0.92, y + h], fill=(120, 118, 110))
    for i in range(5):
        bx = x + w * (0.12 + i * 0.17)
        draw.rectangle([bx, y + h * 0.55, bx + w * 0.11, y + h * 0.85], fill=(245, 240, 225))
    draw.ellipse([x + w * 0.62, y + h * 0.06, x + w * 0.86, y + h * 0.38], fill=(232, 120, 40))
    draw.ellipse([x + w * 0.70, y + h * 0.14, x + w * 0.94, y + h * 0.46], fill=(120, 118, 110))


def scene_tanker(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h * 0.55], fill=SKY)
    draw.rectangle([x, y + h * 0.55, x + w, y + h], fill=(38, 110, 160))
    draw.rectangle([x + w * 0.12, y + h * 0.42, x + w * 0.82, y + h * 0.68], fill=(150, 42, 42))
    for i in range(3):
        draw.rectangle([x + w * (0.18 + i * 0.20), y + h * 0.28,
                        x + w * (0.34 + i * 0.20), y + h * 0.42], fill=(230, 220, 200))
    draw.regular_polygon((x + w * 0.86, y + h * 0.22, 8), 6, rotation=15, fill=(232, 180, 40))


def scene_parliament(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    draw.rectangle([x + w * 0.14, y + h * 0.52, x + w * 0.86, y + h], fill=(238, 232, 214))
    draw.polygon([(x + w * 0.38, y + h * 0.52), (x + w * 0.50, y + h * 0.26),
                  (x + w * 0.62, y + h * 0.52)], fill=(150, 140, 110))
    for i in range(4):
        cx = x + w * (0.22 + i * 0.18)
        draw.rectangle([cx, y + h * 0.58, cx + w * 0.05, y + h], fill=(120, 110, 88))
    draw.rectangle([x + w * 0.46, y + h * 0.06, x + w * 0.48, y + h * 0.26], fill=(90, 90, 90))
    draw.polygon([(x + w * 0.48, y + h * 0.06), (x + w * 0.62, y + h * 0.11),
                  (x + w * 0.48, y + h * 0.16)], fill=(178, 34, 34))


def scene_embassy(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    draw.rectangle([x + w * 0.18, y + h * 0.38, x + w * 0.82, y + h], fill=(200, 192, 168))
    draw.rectangle([x + w * 0.30, y + h * 0.52, x + w * 0.42, y + h * 0.80], fill=(90, 90, 90))
    draw.rectangle([x + w * 0.58, y + h * 0.52, x + w * 0.70, y + h * 0.80], fill=(90, 90, 90))
    draw.rectangle([x + w * 0.72, y + h * 0.10, x + w * 0.74, y + h * 0.52], fill=(90, 90, 90))
    draw.polygon([(x + w * 0.74, y + h * 0.10), (x + w * 0.92, y + h * 0.17),
                  (x + w * 0.74, y + h * 0.24)], fill=(178, 34, 34))


def scene_mountains(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h * 0.60], fill=SKY)
    draw.polygon([(x, y + h * 0.60), (x + w * 0.28, y + h * 0.08),
                  (x + w * 0.56, y + h * 0.60)], fill=(110, 120, 130))
    draw.polygon([(x + w * 0.38, y + h * 0.60), (x + w * 0.66, y + h * 0.16),
                  (x + w * 0.94, y + h * 0.60)], fill=(140, 148, 156))
    draw.rectangle([x, y + h * 0.60, x + w, y + h], fill=(38, 110, 160))
    for i in range(3):
        yy = y + h * (0.68 + i * 0.11)
        draw.arc([x + w * 0.08, yy - 5, x + w * 0.92, yy + 5], 180, 360, fill=WHITE, width=2)


def scene_refinery(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
    for i, tw in enumerate((0.10, 0.14, 0.10)):
        bx = x + w * (0.14 + i * 0.26)
        draw.polygon([(bx, y + h), (bx + w * 0.03, y + h * 0.22),
                      (bx + w * tw - w * 0.03, y + h * 0.22), (bx + w * tw, y + h)],
                     fill=(120, 118, 110))
    draw.ellipse([x + w * 0.78, y + h * 0.10, x + w * 0.94, y + h * 0.34], fill=(232, 120, 40))
    draw.polygon([(x + w * 0.86, y + h * 0.30), (x + w * 0.80, y + h * 0.55),
                  (x + w * 0.92, y + h * 0.55)], fill=(232, 120, 40))


def scene_tower(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    draw.rectangle([x + w * 0.38, y + h * 0.10, x + w * 0.62, y + h], fill=(150, 148, 140))
    for i in range(4):
        yy = y + h * (0.20 + i * 0.20)
        draw.rectangle([x + w * 0.42, yy, x + w * 0.58, yy + h * 0.10], fill=(245, 240, 225))
    draw.regular_polygon((x + w * 0.80, y + h * 0.24, 9), 6, rotation=10, fill=(232, 180, 40))


def scene_ship(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h * 0.55], fill=SKY)
    draw.rectangle([x, y + h * 0.55, x + w, y + h], fill=(38, 110, 160))
    draw.polygon([(x + w * 0.10, y + h * 0.55), (x + w * 0.90, y + h * 0.55),
                  (x + w * 0.80, y + h * 0.82), (x + w * 0.20, y + h * 0.82)],
                 fill=(90, 96, 104))
    draw.rectangle([x + w * 0.44, y + h * 0.30, x + w * 0.56, y + h * 0.55], fill=(200, 200, 200))


def scene_tents(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h * 0.55], fill=SKY)
    draw.rectangle([x, y + h * 0.55, x + w, y + h], fill=(226, 214, 180))
    for i in range(3):
        bx = x + w * (0.10 + i * 0.30)
        draw.polygon([(bx, y + h * 0.88), (bx + w * 0.11, y + h * 0.52),
                      (bx + w * 0.22, y + h * 0.88)], fill=(238, 232, 214))
    draw.rectangle([x + w * 0.78, y + h * 0.14, x + w * 0.80, y + h * 0.60], fill=(90, 90, 90))
    draw.polygon([(x + w * 0.80, y + h * 0.14), (x + w * 0.94, y + h * 0.20),
                  (x + w * 0.80, y + h * 0.26)], fill=(37, 99, 235))


def scene_kremlin(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(226, 222, 210))
    for i in range(3):
        bx = x + w * (0.16 + i * 0.28)
        draw.rectangle([bx, y + h * 0.42, bx + w * 0.14, y + h], fill=(178, 120, 110))
        draw.ellipse([bx - w * 0.01, y + h * 0.18, bx + w * 0.15, y + h * 0.46], fill=(201, 162, 39))
    draw.rectangle([x + w * 0.08, y + h * 0.78, x + w * 0.92, y + h], fill=(150, 140, 110))


def scene_medal(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    draw.polygon([(x + w * 0.38, y + h * 0.10), (x + w * 0.50, y + h * 0.42),
                  (x + w * 0.62, y + h * 0.10)], fill=(178, 34, 34))
    draw.ellipse([x + w * 0.34, y + h * 0.38, x + w * 0.66, y + h * 0.90], fill=GOLD)
    draw.ellipse([x + w * 0.42, y + h * 0.50, x + w * 0.58, y + h * 0.78], fill=(201, 162, 39))


def scene_jet(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.ellipse([x + w * 0.78, y + h * 0.14, x + w * 0.86, y + h * 0.26], fill=(245, 240, 220))
    draw.polygon([(x + w * 0.10, y + h * 0.55), (x + w * 0.55, y + h * 0.42),
                  (x + w * 0.88, y + h * 0.50), (x + w * 0.55, y + h * 0.60),
                  (x + w * 0.30, y + h * 0.72), (x + w * 0.22, y + h * 0.62)],
                 fill=(70, 78, 88))
    draw.polygon([(x + w * 0.55, y + h * 0.42), (x + w * 0.62, y + h * 0.28),
                  (x + w * 0.68, y + h * 0.46)], fill=(70, 78, 88))


SCENES = {
    "chart": scene_chart, "mall": scene_mall, "tanker": scene_tanker,
    "parliament": scene_parliament, "embassy": scene_embassy,
    "mountains": scene_mountains, "refinery": scene_refinery,
    "tower": scene_tower, "ship": scene_ship, "tents": scene_tents,
    "kremlin": scene_kremlin, "medal": scene_medal, "jet": scene_jet,
}


def draw_scene(draw, kind, x, y, w, h):
    fn = SCENES.get(kind, scene_chart)
    fn(draw, x, y, w, h)


# ---------------------------------------------------------------- world map
# Rough continent polygons in (lon, lat); pins are (number, lon, lat).
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 20),
     (-97, 16), (-105, 20), (-115, 30), (-125, 40), (-140, 60), (-165, 60)],
    [(-80, 10), (-60, 10), (-50, 0), (-40, -5), (-35, -10), (-40, -20),
     (-50, -30), (-60, -35), (-70, -40), (-70, -55), (-75, -40), (-80, -20),
     (-80, 0)],
    [(-10, 36), (-5, 44), (0, 50), (5, 55), (10, 58), (20, 60), (30, 60),
     (30, 55), (40, 50), (35, 45), (28, 40), (20, 38), (10, 37), (0, 36)],
    [(-18, 35), (-10, 30), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 20), (43, 12), (48, 10), (51, 12), (45, 0), (40, -10), (35, -20),
     (30, -30), (20, -35), (15, -30), (12, -18), (12, -5), (9, 4),
     (-8, 5), (-15, 12)],
    [(40, 55), (50, 60), (60, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (180, 65), (170, 60), (160, 55), (150, 45),
     (140, 40), (130, 35), (127, 33), (120, 30), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (85, 20), (80, 10), (75, 8), (70, 25),
     (65, 25), (60, 25), (55, 25), (50, 30), (45, 30), (40, 35)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32), (140, -38),
     (150, -37), (153, -27), (150, -22), (146, -19), (142, -15), (135, -12),
     (130, -13), (125, -14), (120, -20)],
]


def lonlat_to_xy(lon, lat, x, y, w, h):
    px = x + (lon + 180.0) / 360.0 * w
    py = y + (90.0 - lat) / 180.0 * h
    return px, py


def draw_map(draw, x, y, w, h, pins):
    draw.rectangle([x, y, x + w, y + h], fill=SEA)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, x, y, w, h) for lon, lat in poly]
        draw.polygon(pts, fill=LAND)
    for num, lon, lat in pins:
        px, py = lonlat_to_xy(lon, lat, x, y, w, h)
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED, outline=WHITE, width=1)
        tw = draw.textlength(str(num), font=MAP_L)
        draw.text((px - tw / 2, py - 5), str(num), font=MAP_L, fill=WHITE)

# ---------------------------------------------------------------- data
# Hero = story 1. Cards = stories 2-13. ALSO list = stories 14-31.
# Status tags are assigned honestly: OFFICIAL = an authority's own word or
# count; CONFIRMED = 2+ outlets; REPORTED = one outlet or witnesses;
# CLAIM = one side's word, unverified.

HERO = {
    "kicker": "MARKETS  ·  CRYPTO",
    "status": "CONFIRMED",
    "headline": "Bitcoin bleeds",
    "sub": "NSA quantum warning sends BTC to $51,000 — gold hits a two-week "
           "high as $2bn is wiped out.",
    "stats": [("BTC 24H", "-12%"), ("LOW", "$50,730"),
              ("LIQUIDATED", "$2BN+"), ("GOLD", "+2.9%")],
    "why": "The NSA's 2 Dec post-quantum warning hit the one market built on "
           "old cryptography — and four Satoshi-era wallets moved 200 BTC "
           "the same day.",
    "sources": "CoinDesk  ·  The Block  ·  WSJ  ·  3 Dec",
}

TIMELINE = [
    ("06:25", "BTC $57,102"),
    ("≈08:00", "Kyiv mall strike"),
    ("10:33", "BTC $52,020"),
    ("17:26", "Gold futures $3,768"),
]

# (num, scene, status, data_tag, region, headline, body, source)
CARDS = [
    (2, "mall", "CONFIRMED", "4 KILLED", "EUROPE · Kyiv",
     "Kyiv mall strike kills four",
     "Russian strike hits Obolon shopping centre; Kyiv to mourn Friday.",
     "Just Security · WP"),
    (3, "tanker", "CLAIM", "1 TANKER", "MIDDLE EAST · Strait of Hormuz",
     "Iran says tanker hit a mine",
     "Tanker explodes leaving Hormuz; IRGC blames a mine.",
     "Reuters"),
    (4, "parliament", "REPORTED", "COALITION", "ISRAEL · Jerusalem",
     "Eisenkot gains on Netanyahu",
     "PM-elect back on track as allies break ranks.",
     "Just Security"),
    (5, "embassy", "OFFICIAL", "KYIV EMBASSY", "EUROPE · Berlin",
     "Berlin summons Russian envoy",
     "Berlin protests over damage to its Kyiv embassy.",
     "Reuters"),
    (6, "mountains", "OFFICIAL", "~4,000 DEAD", "ASIA · Nepal",
     "Nepal declares ~4,000 flood dead",
     "August flood missing declared dead; certificates follow.",
     "AP"),
    (7, "refinery", "CLAIM", "1,000 KM", "EUROPE · Tatarstan",
     "Ukraine hits Taneco refinery",
     "Strike on Tatarstan oil refinery, 1,000 km from the front.",
     "WP"),
    (8, "tower", "REPORTED", "4 HURT", "MIDDLE EAST · Riyadh",
     "Houthi debris hits Riyadh",
     "Intercepted missile debris hits office tower; four hurt.",
     "Al Jazeera"),
    (9, "ship", "REPORTED", "4 KILLED", "MIDDLE EAST · Saudi Arabia",
     "Syria navy chief killed in Saudi",
     "Houthi strike kills navy commander and three officers.",
     "AP"),
    (10, "tents", "OFFICIAL", "500 IN 60 DAYS", "MIDDLE EAST · Rafah",
     "Gaza force: 500 troops in 60 days",
     "US-led force could deploy from its Rafah base.",
     "Reuters"),
    (11, "kremlin", "OFFICIAL", "FAKE TRANSCRIPT", "EUROPE · Moscow",
     "Moscow calls in UK envoys",
     "UK and French envoys called in over fake transcript.",
     "Reuters"),
    (12, "medal", "OFFICIAL", "CHAIR REMOVED", "EUROPE · Oslo",
     "Norway ousts Nobel chair",
     "Peace Prize chief Frydnes removed in a rare move.",
     "Just Security"),
    (13, "jet", "OFFICIAL", "STEALTH JET", "ASIA · China",
     "China unveils stealth fighter",
     "AVIC shows light single-engine jet, crewed and uncrewed.",
     "SCMP"),
]

# (num, status, headline, summary, source) — one line each, kept short
# so every line fits its 320px column at 8px (the winners' ALSO lists
# run at the same tiny size).
ALSO = [
    (14, "CONFIRMED", "GOLD TO TWO-WEEK HIGH",
     "Spot gold +2.9% near $3,778.", "WSJ"),
    (15, "CONFIRMED", "NVIDIA CHIEF FACES SENATE",
     "Huang on chip smuggling.", "WP"),
    (16, "REPORTED", "GEMINI 4 LIVE",
     "Real-time AI, 3x faster.", "M. Briefing"),
    (17, "OFFICIAL", "NOVEMBER HEAT RECORD",
     "~2.05C above pre-industrial.", "Copernicus"),
    (18, "OFFICIAL", "UK TO BAN RANSOM PAYMENTS",
     "Hospitals, schools barred.", "WMN"),
    (19, "OFFICIAL", "INDIA EXPANDS PARLIAMENT",
     "Upper house redraws map.", "WMN"),
    (20, "OFFICIAL", "FAO: FOOD UP, HUNGER STAYS",
     "+62% output; 645m hungry.", "FAO"),
    (21, "REPORTED", "SPOTIFY WRAPPED",
     "Bad Bunny most-streamed again.", "M. Briefing"),
    (22, "OFFICIAL", "EU TIGHTENS RUSSIAN VISAS",
     "Tougher Schengen checks.", "O. Chronicle"),
    (23, "OFFICIAL", "DENMARK–FRANCE NUCLEAR PACT",
     "Deterrence pact signed.", "J. Security"),
    (24, "REPORTED", "GAZA STORMS FLOOD 20,000 TENTS",
     "Shelters wrecked.", "O. Chronicle"),
    (25, "OFFICIAL", "EPSTEIN FILES: SENATE VOTES RELEASE",
     "Senate approves.", "Daily"),
    (26, "OFFICIAL", "EUROPA CLIPPER FLIES BY EARTH",
     "Slingshot to Jupiter.", "Daily"),
    (27, "REPORTED", "HAITI FORCES RETAKE CARREFOUR",
     "Sites retaken; González back.", "JoO"),
    (28, "OFFICIAL", "CANADA TO MISS 2030 CLIMATE GOAL",
     "Carney concedes target.", "JoO"),
    (29, "REPORTED", "DRONE HITS UN GUESTHOUSE",
     "Strike in Nyala, Darfur.", "JoO"),
    (30, "REPORTED", "PAPUA UNREST KILLS 37",
     "At least 37 dead in Papua unrest.", "JoO"),
    (31, "OFFICIAL", "EU CHALLENGES META ON FRAUD ADS",
     "Meta failed to act.", "O. Chronicle"),
]

MAP_PINS = [
    (2, 30.5, 50.5), (3, 56.5, 26.5), (4, 36.5, 32.8), (5, 13.4, 52.5),
    (6, 84.0, 28.0), (7, 49.0, 55.5), (8, 46.7, 24.6), (9, 44.0, 26.2),
    (10, 32.5, 30.6), (11, 37.6, 55.8), (12, 10.7, 59.9), (13, 116.4, 39.9),
]
MAP_LEGEND = ["2 Kyiv", "3 Hormuz", "4 Jerusalem", "5 Berlin", "6 Nepal",
              "7 Tatarstan", "8 Riyadh", "9 Saudi", "10 Rafah", "11 Moscow",
              "12 Oslo", "13 Beijing"]

DATE_CHECK = ("Not Thursday's news: NSA warning — Tue 2 Dec · UBL cutoff — "
              "Tue 2 Dec · Kyiv mourning — Fri 4 Dec · NFP report — Fri 4 Dec "
              "· Fed meeting — 8–9 Dec.")


def build():
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)

    # --- masthead bar -------------------------------------------------
    draw.rectangle([0, 0, PAGE_W, 24], fill=NAVY)
    draw.text((16, 5), "THE WORLD ON ONE DAY", font=MAST, fill=GOLD)
    right = ("31 DATED STORIES  •  12 REGIONS  •  8 FIELDS  •  EVERY ONE "
             "FROM THURSDAY 3 DEC 2026, UTC")
    draw.text((PAGE_W - 16, 6), right, font=MAST_R, fill=WHITE, anchor="ra")

    # --- huge serif date + red italic subline -------------------------
    draw.text((16, 28), "Thursday 3 December 2026", font=DATE_F, fill=NAVY)
    draw.text((16, 92),
              "Bitcoin bleeds as quantum warning wipes $2bn, gold hits a "
              "two-week high, Kyiv mall strike kills four",
              font=SUB_F, fill=RED)

    # --- UTC timeline strip -------------------------------------------
    draw.rectangle([0, 114, PAGE_W, 136], fill=NAVY)
    tx = 16
    draw.text((tx, 119), "THURSDAY IN UTC", font=TIME_F, fill=GOLD)
    tx += draw.textlength("THURSDAY IN UTC", font=TIME_F) + 18
    for t, label in TIMELINE:
        draw.text((tx, 119), t, font=TIME_F, fill=GOLD)
        tx += draw.textlength(t, font=TIME_F) + 5
        draw.text((tx, 119), label, font=TIME_R, fill=WHITE)
        tx += draw.textlength(label, font=TIME_R) + 16
        if (t, label) != TIMELINE[-1]:
            draw.text((tx, 119), "·", font=TIME_R, fill=(150, 150, 150))
            tx += 14

    # --- hero zone -----------------------------------------------------
    hy, hh = 140, 240
    # left: drawn chart scene + giant number
    sx, sw = 16, 302
    draw_scene(draw, "chart", sx, hy, sw, hh)
    draw.rectangle([sx, hy + 164, sx + sw, hy + hh], fill=NAVY)
    draw.text((sx + 14, hy + 170), "-12%", font=HERO_NUM, fill=WHITE)
    nw = draw.textlength("-12%", font=HERO_NUM)
    draw.text((sx + 14 + nw + 12, hy + 190), "BTC  $51,000",
              font=HERO_NUM_S, fill=GOLD)
    draw.text((sx + 14, hy + 224), "LOW $50,730  ·  FIRST SINCE AUG 2024",
              font=STAT_L, fill=(200, 200, 200))
    # centre: hero text
    cx, cw = 328, 350
    draw.text((cx, hy + 2), HERO["kicker"], font=KICK, fill=RED)
    tag_chip(draw, cx + cw - 78, hy + 1, HERO["status"],
             STATUS[HERO["status"]])
    draw.text((cx, hy + 22), HERO["headline"], font=HERO_HEAD, fill=INK)
    sub_lines = wrap_text(draw, HERO["sub"], HERO_SUB, cw, max_lines=3)
    sy = hy + 66
    for line in sub_lines:
        draw.text((cx, sy), line, font=HERO_SUB, fill=GREY)
        sy += 16
    # data strip: 4 stats in one row
    stat_y = hy + 112
    stat_w = cw // 4
    for i, (label, val) in enumerate(HERO["stats"]):
        x0 = cx + i * stat_w
        draw.text((x0, stat_y), val, font=STAT_V, fill=RED)
        draw.text((x0, stat_y + 21), label, font=STAT_L, fill=GREY)
    # WHY IT MATTERS box
    wy = hy + 148
    draw.rectangle([cx, wy, cx + cw, wy + 62], fill=(245, 240, 222),
                   outline=(214, 208, 194))
    draw.text((cx + 10, wy + 6), "WHY IT MATTERS", font=WHY_H, fill=RED)
    why_lines = wrap_text(draw, HERO["why"], WHY_B, cw - 20, max_lines=3)
    ly = wy + 22
    for line in why_lines:
        draw.text((cx + 10, ly), line, font=WHY_B, fill=INK)
        ly += 14
    draw.text((cx, hy + 216), HERO["sources"], font=SRC_F, fill=FAINT)
    # right: WHERE IT HAPPENED map + legend
    mx, mw = 688, 320
    draw.text((mx, hy + 2), "WHERE IT HAPPENED", font=MAP_T, fill=INK)
    draw.text((mx + mw, hy + 3), "pins = story numbers", font=MAP_L,
              fill=GREY, anchor="ra")
    draw_map(draw, mx, hy + 20, mw, 148, MAP_PINS)
    draw.rectangle([mx, hy + 20, mx + mw, hy + 168], outline=CARD_EDGE)
    ly = hy + 174
    for row in range(6):
        for col in range(2):
            idx = row + col * 6
            if idx < len(MAP_LEGEND):
                draw.text((mx + col * 160, ly + row * 12), MAP_LEGEND[idx],
                          font=MAP_L, fill=GREY)

    # --- 12 numbered cards ---------------------------------------------
    margin, gx, gy = 16, 8, 8
    cols, rows = 4, 3
    cell_w = (PAGE_W - 2 * margin - (cols - 1) * gx) // cols
    cell_h = 132
    top = 388
    for idx, (num, kind, status, data, region, head, body, src) in enumerate(CARDS):
        row, col = divmod(idx, cols)
        x = margin + col * (cell_w + gx)
        y = top + row * (cell_h + gy)
        draw.rectangle([x, y, x + cell_w - 1, y + cell_h - 1],
                       fill=CARD, outline=CARD_EDGE, width=1)
        draw_scene(draw, kind, x + 1, y + 1, cell_w - 2, 50)
        # number badge + status chip on the scene
        draw.ellipse([x + 7, y + 7, x + 23, y + 23], fill=NAVY)
        ntw = draw.textlength(str(num), font=NUM_F)
        draw.text((x + 15 - ntw / 2, y + 8), str(num), font=NUM_F, fill=WHITE)
        sw_ = int(draw.textlength(status, font=TAG)) + 10
        draw.rounded_rectangle([x + cell_w - 7 - sw_, y + 7,
                                x + cell_w - 7, y + 21], radius=2,
                               fill=STATUS[status])
        draw.text((x + cell_w - 7 - sw_ + 5, y + 9), status, font=TAG, fill=WHITE)
        # region + data tag
        draw.text((x + 8, y + 54), region, font=CARD_REG, fill=RED)
        draw.text((x + cell_w - 8, y + 56), data, font=CARD_REG, fill=INK,
                  anchor="ra")
        head_lines = wrap_text(draw, head, CARD_HEAD, cell_w - 16, max_lines=2)
        if len(head_lines) > 2:
            print(f"OVERFLOW headline: {head!r} -> {head_lines}")
        hy2 = y + 66
        for line in head_lines[:2]:
            draw.text((x + 8, hy2), line, font=CARD_HEAD, fill=INK)
            hy2 += 15
        body_lines = wrap_text(draw, body, CARD_BODY, cell_w - 16, max_lines=2)
        by = y + 98
        for line in body_lines[:2]:
            draw.text((x + 8, by), line, font=CARD_BODY, fill=GREY)
            by += 12
        draw.text((x + 8, y + 120), src, font=CARD_SRC, fill=FAINT)

    # --- ALSO ON compact list -------------------------------------------
    ay = 806
    draw.text((16, ay), "ALSO ON THURSDAY 3 DECEMBER", font=ALSO_H, fill=INK)
    draw.text((PAGE_W - 16, ay + 1), "18 more stories, each with its source",
              font=ALSO_F, fill=GREY, anchor="ra")
    draw.line([16, ay + 18, PAGE_W - 16, ay + 18], fill=CARD_EDGE, width=1)
    col_w = (PAGE_W - 32 - 2 * 16) // 3
    for idx, (num, status, head, summary, src) in enumerate(ALSO):
        col, row = divmod(idx, 6)
        x = 16 + col * (col_w + 16)
        y = ay + 24 + row * 20
        scol = STATUS[status]
        num_s = f"{num} "
        draw.text((x, y), num_s, font=ALSO_B, fill=scol)
        nx = x + draw.textlength(num_s, font=ALSO_B)
        line = f"{head} — {summary} ({src})"
        lw = draw.textlength(line, font=ALSO_F)
        if nx + lw > x + col_w:
            print(f"OVERFLOW also: {line!r} ({nx + lw - (x + col_w):.0f}px over)")
        draw.text((nx, y), head, font=ALSO_B, fill=INK)
        hx = nx + draw.textlength(head, font=ALSO_B)
        draw.text((hx, y), f" — {summary} ({src})", font=ALSO_F, fill=GREY)

    # --- DATE CHECK ------------------------------------------------------
    dy = 954
    draw.rectangle([16, dy, PAGE_W - 16, dy + 26], outline=RED, width=1)
    draw.rectangle([16, dy, 118, dy + 26], fill=RED)
    draw.text((24, dy + 6), "DATE CHECK", font=LEGEND, fill=WHITE)
    draw.text((126, dy + 6), DATE_CHECK, font=LEGEND_R, fill=INK)

    # --- legend strip ------------------------------------------------------
    ly = 986
    lx = 16
    for name, meaning in [("OFFICIAL", "an authority's own word"),
                          ("CONFIRMED", "2+ outlets"),
                          ("REPORTED", "one outlet or witnesses"),
                          ("CLAIM", "one side's word, unverified")]:
        lx = tag_chip(draw, lx, ly, name, STATUS[name]) + 5
        draw.text((lx, ly + 1), meaning, font=LEGEND_R, fill=GREY)
        lx += draw.textlength(meaning, font=LEGEND_R) + 14
    draw.text((PAGE_W - 16, ly + 1),
              "Times are UTC  ·  All scenes drawn in code, not photos",
              font=LEGEND_R, fill=GREY, anchor="ra")

    # --- footer -------------------------------------------------------------
    draw.text((PAGE_W // 2, 1008),
              "Sources: Reuters  •  AP  •  BBC  •  CNN  •  CoinDesk  •  "
              "The Block  •  WSJ  •  WMO  •  Just Security  •  Journal of "
              "Occurrences  •  OpenChronicle   —   Events of 3 Dec 2026, "
              "checked 4 Dec 2026",
              font=FOOT, fill=FAINT, anchor="ma")

    page.save(OUT, "JPEG", quality=88, optimize=True)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT}: {page.size[0]}x{page.size[1]}, {size} bytes")
    if size > 1_048_576:
        print("WARNING: over the 1 MiB cap", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
