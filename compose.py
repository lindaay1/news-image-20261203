#!/usr/bin/env python3
"""Draw the news-image-20261203 broadsheet: one image summing up
Thursday 3 December 2026. Deterministic: no randomness, no network,
no clocks. Writes ./entry.jpg (1024x1024, JPEG) next to this file."""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

W, H = 1024, 1024
PAPER = (253, 252, 248)
NAVY = (15, 36, 64)
RED = (185, 28, 28)
GOLD = (217, 164, 65)
GREEN = (22, 163, 74)
BLUE = (37, 99, 235)
AMBER = (217, 119, 6)
CLAIM_RED = (220, 38, 38)
INK = (30, 30, 30)
GRAY = (96, 96, 96)
LIGHT_LINE = (216, 216, 216)
SEA = (214, 232, 245)
LAND = (232, 220, 200)
LAND_EDGE = (201, 185, 154)
BOX_BG = (245, 241, 232)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B52 = font("DejaVuSerif-Bold.ttf", 52)
F_SERIF_B40 = font("DejaVuSerif-Bold.ttf", 40)
F_SERIF17 = font("DejaVuSerif.ttf", 17)
F_SANS_B20 = font("DejaVuSans-Bold.ttf", 20)
F_SANS_B17 = font("DejaVuSans-Bold.ttf", 17)
F_SANS_B15 = font("DejaVuSans-Bold.ttf", 15)
F_SANS_B13 = font("DejaVuSans-Bold.ttf", 13)
F_SANS_B12 = font("DejaVuSans-Bold.ttf", 12)
F_SANS_B11 = font("DejaVuSans-Bold.ttf", 11)
F_SANS_B10 = font("DejaVuSans-Bold.ttf", 10)
F_SANS_B9 = font("DejaVuSans-Bold.ttf", 9)
F_SANS_B8 = font("DejaVuSans-Bold.ttf", 8)
F_SANS14 = font("DejaVuSans.ttf", 14)
F_SANS12 = font("DejaVuSans.ttf", 12)
F_SANS11 = font("DejaVuSans.ttf", 11)
F_SANS10 = font("DejaVuSans.ttf", 10)
F_SANS9 = font("DejaVuSans.ttf", 9)
F_SANS8 = font("DejaVuSans.ttf", 8)


