# draw_page.py — draws the round-12 front page for news-image-20261127.
# Fresh code, written for this round only. Deterministic: no random, no
# timestamps, no network. Run: python3 draw_page.py  ->  entry.jpg
# Sources for every fact are listed in README.md; the 52 stories are the
# fixed set for Friday 27 November 2026, re-verified against live reporting
# on 28 Nov 2026 (Ebola deaths corrected to 5,904).

import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "entry.jpg"

PAPER = (247, 242, 230)
INK = (28, 28, 26)
NAVY = (22, 38, 78)
NAVY_DK = (16, 28, 58)
RED = (168, 30, 34)
RED_LT = (188, 52, 48)
GOLD = (214, 164, 65)
GREEN = (30, 107, 52)
TEAL = (15, 118, 110)
GREY = (107, 101, 88)
GREY_LT = (214, 208, 194)
BLUE = (47, 78, 161)
PURPLE = (110, 74, 140)
OCHRE = (178, 118, 26)
BROWN = (140, 96, 60)
SKY = (196, 214, 228)
SKY_DK = (150, 178, 205)

F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(d, text, fnt, max_w):
    """Wrap text to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_lines(d, text, fnt, max_w, max_lines, min_size, path):
    """Wrap headline; shrink font until it fits max_lines and the last
    line is not a lone short word."""
    size = fnt.size
    while size >= min_size:
        f = font(path, size)
        lines = wrap(d, text, f, max_w)
        last = lines[-1] if lines else ""
        orphan = len(lines) > 1 and len(last.split()) == 1 and len(last) <= 4
        if len(lines) <= max_lines and not orphan:
            return f, lines
        size -= 1
    f = font(path, min_size)
    return f, wrap(d, text, f, max_w)


# ---------------------------------------------------------------- data
KICKER = ("Storm cuts power to nearly a million Americans  \u00b7  "
          "Drone attack kills two Italians in Kuwait  \u00b7  "
          "EU summit ends with no budget deal")

STATS = [
    ("2", "Italians killed in Kuwait"),
    ("$97.71", "Brent intraday high"),
    ("EUR 45bn", "Ukraine loan, 24 states"),
    ("980,000", "Homes without power, peak"),
    ("12,021", "Ebola cases in DR Congo"),
    ("77,000", "UK net migration, 29-yr low"),
]

# (label, count, colour) — counts sum to 52.
REGIONS = [
    ("EUROPE", 16, BLUE), ("S ASIA", 8, PURPLE), ("E ASIA", 7, TEAL),
    ("MIDEAST", 7, RED), ("AFRICA", 5, OCHRE), ("SE ASIA", 3, BROWN),
    ("N AMER", 2, (46, 110, 96)), ("GLOBAL", 2, GREY),
    ("LATAM", 1, (160, 90, 60)), ("OCEANIA", 1, (70, 130, 80)),
]

TIMELINE = [
    ("00:00", "Storm peak ~980k out"),
    ("01:00", "NZ hung House"),
    ("02:00", "EU summit, no deal"),
    ("07:45", "Brent $97.71"),
    ("11:00", "Kuwait kills 2"),
    ("16:00", "Russia 155 drones"),
    ("18:50", "Chess 1.5-1.5"),
]

# (number, place, region, topic, headline, body, tag, source, region_key)
PICTURED = [
    (1, "KUWAIT", "MIDEAST", "DRONE WAR",
     "Drone strike kills two Italians in Kuwait",
     "Rheinmetall Italia technicians hit at an air-defence site; "
     "Italy blames Iran, Tehran denies it.",
     "CONFIRMED", "Reuters, CNN", "MIDEAST"),
    (2, "STRAIT OF HORMUZ", "MIDEAST", "OIL",
     "Mines hit two tankers; Brent nears $97",
     "Ships catch fire off Oman; Brent climbed to $97.71, its highest "
     "since 9 November.",
     "CONFIRMED", "Reuters", "MIDEAST"),
    (3, "BRUSSELS", "EUROPE", "EU SUMMIT",
     "EU summit ends with no budget deal",
     "24 states back a EUR 45bn Ukraine loan for 2027, but the 2028-34 "
     "budget talks fail. Dec retry.",
     "OFFICIAL", "Costa, von der Leyen", "EUROPE"),
    (4, "NEW YORK", "N AMER", "WEATHER",
     "Storm cuts power to nearly 1m for Thanksgiving",
     "Macy's 100th parade postponed, a first; 2,400+ flights delayed.",
     "CONFIRMED", "PowerOutage.us, NPR", "N AMER"),
    (5, "MAR-A-LAGO", "N AMER", "TRUMP",
     "Trump welcomes Putin to G20 in Miami",
     "Trump says Putin \u201cwould like to make a deal\u201d to end the war.",
     "CONFIRMED", "Kyiv Post", "N AMER"),
    (6, "GAZA", "MIDEAST", "CEASEFIRE",
     "Israel kills senior Hamas official in Gaza",
     "Khaled Abu Nada dies in Deir al-Balah, third such killing since Tue.",
     "CONFIRMED", "AP, Dawn", "MIDEAST"),
    (7, "E. CONGO", "AFRICA", "HEALTH",
     "Ebola outbreak passes 12,000 cases",
     "12,021 cases, 5,904 dead; fighting forces responders out.",
     "OFFICIAL", "DRC health ministry", "AFRICA"),
    (8, "KYIV", "EUROPE", "UKRAINE WAR",
     "Russia fires 155 drones overnight",
     "110 downed; hits at 27 sites; Estonia scrambles jets.",
     "OFFICIAL", "Ukraine Air Force", "EUROPE"),
    (9, "WELLINGTON", "OCEANIA", "ELECTION",
     "NZ final count leaves hung House",
     "Coalition holds 65 of 130, one short; Opportunity (7) now decides.",
     "OFFICIAL", "Electoral Commission", "OCEANIA"),
    (10, "LONDON", "EUROPE", "MIGRATION",
     "UK net migration falls to 77,000",
     "Lowest since 1997 outside Covid; 661,000 out in year to June.",
     "OFFICIAL", "ONS", "EUROPE"),
    (11, "SEOUL", "E ASIA", "ECONOMY",
     "Bank of Korea lifts rate to 3.25%",
     "Third hike since July, 5-2 vote; 2027 growth up to 4.1% on chips.",
     "OFFICIAL", "Bank of Korea", "E ASIA"),
    (12, "GENEVA", "EUROPE", "CHESS",
     "Chess title match still level at 1.5-1.5",
     "Game 3 ends in a 60-move draw; Gukesh holds Sindarov with Black.",
     "CONFIRMED", "Chess.com", "EUROPE"),
    (13, "JAZAN", "MIDEAST", "ENERGY",
     "Houthi strike hits Saudi Aramco refinery",
     "One Nepali worker killed, several hurt; part of refinery halted.",
     "CONFIRMED", "Saudi Energy Ministry", "MIDEAST"),
]

MORE = [
    (14, "Karachi: Building toll now 8; 13 missing"),
    (15, "Bangkok: Fire at Bangchak refinery; units shut"),
    (16, "Paris: Depardieu to face trial over 2018 case"),
    (17, "Nairobi: Court halts US-backed Ebola facility"),
    (18, "Yangon: Myanmar rejects parts of ICJ ruling"),
    (19, "Taiz: Strike blamed on Saudis kills 11"),
    (20, "Quetta: Convoy attack kills 7 soldiers"),
    (21, "Helsinki: Finland extends border act to 2028"),
    (22, "Minsk: Russia, Ukraine swap bodies of fallen"),
    (23, "Cairo: AFP hit by cyberattack; site offline"),
    (24, "Kathmandu: Nepal to declare 4,000 flood dead"),
    (25, "Dhaka: Tear gas fired at garment protests"),
    (26, "Buenos Aires: Argentina bans money printing"),
    (27, "Jakarta: Candy factory fire toll rises to 26"),
    (28, "Berlin: SAP weighs cutting 10,000 jobs"),
    (29, "Shanghai: Nvidia chips at Huang-linked site"),
    (30, "New Delhi: India warns Pakistan drama off Netflix"),
    (31, "Kyiv: Zelenskyy warns on Black Sea exports"),
    (32, "Markets: Gold steadies near $3,565"),
    (33, "Geneva: UN: hunger to worsen in 16 areas"),
    (34, "Warsaw: Poland to sign Palantir defence deal"),
    (35, "Kyiv: Russia has lost 1.6m troops, Kyiv claims"),
    (36, "New Delhi: Modi to revive women's quota bill"),
    (37, "Taipei: Taiwan, EU eye closer defence ties"),
    (38, "Berlin: India, Germany hold partnership talks"),
    (39, "Islamabad: PTI condemns bid to detain Rehman"),
    (40, "Tokyo: Japan eyes JPY 35bn defence over 5 years"),
    (41, "Cairo: Tanker fire kills 31; driver detained"),
    (42, "Kuwait: Kuwait summons Iran envoy over attacks"),
    (43, "Tallinn: Estonia scrambles NATO jets"),
    (44, "New Delhi: Building collapse kills 2; 8 rescued"),
    (45, "Seoul: Samsung pays KRW 30tn dividend"),
    (46, "Riyadh: Houthis claimed Ras Tanura strikes"),
    (47, "Brussels: Costa gets 3 weeks for budget deal"),
    (48, "Beijing: Trump plays down China-Iran intel row"),
    (49, "Budapest: 3 states sit out Ukraine loan"),
    (50, "London: UK condemns Kuwait drone strike"),
    (51, "Kinshasa: WHO unveils $1.58bn Ebola plan"),
    (52, "Seoul: Finance chiefs hold fire after hike"),
]

DATE_CHECK = ("Every story was first reported on Friday 27 November 2026; "
              "events shown happened Thu 26\u2013Fri 27 Nov. Older context "
              "flagged: NZ election was 7 Nov (final count Fri); UK migration "
              "covers the year to Jun 2026; Ebola totals are cumulative; "
              "Cairo tanker fire and Karachi building collapse were Wed 25 Nov.")
HOW_SURE = ("OFFICIAL = said by a government, court or agency  \u00b7  "
            "CONFIRMED = carried by two or more outlets  \u00b7  "
            "CLAIM = one side's account, not verified")
SOURCES = ("Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 Dawn \u00b7 "
           "Kyiv Post \u00b7 NPR \u00b7 ONS \u00b7 Bank of Korea \u00b7 NZ "
           "Electoral Commission \u00b7 Ukraine Air Force \u00b7 Saudi Energy "
           "Ministry \u00b7 PowerOutage.us. Pictures and map drawn in code.")

# ---------------------------------------------------------------- helpers
REGION_COLOUR = {name: col for name, _n, col in REGIONS}


def rect(d, box, fill=None, outline=None, width=1):
    d.rectangle(box, fill=fill, outline=outline, width=width)


def text(d, xy, s, fnt, fill=INK, anchor="la"):
    d.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def centre(d, cx, y, s, fnt, fill=INK):
    d.text((cx, y), s, font=fnt, fill=fill, anchor="ma")


def draw_top(d):
    rect(d, (0, 0, W, 24), fill=NAVY_DK)
    text(d, (12, 4), "THE WORLD IN ONE DAY",
         font(F_SANS_B, 14), fill=(255, 255, 255))
    text(d, (1012, 4), "52 STORIES  \u00b7  10 REGIONS  \u00b7  FRIDAY 27 NOVEMBER 2026",
         font(F_SANS_B, 13), fill=GOLD, anchor="ra")


def draw_masthead(d):
    centre(d, W // 2, 26, "Friday 27 November 2026",
           font(F_SERIF, 60), fill=NAVY)
    f = font(F_SANS_B, 16)
    while d.textlength(KICKER, font=f) > 996 and f.size > 11:
        f = font(F_SANS_B, f.size - 1)
    centre(d, W // 2, 102, KICKER, f, fill=RED)
    d.line((12, 126, 1012, 126), fill=NAVY, width=2)
    d.line((12, 129, 1012, 129), fill=RED, width=1)


def draw_stats(d):
    y0, y1 = 134, 172
    n = len(STATS)
    w = (1012 - 12) / n
    for i, (num, label) in enumerate(STATS):
        x0 = 12 + i * w
        x1 = 12 + (i + 1) * w
        rect(d, (x0, y0, x1 - 2, y1), outline=NAVY, width=1)
        centre(d, (x0 + x1 - 2) / 2, y0 + 2, num,
               font(F_SANS_B, 22), fill=NAVY)
        centre(d, (x0 + x1 - 2) / 2, y0 + 26, label,
               font(F_SANS, 9), fill=GREY)


def draw_regions(d):
    # small regions listed above the bar; every region gets a segment
    small = [r for r in REGIONS if r[1] <= 2]
    lab = "  \u00b7  ".join("%s %d" % (name, cnt) for name, cnt, _c in small)
    text(d, (12, 176), lab, font(F_SANS, 10), fill=GREY)
    y0, y1 = 190, 202
    total = sum(cnt for _n, cnt, _c in REGIONS)
    x = 12.0
    for name, cnt, col in REGIONS:
        seg = (1012 - 12) * cnt / total
        rect(d, (x, y0, x + seg - 1, y1), fill=col)
        if seg >= 55:
            centre(d, x + seg / 2, y0 + 1, "%s %d" % (name, cnt),
                   font(F_SANS_B, 9), fill=(255, 255, 255))
        x += seg


def draw_timeline(d):
    y0 = 208
    rect(d, (12, y0, 108, y0 + 38), fill=NAVY_DK)
    text(d, (16, y0 + 4), "THE DAY", font(F_SANS_B, 13), fill=(255, 255, 255))
    text(d, (16, y0 + 20), "IN UTC", font(F_SANS_B, 13), fill=GOLD)
    line_y = y0 + 19
    d.line((112, line_y, 1012, line_y), fill=NAVY, width=2)
    n = len(TIMELINE)
    for i, (t, label) in enumerate(TIMELINE):
        cx = 170 + i * (940 - 170) / (n - 1)
        cx = max(170, min(940, cx))
        d.ellipse((cx - 4, line_y - 4, cx + 4, line_y + 4),
                  fill=RED, outline=(255, 255, 255), width=1)
        centre(d, cx, line_y - 16, t, font(F_SANS_B, 11), fill=RED)
        lines = wrap(d, label, font(F_SANS, 10), 118)
        yy = line_y + 7
        for ln in lines[:2]:
            centre(d, cx, yy, ln, font(F_SANS, 10), fill=INK)
            yy += 11

# ---------------------------------------------------------------- scenes
# Muted, detailed spot illustrations in the round-9 manner: several small
# elements per scene, desaturated colours, no single oversized shape.


def vgrad(d, x0, y0, x1, y1, top, bot):
    n = max(1, y1 - y0)
    for i in range(n):
        t = i / n
        col = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line((x0, y0 + i, x1, y0 + i), fill=col)


def sun(d, cx, cy, r, col=(222, 168, 74)):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)


def scene_1(d, x, y, w, h):  # Kuwait: air-defence site, drone, radar
    vgrad(d, x, y, x + w, y + h, (206, 220, 232), (238, 228, 205))
    d.rectangle((x, y + h - 26, x + w, y + h), fill=(198, 168, 120))
    d.rectangle((x + 8, y + h - 52, x + 58, y + h - 26), fill=(120, 118, 110))
    for bx in (14, 30, 46):
        d.rectangle((x + bx, y + h - 46, x + bx + 8, y + h - 38),
                    fill=(232, 214, 150))
    d.line((x + 78, y + h - 26, x + 78, y + 22), fill=(70, 70, 66), width=3)
    d.pieslice((x + 58, y + 8, x + 98, y + 34), 180, 360, fill=(90, 90, 86))
    sun(d, x + w - 26, y + 22, 13)
    # drone silhouette, small against the sky
    dx, dy = x + w // 2 - 6, y + 16
    d.ellipse((dx - 4, dy - 3, dx + 34, dy + 5), fill=(52, 52, 48))
    d.line((dx + 2, dy - 6, dx + 28, dy - 6), fill=(52, 52, 48), width=2)
    d.line((dx + 6, dy + 4, dx + 6, dy + 14), fill=(52, 52, 48), width=2)
    d.line((dx + 24, dy + 4, dx + 24, dy + 14), fill=(52, 52, 48), width=2)
    d.ellipse((x + 118, y + h - 34, x + 126, y + h - 26),
              fill=(150, 150, 145))


def scene_2(d, x, y, w, h):  # Hormuz: two tankers, mine, sea
    vgrad(d, x, y, x + w, y + h * 2 // 5, (205, 220, 230), (238, 232, 220))
    d.rectangle((x, y + h * 2 // 5, x + w, y + h), fill=(44, 96, 138))
    sun(d, x + w - 24, y + 14, 11)
    d.rectangle((x + 10, y + 26, x + w - 70, y + 48), fill=(128, 44, 40))
    for bx, col in ((16, (90, 130, 90)), (44, (210, 205, 190)),
                    (72, (70, 110, 130)), (100, (190, 170, 120))):
        d.rectangle((x + bx, y + 14, x + bx + 24, y + 26), fill=col)
    d.rectangle((x + w - 62, y + 34, x + w - 14, y + 50), fill=(96, 40, 38))
    d.rectangle((x + w - 56, y + 24, x + w - 20, y + 34), fill=(200, 195, 180))
    for wx in (18, 70, 130, 185):
        d.arc((x + wx, y + h - 22, x + wx + 34, y + h - 8), 180, 360,
              fill=(220, 230, 238), width=2)
    d.ellipse((x + w // 2 - 6, y + h - 16, x + w // 2 + 6, y + h - 4),
              fill=(30, 30, 28))
    for sx, sy in ((-8, -8), (8, -8), (-8, 8), (8, 8), (0, -11), (0, 11)):
        d.line((x + w // 2 + sx, y + h - 10 + sy, x + w // 2, y + h - 10),
               fill=(30, 30, 28), width=2)


def scene_3(d, x, y, w, h):  # Brussels: EU building, stars, flags
    vgrad(d, x, y, x + w, y + h, (200, 216, 232), (232, 228, 214))
    d.rectangle((x + 6, y + 34, x + w - 6, y + h - 4), fill=(34, 52, 110))
    d.rectangle((x + 6, y + 34, x + w - 6, y + 42), fill=(26, 40, 88))
    for r in range(2):
        for c in range(7):
            d.rectangle((x + 16 + c * 26, y + 50 + r * 16,
                         x + 28 + c * 26, y + 60 + r * 16),
                        fill=(214, 178, 80))
    cx, cy = x + w - 42, y + 18
    for k in range(12):
        import math
        a = k * math.pi / 6
        sx, sy = cx + 15 * math.cos(a), cy + 15 * math.sin(a)
        d.ellipse((sx - 2, sy - 2, sx + 2, sy + 2), fill=(222, 188, 90))
    d.rectangle((x + 14, y + 8, x + 16, y + 30), fill=(90, 90, 86))
    d.rectangle((x + 16, y + 8, x + 34, y + 18), fill=(40, 70, 150))
    d.ellipse((x + 20, y + 11, x + 26, y + 15), fill=(222, 188, 90))


def scene_4(d, x, y, w, h):  # New York storm: cloud, rain, house, bolt
    vgrad(d, x, y, x + w, y + h, (168, 178, 190), (214, 208, 196))
    d.ellipse((x + 8, y + 2, x + 88, y + 30), fill=(88, 92, 102))
    d.ellipse((x + 60, y - 2, x + 150, y + 28), fill=(74, 78, 90))
    d.ellipse((x + 130, y + 4, x + w - 8, y + 30), fill=(88, 92, 102))
    for rx in range(14, w - 6, 22):
        d.line((x + rx, y + 34, x + rx - 6, y + 48), fill=(120, 128, 140),
               width=2)
    d.rectangle((x, y + h - 22, x + w, y + h), fill=(120, 112, 96))
    d.rectangle((x + 22, y + h - 52, x + 78, y + h - 22), fill=(196, 184, 164))
    d.polygon([(x + 16, y + h - 52), (x + 50, y + h - 66),
               (x + 84, y + h - 52)], fill=(150, 62, 52))
    d.rectangle((x + 44, y + h - 40, x + 56, y + h - 22), fill=(90, 70, 60))
    d.polygon([(x + w - 52, y + 30), (x + w - 38, y + 30),
               (x + w - 48, y + 52), (x + w - 34, y + 52),
               (x + w - 58, y + 82), (x + w - 44, y + 82),
               (x + w - 52, y + 62)], fill=(222, 178, 60))
    d.line((x + w - 70, y + 40, x + w - 70, y + h - 22), fill=(70, 66, 60),
           width=2)


def scene_5(d, x, y, w, h):  # Mar-a-Lago: white house, palm, flag
    vgrad(d, x, y, x + w, y + h, (204, 220, 230), (240, 232, 216))
    sun(d, x + w - 24, y + 16, 12)
    d.rectangle((x, y + h - 24, x + w, y + h), fill=(150, 168, 120))
    d.rectangle((x + 30, y + 34, x + w - 40, y + h - 24), fill=(238, 234, 224))
    d.polygon([(x + 22, y + 34), (x + w // 2 - 4, y + 20),
               (x + w - 32, y + 34)], fill=(160, 70, 58))
    for cx in range(x + 44, x + w - 48, 26):
        d.rectangle((cx, y + 44, cx + 8, y + h - 24), fill=(200, 194, 178))
    d.rectangle((x + w - 34, y + 30, x + w - 30, y + 64), fill=(90, 90, 86))
    for i, col in enumerate(((178, 52, 48), (240, 240, 235), (178, 52, 48),
                             (240, 240, 235), (40, 70, 140))):
        d.rectangle((x + w - 30, y + 30 + i * 5, x + w - 8, y + 35 + i * 5),
                    fill=col)
    d.line((x + 14, y + h - 24, x + 14, y + 40), fill=(110, 84, 60), width=3)
    for dx, dy in ((-16, -8), (14, -10), (-4, -16), (10, 2), (-14, 4)):
        d.line((x + 14, y + 40, x + 14 + dx, y + 40 + dy),
               fill=(70, 130, 80), width=2)


def scene_6(d, x, y, w, h):  # Gaza: blocks, smoke, windows
    vgrad(d, x, y, x + w, y + h, (216, 206, 188), (238, 230, 210))
    d.ellipse((x + w - 40, y + 2, x + w - 8, y + 26), fill=(150, 150, 146))
    d.ellipse((x + w - 52, y + 12, x + w - 22, y + 34), fill=(168, 168, 162))
    d.rectangle((x + 8, y + 30, x + 78, y + h - 6), fill=(196, 182, 150))
    d.rectangle((x + 84, y + 44, x + 150, y + h - 6), fill=(178, 162, 130))
    d.rectangle((x + 156, y + 58, x + w - 8, y + h - 6), fill=(206, 192, 158))
    for bx, by in ((16, 38), (36, 38), (56, 38), (16, 56), (36, 56),
                   (56, 56), (92, 52), (112, 52), (132, 52), (92, 70),
                   (112, 70), (164, 66), (184, 66)):
        d.rectangle((x + bx, y + by, x + bx + 10, y + by + 8),
                    fill=(90, 84, 72))
    d.polygon([(x + 150, y + h - 6), (x + 168, y + h - 26),
               (x + 186, y + h - 6)], fill=(200, 120, 50))


def scene_7(d, x, y, w, h):  # Ebola: viruses, cross
    d.rectangle((x, y, x + w, y + h), fill=(22, 96, 88))
    for cx, cy, r in ((w // 4, h // 3, 16), (3 * w // 4, h // 4, 12),
                      (w // 2, 3 * h // 4, 18), (w - 18, 3 * h // 4, 10)):
        for k in range(8):
            import math
            a = k * math.pi / 4
            ex = x + cx + (r + 6) * math.cos(a)
            ey = y + cy + (r + 6) * math.sin(a)
            d.line((x + cx, y + cy, ex, ey), fill=(214, 84, 72), width=2)
            d.ellipse((ex - 2, ey - 2, ex + 2, ey + 2), fill=(214, 84, 72))
        d.ellipse((x + cx - r, y + cy - r, x + cx + r, y + cy + r),
                  fill=(196, 58, 50))
        d.ellipse((x + cx - r // 2, y + cy - r // 2,
                   x + cx + r // 2, y + cy + r // 2), fill=(168, 44, 40))
    d.ellipse((x + w - 34, y + h - 34, x + w - 6, y + h - 6),
              fill=(255, 255, 255))
    d.rectangle((x + w - 27, y + h - 29, x + w - 13, y + h - 11),
                fill=(30, 107, 52))
    d.rectangle((x + w - 31, y + h - 25, x + w - 9, y + h - 15),
                fill=(255, 255, 255))
    d.rectangle((x + w - 25, y + h - 31, x + w - 15, y + h - 9),
                fill=(255, 255, 255))


def scene_8(d, x, y, w, h):  # Kyiv night: skyline, drones, glow
    d.rectangle((x, y, x + w, y + h), fill=(26, 38, 72))
    d.ellipse((x + w - 30, y + 8, x + w - 12, y + 26), fill=(232, 222, 180))
    for sx, sy in ((30, 14), (70, 26), (120, 10), (160, 22)):
        d.ellipse((x + sx, y + sy, x + sx + 2, y + sy + 2),
                  fill=(220, 220, 200))
    base = y + h
    for bx, bw, bh in ((0, 34, 40), (36, 26, 56), (64, 40, 34),
                       (106, 30, 48), (138, 36, 30), (176, 30, 44)):
        d.rectangle((x + bx, base - bh, x + bx + bw, base), fill=(14, 20, 40))
        for wy in range(base - bh + 6, base - 4, 12):
            for wx in range(bx + 5, bx + bw - 4, 12):
                d.rectangle((x + wx, wy, x + wx + 4, wy + 5),
                            fill=(222, 188, 90))
    d.ellipse((x + 40, base - 66, x + 62, base - 44), fill=(222, 130, 50))
    d.ellipse((x + 46, base - 60, x + 56, base - 50), fill=(240, 170, 70))
    for tx in (90, 130, 170):
        for k in range(4):
            d.ellipse((x + tx + k * 7, y + 34 + k * 3,
                       x + tx + k * 7 + 3, y + 37 + k * 3),
                      fill=(200, 200, 190))


def scene_9(d, x, y, w, h):  # Wellington: Beehive, flag, hills
    vgrad(d, x, y, x + w, y + h, (198, 216, 228), (232, 230, 214))
    d.polygon([(x, y + h), (x, y + h - 30), (x + w, y + h - 44),
               (x + w, y + h)], fill=(110, 150, 100))
    d.rectangle((x + 26, y + 34, x + 96, y + h - 30), fill=(214, 200, 168))
    d.rectangle((x + 20, y + 28, x + 102, y + 34), fill=(190, 176, 144))
    for r in range(4):
        ww = 62 - r * 8
        d.rectangle((x + 61 - ww // 2, y + 40 + r * 10,
                     x + 61 + ww // 2, y + 48 + r * 10),
                    fill=(196, 182, 148))
    d.line((x + 118, y + 30, x + 118, y + 66), fill=(90, 90, 86), width=2)
    d.rectangle((x + 118, y + 30, x + 150, y + 46), fill=(30, 60, 140))
    for sx, sy in ((126, 36), (136, 40), (144, 34), (132, 43)):
        d.ellipse((x + sx, y + sy, x + sx + 3, y + sy + 3),
                  fill=(255, 255, 255))
    d.rectangle((x + w - 46, y + h - 44, x + w - 14, y + h - 18),
                fill=(140, 90, 60))
    d.rectangle((x + w - 40, y + h - 50, x + w - 20, y + h - 44),
                fill=(178, 52, 48))


def scene_10(d, x, y, w, h):  # London: Big Ben, falling chart
    vgrad(d, x, y, x + w, y + h, (202, 216, 230), (238, 230, 214))
    sun(d, x + 24, y + 14, 11)
    d.rectangle((x + 14, y + 30, x + 46, y + h - 6), fill=(150, 122, 84))
    d.polygon([(x + 10, y + 30), (x + 30, y + 16), (x + 50, y + 30)],
              fill=(120, 96, 66))
    d.ellipse((x + 20, y + 34, x + 40, y + 54), fill=(238, 232, 210))
    d.line((x + 30, y + 54, x + 30, y + 40), fill=(40, 40, 36), width=2)
    d.line((x + 30, y + 40, x + 38, y + 44), fill=(40, 40, 36), width=2)
    for bx, bh in ((58, 30), (92, 40), (126, 26), (160, 34)):
        d.rectangle((x + bx, y + h - 6 - bh, x + bx + 28, y + h - 6),
                    fill=(170, 162, 140))
    d.line((x + 60, y + 30, x + 110, y + 46, x + 150, y + 40,
            x + w - 10, y + 58), fill=(168, 30, 34), width=3)
    d.polygon([(x + w - 10, y + 58), (x + w - 20, y + 52),
               (x + w - 16, y + 64)], fill=(168, 30, 34))


def scene_11(d, x, y, w, h):  # Seoul: bank, rising chart
    vgrad(d, x, y, x + w, y + h, (200, 216, 230), (236, 230, 214))
    d.rectangle((x + 12, y + 34, x + 110, y + h - 6), fill=(120, 138, 168))
    d.polygon([(x + 6, y + 34), (x + 61, y + 18), (x + 116, y + 34)],
              fill=(90, 108, 138))
    for cx in range(x + 22, x + 104, 20):
        d.rectangle((cx, y + 44, cx + 8, y + h - 6), fill=(200, 208, 222))
    d.rectangle((x + 118, y + 46, x + w - 10, y + h - 6), fill=(232, 228, 214))
    pts = [(x + 122, y + h - 22), (x + 142, y + h - 34), (x + 158, y + h - 28),
           (x + 176, y + h - 44), (x + w - 14, y + h - 56)]
    d.line(pts, fill=(30, 107, 52), width=3)
    for px, py in pts:
        d.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(30, 107, 52))
    for cx, cw in ((x + 124, 12), (x + 142, 12), (x + 160, 12)):
        d.ellipse((cx, y + h - 14, cx + cw, y + h - 6), fill=(214, 164, 65))


def scene_12(d, x, y, w, h):  # Geneva chess: board on green felt
    d.rectangle((x, y, x + w, y + h), fill=(64, 108, 86))
    s = min(w, h - 8) // 8
    ox, oy = x + (w - 8 * s) // 2, y + 4
    for r in range(8):
        for c in range(8):
            d.rectangle((ox + c * s, oy + r * s,
                         ox + (c + 1) * s, oy + (r + 1) * s),
                        fill=(96, 84, 68) if (r + c) % 2 == 0
                        else (232, 226, 208))
    for px, py, col in ((2, 0, (30, 30, 28)), (5, 0, (30, 30, 28)),
                        (3, 7, (245, 245, 240)), (4, 7, (245, 245, 240)),
                        (3, 1, (30, 30, 28)), (4, 6, (245, 245, 240))):
        cx, cy = ox + px * s + s // 2, oy + py * s + s // 2
        d.ellipse((cx - s // 3, cy - s // 3, cx + s // 3, cy + s // 3),
                  fill=col, outline=(120, 110, 90), width=1)
    d.rectangle((x + w - 52, y + h - 20, x + w - 6, y + h - 4),
                fill=(22, 38, 78))
    text(d, (x + w - 29, y + h - 19), "1.5-1.5", font(F_SANS_B, 10),
         fill=(255, 255, 255), anchor="ma")


def scene_13(d, x, y, w, h):  # Jazan refinery: towers, flame, smoke
    vgrad(d, x, y, x + w, y + h, (210, 204, 188), (238, 228, 205))
    d.rectangle((x, y + h - 20, x + w, y + h), fill=(190, 164, 118))
    d.rectangle((x + 14, y + 26, x + 34, y + h - 20), fill=(110, 112, 108))
    d.rectangle((x + 42, y + 40, x + 70, y + h - 20), fill=(140, 142, 136))
    d.rectangle((x + 78, y + 30, x + 96, y + h - 20), fill=(96, 98, 94))
    d.rectangle((x + 104, y + 48, x + 150, y + h - 20), fill=(150, 148, 140))
    for wy in range(y + 34, y + h - 24, 12):
        d.rectangle((x + 18, wy, x + 30, wy + 5), fill=(70, 70, 66))
    d.polygon([(x + 158, y + h - 20), (x + 172, y + h - 52),
               (x + 186, y + h - 20)], fill=(222, 130, 50))
    d.polygon([(x + 164, y + h - 20), (x + 172, y + h - 38),
               (x + 180, y + h - 20)], fill=(240, 190, 80))
    d.ellipse((x + w - 34, y + 6, x + w - 10, y + 24), fill=(150, 150, 146))
    d.ellipse((x + w - 46, y + 14, x + w - 22, y + 30), fill=(168, 168, 162))
    d.line((x + 34, y + 40, x + 104, y + 40), fill=(80, 80, 76), width=3)


SCENES = {1: scene_1, 2: scene_2, 3: scene_3, 4: scene_4, 5: scene_5,
          6: scene_6, 7: scene_7, 8: scene_8, 9: scene_9, 10: scene_10,
          11: scene_11, 12: scene_12, 13: scene_13}

# ---------------------------------------------------------------- panels
# Each scene is drawn once on a fixed 320x90 canvas (the size it was
# composed for) and then scaled into the panel's illustration box, so the
# same scene code serves both the tall row-1 panels and the short rows.
_scene_cache = {}


def draw_scene(im, num, x, y, w, h):
    key = (num, w)
    if key not in _scene_cache:
        canvas = Image.new("RGB", (w, 90), PAPER)
        cd = ImageDraw.Draw(canvas)
        SCENES[num](cd, 0, 0, w, 90)
        _scene_cache[key] = canvas
    im.paste(_scene_cache[key].resize((w, h), Image.LANCZOS), (x, y))


def draw_panel(im, d, st, x, y, w, h, big):
    num, place, region, topic, head, body, tag, src, _rk = st
    col = REGION_COLOUR[region]
    rect(d, (x, y, x + w, y + h), outline=NAVY, width=1)
    d.rectangle((x, y, x + w, y + 2), fill=col)
    ill_h = 74 if big else 46
    draw_scene(im, num, x + 1, y + 3, w - 2, ill_h)
    d.ellipse((x + 4, y + 6, x + 24, y + 26), fill=RED,
              outline=(255, 255, 255), width=1)
    centre(d, x + 14, y + 8, str(num), font(F_SANS_B, 12),
           fill=(255, 255, 255))
    ty = y + 3 + ill_h + 4
    kick = "%s \u00b7 %s \u00b7 %s" % (place, region, topic)
    kf = font(F_SANS_B, 11 if big else 9)
    while d.textlength(kick, font=kf) > w - 8 and kf.size > 7:
        kf = font(F_SANS_B, kf.size - 1)
    text(d, (x + 4, ty), kick, kf, fill=col)
    ty += kf.size + 3
    hf, hlines = fit_lines(d, head, font(F_SANS_B, 19 if big else 14),
                           w - 8, 2 if not big else 3, 12, F_SANS_B)
    for ln in hlines:
        text(d, (x + 4, ty), ln, hf, fill=INK)
        ty += hf.size + 2
    ty += 1
    tag_y = y + h - 15
    bsize = 12 if big else 10
    bf = font(F_SANS, bsize)
    blines = wrap(d, body, bf, w - 8)
    while len(blines) > 2 and bsize > 9:
        bsize -= 1
        bf = font(F_SANS, bsize)
        blines = wrap(d, body, bf, w - 8)
    for ln in blines[:2]:
        text(d, (x + 4, ty), ln, bf, fill=(60, 58, 52))
        ty += bf.size + 2
    if ty > tag_y - 1:
        print("OVERFLOW panel", num, "body ends", ty, "tag at", tag_y)
    tag_col = GREEN if tag == "CONFIRMED" else NAVY
    tf = font(F_SANS_B, 9)
    tw = d.textlength(tag, font=tf) + 8
    d.rectangle((x + 4, tag_y, x + 4 + tw, tag_y + 11), fill=tag_col)
    text(d, (x + 8, tag_y + 1), tag, tf, fill=(255, 255, 255))
    sf = font(F_SANS, 9)
    text(d, (x + 10 + tw, tag_y + 1), src, sf, fill=GREY)


# ---------------------------------------------------------------- map
CONTINENTS = [
    [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-112, 68), (-100, 69),
     (-95, 80), (-85, 70), (-80, 66), (-70, 62), (-60, 55), (-55, 52),
     (-60, 46), (-68, 44), (-74, 38), (-76, 34), (-80, 26), (-84, 20),
     (-90, 15), (-95, 18), (-100, 20), (-106, 23), (-112, 28), (-118, 33),
     (-124, 40), (-125, 49), (-132, 56), (-145, 60), (-158, 58),
     (-165, 60), (-168, 66)],
    [(-80, 10), (-76, 6), (-72, 0), (-68, -5), (-60, -8), (-52, -4),
     (-44, -6), (-38, -10), (-40, -18), (-46, -26), (-52, -32), (-58, -36),
     (-64, -40), (-68, -48), (-70, -52), (-72, -40), (-72, -28), (-74, -18),
     (-78, -10), (-80, -2)],
    [(-10, 36), (-8, 43), (-2, 44), (0, 46), (4, 48), (8, 52), (10, 55),
     (14, 57), (18, 59), (22, 62), (26, 66), (30, 70), (34, 68), (38, 64),
     (42, 60), (40, 56), (36, 54), (32, 50), (28, 46), (24, 42), (20, 40),
     (16, 38), (12, 38), (8, 37), (4, 36), (0, 38), (-4, 36), (-8, 36)],
    [(-10, 35), (-4, 35), (2, 36), (10, 37), (16, 33), (22, 32), (28, 31),
     (32, 29), (36, 26), (40, 20), (44, 12), (48, 10), (50, 4), (46, -4),
     (40, -12), (36, -20), (32, -28), (26, -32), (20, -34), (16, -30),
     (12, -22), (10, -14), (6, -4), (2, 4), (-4, 5), (-10, 10), (-14, 14),
     (-16, 20), (-14, 28)],
    [(36, 68), (44, 70), (54, 71), (66, 72), (78, 73), (92, 74), (106, 76),
     (120, 74), (132, 72), (144, 70), (158, 68), (170, 66), (178, 64),
     (172, 60), (162, 56), (154, 50), (146, 44), (140, 40), (132, 36),
     (126, 32), (120, 26), (114, 20), (108, 14), (104, 8), (100, 6),
     (96, 12), (92, 20), (88, 21), (82, 16), (78, 10), (74, 8), (70, 20),
     (66, 24), (62, 25), (58, 25), (54, 26), (50, 28), (46, 30), (42, 32),
     (38, 36), (36, 38)],
    [(114, -22), (120, -16), (128, -14), (134, -12), (140, -11), (146, -16),
     (150, -22), (152, -28), (150, -34), (146, -38), (140, -38), (134, -34),
     (128, -32), (122, -32), (116, -33), (113, -26)],
]

PIN_LONLAT = {
    1: (47.5, 29.4), 2: (56.5, 26.5), 3: (4.4, 50.8), 4: (-74.0, 40.7),
    5: (-80.0, 26.7), 6: (34.5, 31.5), 7: (29.0, 1.0), 8: (30.5, 50.5),
    9: (174.8, -41.3), 10: (-0.1, 51.5), 11: (127.0, 37.5),
    12: (6.1, 46.2), 13: (42.5, 16.9),
}


def inside_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > lat) != (y2 > lat):
            xin = x1 + (lat - y1) * (x2 - x1) / (y2 - y1)
            if lon < xin:
                inside = not inside
    return inside


def draw_map(d, x0, y0, x1, y1):
    rect(d, (x0, y0, x1, y1), outline=GREY_LT, width=1)
    mw, mh = x1 - x0, y1 - y0
    step = 6
    for gy in range(y0 + 4, y1 - 2, step):
        for gx in range(x0 + 4, x1 - 2, step):
            lon = (gx - x0) / mw * 360 - 180
            lat = 90 - (gy - y0) / mh * 180
            if any(inside_poly(lon, lat, p) for p in CONTINENTS):
                d.rectangle((gx, gy, gx + 1, gy + 1), fill=(150, 146, 136))
    pts = {}
    for num, (lon, lat) in PIN_LONLAT.items():
        pts[num] = [x0 + (lon + 180) / 360 * mw,
                    y0 + (90 - lat) / 180 * mh]
    true = {k: v[:] for k, v in pts.items()}
    for _ in range(10):
        for a in pts:
            for b in pts:
                if b <= a:
                    continue
                dx, dy = pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]
                dist = (dx * dx + dy * dy) ** 0.5
                if 0 < dist < 15:
                    push = (15 - dist) / 2
                    ux, uy = dx / dist, dy / dist
                    pts[a][0] -= ux * push
                    pts[a][1] -= uy * push
                    pts[b][0] += ux * push
                    pts[b][1] += uy * push
    for num, st in enumerate(PICTURED, start=1):
        col = REGION_COLOUR[st[2]]
        tx, ty = true[num]
        px, py = pts[num]
        if abs(px - tx) > 2 or abs(py - ty) > 2:
            d.line((tx, ty, px, py), fill=(120, 116, 106), width=1)
        d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=col,
                  outline=(255, 255, 255), width=1)
        centre(d, px, py - 6, str(num), font(F_SANS_B, 9),
               fill=(255, 255, 255))


# ---------------------------------------------------------------- bottom
def draw_bottom(d):
    y = 720
    text(d, (12, y), "WHERE IT HAPPENED", font(F_SANS_B, 12), fill=INK)
    text(d, (12, y + 13), "pins = picture numbers, coloured by region",
         font(F_SANS, 9), fill=GREY)
    text(d, (340, y), "ALSO ON 27 NOVEMBER: 39 MORE STORIES",
         font(F_SANS_B, 12), fill=INK)
    draw_map(d, 12, 738, 330, 946)
    nf = font(F_SANS_B, 10)
    tf = font(F_SANS, 10)
    cols = [(340, MORE[:20]), (676, MORE[20:])]
    for cx, items in cols:
        yy = 740
        for num, s in items:
            text(d, (cx, yy), str(num), nf, fill=NAVY)
            text(d, (cx + 22, yy), s, tf, fill=INK)
            yy += 10
        # second column starts at same height; keep pitch identical


def draw_footer(d):
    d.line((12, 954, 1012, 954), fill=NAVY, width=1)
    y = 958
    lf = font(F_SANS_B, 10)
    bf = font(F_SANS, 10)
    text(d, (12, y), "DATE CHECK", lf, fill=RED)
    lines = wrap(d, DATE_CHECK, bf, 1012 - 112)
    yy = y
    for ln in lines[:2]:
        text(d, (112, yy), ln, bf, fill=INK)
        yy += 11
    y2 = yy + 2
    text(d, (12, y2), "HOW SURE", lf, fill=RED)
    lines = wrap(d, HOW_SURE, bf, 1012 - 112)
    yy = y2
    for ln in lines[:2]:
        text(d, (112, yy), ln, bf, fill=INK)
        yy += 11
    y3 = yy + 2
    text(d, (12, y3), SOURCES, font(F_SANS, 9), fill=GREY)
    d.line((12, 1014, 1012, 1014), fill=GREY_LT, width=1)
    text(d, (12, 1017), "PAGE 1  \u00b7  WORLD NEWS  \u00b7  PRINTED 27 NOVEMBER 2026  "
                        "\u00b7  EDITION NO. 11,429", font(F_SANS, 9),
         fill=GREY)
    text(d, (1012, 1017), "52 STORIES  \u00b7  ALL VERIFIED 27 NOV 2026",
         font(F_SANS_B, 9), fill=NAVY, anchor="ra")


def main():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    draw_top(d)
    draw_masthead(d)
    draw_stats(d)
    draw_regions(d)
    draw_timeline(d)
    xs3 = [12, 348, 684]
    for st, x in zip(PICTURED[:3], xs3):
        draw_panel(im, d, st, x, 250, 328, 182, True)
    xs5 = [12 + round(i * (1000 - 194) / 4) for i in range(5)]
    for row, y in ((PICTURED[3:8], 436), (PICTURED[8:13], 578)):
        for st, x in zip(row, xs5):
            draw_panel(im, d, st, x, y, 194, 138, False)
    draw_bottom(d)
    draw_footer(d)
    im.save(OUT, quality=88)
    import hashlib
    import os
    data = open(OUT, "rb").read()
    print("saved", OUT, len(data), "bytes")
    print("sha256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