def wrap(d, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def tag_w(d, text, fnt=F_SANS_B8, pad=5):
    """Width of a tag pill, without drawing anything."""
    return d.textlength(text, font=fnt) + 2 * pad


def tag_pill(d, x, y, text, bg, fnt=F_SANS_B8, h=14, pad=5):
    w = tag_w(d, text, fnt, pad)
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    d.text((x + pad, y + 2), text, font=fnt, fill=(255, 255, 255))
    return w


STATUS_COLORS = {
    "CONFIRMED": GREEN,
    "OFFICIAL": BLUE,
    "REPORTED": AMBER,
    "CLAIM": CLAIM_RED,
}


def draw_scene(d, n, x, y, w, h):
    """Small flat drawn scene for card n, inside (x, y, w, h)."""
    bg = {
        2: (233, 228, 216), 3: (220, 233, 242), 4: (239, 234, 217),
        5: (232, 228, 218), 6: (227, 235, 240), 7: (239, 230, 218),
        8: (232, 228, 220), 9: (220, 233, 242), 10: (239, 234, 217),
        11: (237, 235, 228), 12: (240, 232, 216), 13: (228, 233, 239),
    }[n]
    d.rectangle([x, y, x + w, y + h], fill=bg)
    if n == 2:  # shopping mall, Kyiv
        d.rectangle([x + 55, y + 12, x + 175, y + h], fill=(107, 114, 128))
        d.rectangle([x + 55, y + 8, x + 175, y + 13], fill=RED)
        for i in range(5):
            d.rectangle([x + 65 + i * 22, y + 17, x + 79 + i * 22, y + 25],
                        fill=(240, 240, 235))
        d.polygon([(x + 195, y + 6), (x + 201, y + 16), (x + 207, y + 6),
                   (x + 203, y + 16), (x + 209, y + 16), (x + 201, y + 26),
                   (x + 193, y + 16), (x + 199, y + 16)],
                  fill=(249, 115, 22))
    elif n == 3:  # tanker, Hormuz
        d.rectangle([x, y + 22, x + w, y + h], fill=(127, 179, 213))
        d.rectangle([x + 45, y + 12, x + 175, y + 24], fill=(51, 65, 85))
        for i, c in enumerate([(220, 38, 38), (37, 99, 235), (217, 119, 6)]):
            d.rectangle([x + 60 + i * 32, y + 4, x + 88 + i * 32, y + 12],
                        fill=c)
        d.polygon([(x + 195, y + 2), (x + 199, y + 9), (x + 206, y + 9),
                   (x + 201, y + 14), (x + 203, y + 21), (x + 195, y + 16),
                   (x + 187, y + 21), (x + 189, y + 14), (x + 184, y + 9),
                   (x + 191, y + 9)], fill=(249, 115, 22))
    elif n == 4:  # parliament columns, Jerusalem
        d.rectangle([x + 60, y + 8, x + 170, y + 12], fill=(120, 113, 96))
        for i in range(4):
            d.rectangle([x + 68 + i * 26, y + 12, x + 76 + i * 26, y + h],
                        fill=(160, 152, 132))
        d.pieslice([x + 95, y - 6, x + 135, y + 16], 180, 360, fill=(120, 113, 96))
    elif n == 5:  # embassy, Berlin
        d.rectangle([x + 55, y + 12, x + 165, y + h], fill=(148, 140, 122))
        d.rectangle([x + 55, y + 8, x + 165, y + 12], fill=(90, 84, 70))
        d.line([x + 185, y + 4, x + 185, y + h], fill=(60, 60, 60), width=2)
        d.polygon([(x + 185, y + 4), (x + 205, y + 8), (x + 185, y + 12)],
                  fill=(220, 38, 38))
    elif n == 6:  # mountains, Nepal
        d.polygon([(x + 30, y + h), (x + 85, y + 4), (x + 140, y + h)],
                  fill=(120, 130, 140))
        d.polygon([(x + 105, y + h), (x + 165, y + 8), (x + 215, y + h)],
                  fill=(90, 100, 112))
        d.polygon([(x + 76, y + 12), (x + 85, y + 4), (x + 94, y + 12),
                   (x + 85, y + 16)], fill=(255, 255, 255))
        d.rectangle([x, y + 27, x + w, y + h], fill=(127, 179, 213))
    elif n == 7:  # refinery, Tatarstan
        for i in range(3):
            d.rectangle([x + 55 + i * 40, y + 10, x + 75 + i * 40, y + h],
                        fill=(110, 110, 110))
            d.rectangle([x + 55 + i * 40, y + 6, x + 75 + i * 40, y + 10],
                        fill=(70, 70, 70))
        d.polygon([(x + 195, y + 6), (x + 201, y + 16), (x + 207, y + 6),
                   (x + 203, y + 16), (x + 209, y + 16), (x + 201, y + 26),
                   (x + 193, y + 16), (x + 199, y + 16)],
                  fill=(249, 115, 22))
    elif n == 8:  # tower and debris, Riyadh
        d.rectangle([x + 100, y + 4, x + 130, y + h], fill=(107, 114, 128))
        for i in range(3):
            d.rectangle([x + 106, y + 9 + i * 7, x + 124, y + 13 + i * 7],
                        fill=(220, 220, 210))
        for cx, cy in [(150, 12), (160, 20), (145, 26), (170, 28)]:
            d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(60, 60, 60))
    elif n == 9:  # navy ship, Saudi
        d.rectangle([x, y + 22, x + w, y + h], fill=(127, 179, 213))
        d.polygon([(x + 50, y + 22), (x + 180, y + 22), (x + 165, y + h - 2),
                   (x + 65, y + h - 2)], fill=(51, 65, 85))
        d.line([x + 115, y + 4, x + 115, y + 22], fill=(60, 60, 60), width=2)
        d.polygon([(x + 115, y + 4), (x + 135, y + 8), (x + 115, y + 12)],
                  fill=(37, 99, 235))
    elif n == 10:  # tents, Rafah
        for i in range(3):
            bx = x + 45 + i * 55
            d.polygon([(bx, y + h), (bx + 25, y + 8), (bx + 50, y + h)],
                      fill=(194, 164, 120))
            d.line([bx + 25, y + 8, bx + 25, y + 2], fill=(90, 70, 50), width=2)
    elif n == 11:  # building and envelope, Moscow
        d.rectangle([x + 50, y + 10, x + 140, y + h], fill=(148, 140, 122))
        d.rectangle([x + 155, y + 12, x + 205, y + 28], fill=(255, 255, 255),
                    outline=(120, 120, 120))
        d.line([x + 155, y + 12, x + 180, y + 20, x + 205, y + 12],
               fill=(120, 120, 120), width=1)
    elif n == 12:  # medal, Oslo
        d.polygon([(x + 100, y + 2), (x + 108, y + 12), (x + 100, y + 22),
                   (x + 92, y + 12)], fill=(220, 38, 38))
        d.ellipse([x + 105, y + 10, x + 135, y + h - 2], fill=(201, 162, 39),
                  outline=(150, 110, 20))
        d.ellipse([x + 113, y + 16, x + 127, y + 26], fill=(240, 232, 216))
    elif n == 13:  # stealth jet, China
        d.line([x, y + 26, x + w, y + 26], fill=(180, 190, 200), width=1)
        d.polygon([(x + 70, y + 18), (x + 180, y + 14), (x + 200, y + 18),
                   (x + 180, y + 22), (x + 70, y + 22)], fill=(51, 65, 85))
        d.polygon([(x + 120, y + 18), (x + 140, y + 8), (x + 150, y + 18)],
                  fill=(51, 65, 85))


CARDS = [
    (2, "EUROPE · Kyiv", "4 KILLED", "Kyiv mall strike kills four",
     "Russian strike hits Obolon shopping centre; Kyiv to mourn Friday.",
     "WP", "CONFIRMED"),
    (3, "MIDDLE EAST · Hormuz", "1 TANKER", "Iran says tanker hit mine",
     "Tanker explodes leaving Hormuz; IRGC blames a mine.",
     "Reuters", "CLAIM"),
    (4, "ISRAEL · Jerusalem", "COALITION", "Eisenkot gains on Netanyahu",
     "PM-elect back on track as allies break ranks.",
     "Just Security", "REPORTED"),
    (5, "EUROPE · Berlin", "KYIV EMBASSY", "Berlin summons Russian envoy",
     "Berlin protests over damage to its Kyiv embassy.",
     "Reuters", "OFFICIAL"),
    (6, "ASIA · Nepal", "~4,000 DEAD", "Nepal declares ~4,000 flood dead",
     "August flood missing declared dead; certificates follow.",
     "AP", "OFFICIAL"),
    (7, "EUROPE · Tatarstan", "1,000 KM", "Ukraine hits Taneco refinery",
     "Strike on Tatarstan oil refinery, 1,000 km from the front.",
     "WP", "CLAIM"),
    (8, "MIDDLE EAST · Riyadh", "4 HURT", "Houthi debris hits Riyadh",
     "Intercepted missile debris hits office tower; four hurt.",
     "Al Jazeera", "REPORTED"),
    (9, "MIDDLE EAST · Saudi Arabia", "4 KILLED", "Syria navy chief killed in Saudi",
     "Houthi strike kills navy commander and three officers.",
     "AP", "REPORTED"),
    (10, "MIDDLE EAST · Rafah", "500 IN 60 DAYS", "Gaza force: 500 troops in 60 days",
     "US-led force could deploy from its Rafah base.",
     "Reuters", "OFFICIAL"),
    (11, "EUROPE · Moscow", "FAKE TRANSCRIPT", "Moscow calls in UK envoys",
     "UK and French envoys called in over fake transcript.",
     "Reuters", "OFFICIAL"),
    (12, "EUROPE · Oslo", "CHAIR REMOVED", "Norway ousts Nobel chair",
     "Peace Prize chief Frydnes removed in a rare move.",
     "Just Security", "OFFICIAL"),
    (13, "ASIA · China", "STEALTH JET", "China unveils stealth fighter",
     "AVIC shows light single-engine jet, crewed and uncrewed.",
     "SCMP", "OFFICIAL"),
]

ALSO = [
    (14, "GOLD TO TWO-WEEK HIGH", "Spot gold +2.9% near $3,778", "WSJ"),
    (15, "NVIDIA CHIEF FACES SENATE", "Huang on chip smuggling", "WP"),
    (16, "GEMINI 4 LIVE", "Real-time AI 3x faster", "M. Briefing"),
    (17, "NOVEMBER HEAT RECORD", "~2.05C above pre-industrial", "Copernicus"),
    (18, "UK TO BAN RANSOM PAYMENTS", "Hospitals, schools barred", "WMN"),
    (19, "INDIA EXPANDS PARLIAMENT", "Upper house redraws map", "WMN"),
    (20, "FAO: FOOD UP, HUNGER STAYS", "+62% output; 645m still hungry", "FAO"),
    (21, "SPOTIFY WRAPPED", "Bad Bunny most-streamed again", "M. Briefing"),
    (22, "EU TIGHTENS RUSSIAN VISAS", "Tougher Schengen checks", "O. Chronicle"),
    (23, "DENMARK-FRANCE NUCLEAR PACT", "Deterrence pact signed", "J. Security"),
    (24, "GAZA STORMS FLOOD 20,000 TENTS", "Shelters wrecked", "O. Chronicle"),
    (25, "EPSTEIN FILES: SENATE VOTES RELEASE", "Senate approves", "Daily"),
    (26, "EUROPA CLIPPER FLIES BY EARTH", "Slingshot to Jupiter", "Daily"),
    (27, "HAITI FORCES RETAKE CARREFOUR", "Sites retaken; Gonzalez back", "JoO"),
    (28, "CANADA TO MISS 2030 CLIMATE GOAL", "Carney concedes target", "JoO"),
    (29, "DRONE HITS UN GUESTHOUSE", "Strike in Nyala, Darfur", "JoO"),
    (30, "PAPUA UNREST KILLS 37", "At least 37 dead in Papua unrest", "JoO"),
    (31, "EU CHALLENGES META ON FRAUD ADS", "Meta failed to act", "O. Chronicle"),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead bar ---
    d.rectangle([0, 0, W, 28], fill=NAVY)
    d.text((16, 6), "THE WORLD ON ONE DAY", font=F_SANS_B15, fill=GOLD)
    right = "31 DATED STORIES  •  12 REGIONS  •  8 FIELDS  •  EVERY ONE FROM THURSDAY 3 DEC 2026, UTC"
    d.text((1008 - d.textlength(right, font=F_SANS_B11), 8), right,
           font=F_SANS_B11, fill=(255, 255, 255))

    # --- big date ---
    d.text((16, 34), "Thursday 3 December 2026", font=F_SERIF_B52, fill=NAVY)

    # --- red subline, sheared for an italic lean (no italic serif on disk) ---
    sub = Image.new("RGBA", (1000, 30), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sub)
    sd.text((0, 0),
            "Bitcoin bleeds as quantum warning wipes $2bn, gold hits a two-week high, Kyiv mall strike kills four",
            font=F_SERIF17, fill=RED + (255,))
    sub = sub.transform((1000, 30), Image.AFFINE, (1, 0.18, 0, 0, 1, 0),
                        resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0))
    img.paste(sub, (16, 92), sub)

    # --- UTC timeline strip ---
    d.rectangle([0, 124, W, 146], fill=NAVY)
    d.text((16, 129), "THURSDAY IN UTC", font=F_SANS_B11, fill=GOLD)
    for x, item in [(150, "06:25   BTC $57,102"),
                    (385, "≈08:00   Kyiv mall strike"),
                    (615, "10:33   BTC $52,020"),
                    (835, "17:26   Gold futures $3,768")]:
        d.text((x, 129), item, font=F_SANS12, fill=(255, 255, 255))

    # --- hero, left: candlestick chart panel ---
    d.rectangle([16, 152, 185, 260], fill=NAVY)
    plot_x0, plot_y0, plot_w, plot_h = 26, 160, 149, 92
    candles = [
        (0.18, 0.32, 0.12, 0.38, (220, 38, 38)),
        (0.30, 0.45, 0.24, 0.50, (220, 38, 38)),
        (0.42, 0.34, 0.36, 0.48, (22, 163, 74)),
        (0.50, 0.62, 0.44, 0.68, (220, 38, 38)),
        (0.60, 0.52, 0.54, 0.66, (22, 163, 74)),
        (0.68, 0.80, 0.62, 0.86, (220, 38, 38)),
        (0.78, 0.90, 0.72, 0.95, (220, 38, 38)),
    ]
    for i, (bt, bb, wt, wb, col) in enumerate(candles):
        cx = plot_x0 + 4 + i * 21
        d.line([cx + 6, plot_y0 + min(wt, wb) * plot_h,
                cx + 6, plot_y0 + max(wt, wb) * plot_h],
               fill=(200, 200, 200), width=1)
        d.rectangle([cx, plot_y0 + min(bt, bb) * plot_h,
                     cx + 12, plot_y0 + max(bt, bb) * plot_h],
                    fill=col)
    d.line([(plot_x0, plot_y0 + 0.14 * plot_h),
            (plot_x0 + plot_w, plot_y0 + 0.88 * plot_h)],
           fill=GOLD, width=2)

    # --- hero, left: tags, headline, subline ---
    d.text((195, 154), "MARKETS · CRYPTO", font=F_SANS_B11, fill=RED)
    tw = tag_w(d, "CONFIRMED")  # measured only, draws nothing
    tag_pill(d, 512 - tw, 152, "CONFIRMED", GREEN)
    d.text((195, 170), "Bitcoin bleeds", font=F_SERIF_B40, fill=NAVY)
    sub_lines = wrap(d, "NSA quantum warning sends BTC to $51,000 — gold hits a "
                        "two-week high as $2bn is wiped out.", F_SANS14, 317)
    yy = 216
    for line in sub_lines:
        d.text((195, yy), line, font=F_SANS14, fill=INK)
        yy += 18

    # --- hero, left: giant figure and price ---
    d.text((16, 268), "-12%", font=font("DejaVuSans-Bold.ttf", 54), fill=RED)
    d.text((172, 292), "BTC", font=F_SANS_B20, fill=NAVY)
    d.text((224, 292), "$51,000", font=F_SANS_B20, fill=RED)
    d.text((16, 326), "LOW $50,730  ·  FIRST SINCE AUG 2024",
           font=F_SANS_B11, fill=NAVY)

    # --- hero, left: data strip ---
    d.line([(16, 344), (512, 344)], fill=LIGHT_LINE, width=1)
    for x, val, lab, col in [(16, "-12%", "BTC 24H", RED),
                             (140, "$50,730", "LOW", NAVY),
                             (264, "$2BN+", "LIQUIDATED", NAVY),
                             (388, "+2.9%", "GOLD", RED)]:
        d.text((x, 350), val, font=F_SANS_B17, fill=col)
        d.text((x, 370), lab, font=F_SANS9, fill=GRAY)

    # --- hero, left: WHY IT MATTERS ---
    d.rectangle([16, 384, 512, 438], fill=BOX_BG)
    d.rectangle([16, 384, 20, 438], fill=RED)
    d.text((28, 388), "WHY IT MATTERS", font=F_SANS_B11, fill=RED)
    why = wrap(d, "The NSA's 2 Dec post-quantum warning hit the one market "
                  "built on old cryptography — and four Satoshi-era wallets "
                  "moved 200 BTC the same day.", F_SANS11, 470)
    yy = 404
    for line in why:
        d.text((28, yy), line, font=F_SANS11, fill=INK)
        yy += 14
    d.text((16, 442), "CoinDesk · The Block · WSJ · 3 Dec", font=F_SANS10, fill=GRAY)

    # --- hero, right: world map ---
    d.text((524, 154), "WHERE IT HAPPENED", font=F_SANS_B13, fill=NAVY)
    note = "pins = story numbers"
    d.text((1008 - d.textlength(note, font=F_SANS10), 156), note,
           font=F_SANS10, fill=GRAY)
    d.rectangle([524, 172, 1008, 312], fill=SEA)
    d.polygon([(560, 190), (640, 182), (652, 215), (612, 242), (566, 228)],
              fill=LAND, outline=LAND_EDGE)
    d.polygon([(600, 252), (640, 246), (652, 286), (616, 302), (596, 276)],
              fill=LAND, outline=LAND_EDGE)
    d.polygon([(700, 182), (762, 176), (782, 222), (752, 282), (716, 272),
               (696, 222)], fill=LAND, outline=LAND_EDGE)
    d.polygon([(792, 176), (950, 170), (972, 212), (922, 242), (852, 236),
               (802, 216)], fill=LAND, outline=LAND_EDGE)
    d.polygon([(882, 266), (942, 260), (952, 286), (902, 296)],
              fill=LAND, outline=LAND_EDGE)
    pins = [(730, 192, "2"), (818, 232, "3"), (758, 222, "4"),
            (720, 182, "5"), (862, 218, "6"), (795, 178, "7"),
            (795, 240, "8"), (825, 252, "9"), (742, 238, "10"),
            (776, 170, "11"), (706, 166, "12"), (920, 195, "13")]
    for px, py, num in pins:
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255))
        d.text((px, py), num, font=F_SANS_B8, fill=(255, 255, 255),
               anchor="mm")
    places = [("2", "Kyiv"), ("3", "Hormuz"), ("4", "Jerusalem"),
              ("5", "Berlin"), ("6", "Nepal"), ("7", "Tatarstan"),
              ("8", "Riyadh"), ("9", "Saudi"), ("10", "Rafah"),
              ("11", "Moscow"), ("12", "Oslo"), ("13", "Beijing")]
    for i, (num, name) in enumerate(places):
        col_x = 524 if i < 6 else 776
        row_y = 320 + (i % 6) * 21
        d.text((col_x, row_y), num, font=F_SANS_B12, fill=RED)
        d.text((col_x + 24, row_y), name, font=F_SANS12, fill=NAVY)

    # --- 12 story cards, 3 rows of 4 ---
    card_w, card_h, gap = 242, 112, 8
    for idx, (num, region, data_tag, head, body, source, status) in enumerate(CARDS):
        row, col = divmod(idx, 4)
        x = 16 + col * (card_w + gap)
        y = 460 + row * (card_h + 5)
        d.rectangle([x, y, x + card_w, y + card_h], outline=LIGHT_LINE, width=1)
        draw_scene(d, num, x + 1, y + 1, card_w - 2, 32)
        d.ellipse([x + 2, y + 2, x + 20, y + 20], fill=NAVY)
        d.text((x + 11, y + 11), str(num), font=F_SANS_B10,
               fill=(255, 255, 255), anchor="mm")
        tw = tag_w(d, status)
        tag_pill(d, x + card_w - 5 - tw, y + 4, status, STATUS_COLORS[status])
        d.text((x + 6, y + 38), region, font=F_SANS_B10, fill=RED)
        dt_w = d.textlength(data_tag, font=F_SANS_B10)
        d.text((x + card_w - 6 - dt_w, y + 38), data_tag, font=F_SANS_B10,
               fill=NAVY)
        head_lines = wrap(d, head, F_SANS_B12, card_w - 12)[:2]
        yy = y + 52
        for line in head_lines:
            d.text((x + 6, yy), line, font=F_SANS_B12, fill=NAVY)
            yy += 13
        body_lines = wrap(d, body, F_SANS10, card_w - 12)[:2]
        yy += 2
        for line in body_lines:
            d.text((x + 6, yy), line, font=F_SANS10, fill=INK)
            yy += 12
        d.text((x + 6, yy + 1), source, font=F_SANS8, fill=GRAY)

    # --- ALSO ON THURSDAY 3 DECEMBER ---
    d.text((16, 812), "ALSO ON THURSDAY 3 DECEMBER", font=F_SANS_B13, fill=NAVY)
    note2 = "18 more stories, each with its source."
    d.text((1008 - d.textlength(note2, font=F_SANS10), 814), note2,
           font=F_SANS10, fill=GRAY)
    d.line([(16, 830), (1008, 830)], fill=LIGHT_LINE, width=1)
    f_also_b = font("DejaVuSans-Bold.ttf", 8)
    f_also = font("DejaVuSans.ttf", 8)
    for i, (num, head, detail, src) in enumerate(ALSO):
        col_x = 16 + (i // 6) * 328
        row_y = 836 + (i % 6) * 14
        # Trim the detail word by word until the whole line fits its column.
        words = detail.split()
        while words:
            parts = [(str(num) + " ", f_also_b, RED),
                     (head + " — ", f_also_b, NAVY),
                     (" ".join(words) + " ", f_also, INK),
                     ("(" + src + ")", f_also, GRAY)]
            total = sum(d.textlength(t, font=f) for t, f, _ in parts)
            if total <= 318:
                break
            words = words[:-1]
        cx = col_x
        for t, f, col in parts:
            d.text((cx, row_y), t, font=f, fill=col)
            cx += d.textlength(t, font=f)

    # --- DATE CHECK ---
    d.rectangle([16, 918, 1008, 950], outline=RED, width=2)
    d.rectangle([16, 918, 132, 950], fill=RED)
    d.text((24, 928), "DATE CHECK", font=F_SANS_B11, fill=(255, 255, 255))
    d.text((142, 928),
           "Not Thursday's news: NSA warning — Tue 2 Dec; UBL cutoff — Tue 2 Dec; "
           "Kyiv mourning — Fri 4 Dec; NFP report — Fri 4 Dec; Fed meeting — 8-9 Dec.",
           font=F_SANS11, fill=NAVY)

    # --- legend strip ---
    lx = 16
    for text, defi in [("OFFICIAL", "an authority's own word"),
                       ("CONFIRMED", "2+ outlets"),
                       ("REPORTED", "one outlet or witnesses"),
                       ("CLAIM", "one side's word, unverified")]:
        w = tag_pill(d, lx, 958, text, STATUS_COLORS[text])
        lx += w + 4
        d.text((lx, 960), defi, font=F_SANS9, fill=INK)
        lx += d.textlength(defi, font=F_SANS9) + 14
    right_leg = "Times are UTC  ·  All scenes drawn in code, not photos."
    d.text((1008 - d.textlength(right_leg, font=F_SANS9), 960), right_leg,
           font=F_SANS9, fill=GRAY)

    # --- footer ---
    foot = ("Sources: Reuters · AP · BBC · CNN · CoinDesk · The Block · WSJ · WMO · "
            "Just Security · Journal of Occurrences · OpenChronicle — "
            "Events of 3 Dec 2026, checked 4 Dec 2026.")
    d.text(((W - d.textlength(foot, font=F_SANS9)) / 2, 978), foot,
           font=F_SANS9, fill=GRAY)

    out = os.path.join(HERE, "entry.jpg")
    img.save(out, "JPEG", quality=92)
    data = open(out, "rb").read()
    print("entry.jpg %dx%d, %d bytes, sha256 %s"
          % (W, H, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main()
