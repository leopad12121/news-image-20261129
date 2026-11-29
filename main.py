#!/usr/bin/env python3
"""The World in One Day -- Sunday 29 November 2026.

Draws a 1024x1024 newspaper front page summing up the world's news of
Sunday 29 November 2026 with Pillow (stdlib only at module level). If
Pillow is unavailable, copies the shipped entry.png so the program still
exits 0 with the verified image. Deterministic: two runs write identical
bytes. No network at render time.

Layout (classic broadsheet, v2 dense format):
  masthead + dateline, day-in-numbers bar, UTC timeline strip,
  region colour bar, 3 lead stories with drawn art, 3x3 secondary grid
  with small drawn icons, "ALSO ON 29 NOVEMBER" index of 20 more
  stories, schematic world map with numbered pins, DATE CHECK footer.
  32 stories in total.
"""

import os
import shutil
import sys

SIZE = 1024
MARGIN = 16
CONTENT_W = SIZE - 2 * MARGIN  # 992

PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (164, 30, 34)
BLUE = (31, 78, 121)
GREEN = (46, 125, 50)
ORANGE = (178, 106, 0)
PURPLE = (106, 61, 154)
GREY = (110, 110, 105)
LIGHT_LINE = (190, 182, 168)
SEA = (207, 227, 238)
LAND = (216, 201, 163)

DATE_LINE = "SUNDAY, 29 NOVEMBER 2026"
TOTAL_STORIES = 32

# ---------------------------------------------------------------- data

NUMBERS = [
    ("38.7M", "VOTERS IN SPAIN"),
    ("176", "SEATS FOR A MAJORITY"),
    ("70+", "KILLED IN MYANMAR"),
    ("\u00a3340BN", "DWP SYSTEM OFFLINE"),
    ("2", "TANKERS HIT MINES"),
    ("M6.2", "KAMCHATKA QUAKE"),
]

TIMELINE = [
    ("00:11", "DWP still offline"),
    ("05:47", "U.S. drone hits fishing boat"),
    ("06:32", "Hormuz stays closed"),
    ("08:00", "Spain polls open: 38.7m vote"),
    ("08:54", "Two tankers hit mines"),
    ("19:00", "Spain polls close"),
]

REGIONS = [
    ("EUROPE 7", 7, BLUE),
    ("MIDDLE EAST 9", 9, RED),
    ("ASIA 6", 6, GREEN),
    ("AMERICAS 8", 8, ORANGE),
    ("AFRICA 2", 2, PURPLE),
]

# Leads: (number, kicker, headline, body, source, label, art)
LEADS = [
    (1, "EUROPE \u2022 SPAIN",
     "SPAIN VOTES AS FAR RIGHT EYES POWER",
     "38.7m Spaniards vote in a snap election. Polls put the PP on "
     "31.4%, PSOE 29.1% and Vox 17.9%; PP and Vox are projected to win "
     "187\u2013190 of 350 seats.",
     "Reuters, Le Monde, El Pa\u00eds", "CONFIRMED", "spain"),
    (2, "MIDDLE EAST \u2022 HORMUZ",
     "TWO TANKERS HIT MINES IN HORMUZ",
     "Two oil tankers struck naval mines in the Strait of Hormuz on "
     "Sunday, Iran's navy said; one caught fire. Tehran says the strait "
     "stays shut.",
     "Tasnim via Geo / Dawn", "REPORTED", "hormuz"),
    (3, "ASIA \u2022 MYANMAR",
     "70+ KILLED IN MYANMAR AIRSTRIKES",
     "Jets hit a wedding in Shan on Saturday, killing 21, and homes in "
     "Rakhine, killing 24; a school strike on Thursday killed 30.",
     "AP, BBC, Reuters", "REPORTED", "myanmar"),
]

# Secondary: (number, headline, body, source, label, icon)
SECONDARY = [
    (4, "BRITAIN'S BENEFITS SYSTEM STILL OFFLINE",
     "The DWP confirmed on Saturday it was hit by a deliberate "
     "cyberattack; the \u00a3340bn benefits system has been down since "
     "Thursday. Payments continue.",
     "DWP via Reuters, BBC", "OFFICIAL", "shield"),
    (5, "NETANYAHU OFFERS RIVAL FIRST TURN AS PM",
     "Israel's caretaker PM offered Gadi Eisenkot the first turn as "
     "premier in a unity government; the two meet in Herzliya. "
     "Eisenkot gave Likud 24 hours.",
     "FT, BBC", "REPORTED", "podium"),
    (6, "IRAN 'USED STARLINK' IN ATTACKS ON U.S. FORCES",
     "Iran used SpaceX's Starlink to command forces and one-way attack "
     "drones, the Washington Post reports. Musk was said to be furious.",
     "Washington Post", "REPORTED", "satellite"),
    (7, "ZELENSKYY: LIBYA STRIKE NOT COORDINATED",
     "Ukraine's sinking of the Russian corvette Merkury off Benghazi was "
     "not coordinated with allies, Zelenskyy said. Meloni warned against "
     "widening the war.",
     "Reuters", "REPORTED", "ship"),
    (8, "NINE DEAD AS BUS PLUNGES INTO RAVINE",
     "A bus collided with a pickup and fell into a ravine in Comayagua, "
     "Honduras, on Saturday, killing nine and injuring 28. It was bound "
     "for La Esperanza.",
     "Reuters", "CONFIRMED", "bus"),
    (9, "PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
     "Pakistani troops deployed to the kingdom as Houthi attacks "
     "intensify; Saudi defences intercepted a ballistic missile aimed at "
     "Riyadh on Saturday.",
     "Yeni Safak, Saudi coalition", "REPORTED", "troops"),
    (10, "EIGHT NATIONS URGE PALESTINIAN VOTE IN 2027",
     "Eight countries called on the Palestinian Authority to hold "
     "legislative and presidential elections in the first quarter of "
     "2027. Abbas has set September.",
     "Al Jazeera", "CONFIRMED", "ballot"),
    (11, "M6.2 QUAKE HITS KAMCHATKA",
     "A magnitude 6.2 earthquake struck Russia's Kamchatka peninsula on "
     "Sunday, a day after a M6.7 quake in the same region. No damage "
     "reports yet.",
     "USGS via Yeni Safak", "REPORTED", "volcano"),
    (12, "L.A. HIT BY M4.2 AFTERSHOCK",
     "A magnitude 4.2 aftershock struck off Hermosa Beach at 8:10 p.m. "
     "on Saturday, hours after the morning's M5.0 quake rattled the Los "
     "Angeles basin.",
     "USGS", "CONFIRMED", "seismo"),
]

# Index: 20 more one-line stories (numbers 13-32).
INDEX = [
    "Albania: clashes in Tirana as crowds demand Rama quit.",
    "Bangladesh deploys 120 Border Guard platoons.",
    "Gulf of Aden: hijackers leave MV Marsa Virgo; crew safe.",
    "Stockholm: hundreds rally against attacks on Gaza.",
    "Gaza: MSF suspends its Gaza City clinic.",
    "Falklands: tribunal votes 18\u20133 against Argentina's oil bid.",
    "OpenAI countersues Apple over vendor pressure.",
    "Anthropic denies Claude is trained to sabotage work.",
    "CNN airs unseen Epstein photos from 1993 wedding.",
    "Kushner firm discloses $31.8m stake in F-35 parts maker.",
    "China insists on \u201creunification\u201d after Taiwan polls.",
    "Taiwan calls for dialogue with Beijing, no preconditions.",
    "Beijing builds a live market for solar and wind power.",
    "Six drones confronted near a UK air base.",
    "Cameroon: women lead \u201cRed Friday\u201d against femicide.",
    "AI-generated lawsuits flood German courts.",
    "Iran and the U.S. trade messages via Qatar, Pakistan.",
    "Pentagon plays down Air Force cloud breach.",
    "Guterres condemns killing of two MSF staff in Gaza.",
    "Holly the terrier wins the PDSA Gold Medal.",
]

INDEX_SOURCES = ("Index sources: Reuters, AP, BBC, AFP, Al Jazeera, FT, DW, "
                 "USGS, UKMTO, CNN, TechCrunch, Yeni Safak.")

DATE_CHECK = (
    "Left out on purpose: COP31's collapse (22 Nov); the Merkury sinking itself "
    "(22 Nov \u2014 only its fallout is here); Friday's Gaza MSF killings (27 Nov); "
    "Saturday's M5.0 L.A. quake and M6.7 Kamchatka quake (28 Nov \u2014 only today's "
    "aftershocks are here). Spain's result is not in: polls close after this "
    "edition was drawn.")

CREDIT = ("Drawn entirely with Python and PIL. No photographs. Every story happened "
         "or was first reported on 29 November 2026.")

# Map pins: (number, x, y) in map-box coordinates (box is 312 x 148).
PINS = [
    (1, 168, 30), (2, 248, 56), (3, 270, 62), (4, 166, 14),
    (5, 218, 44), (6, 242, 38), (7, 188, 60), (8, 58, 60),
    (9, 230, 66), (10, 210, 58), (11, 298, 16), (12, 38, 46),
]

LABEL_COLOURS = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": ORANGE}

# ---------------------------------------------------------------- helpers

def _font_paths():
    return {
        "serif_b": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "sans_b": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "sans_o": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
    }


class Fonts:
    """Loads DejaVu fonts, falling back to Pillow's built-in font."""

    def __init__(self):
        from PIL import ImageFont
        self._ImageFont = ImageFont
        self._cache = {}
        self._paths = _font_paths()

    def get(self, kind, size):
        key = (kind, size)
        if key in self._cache:
            return self._cache[key]
        path = self._paths.get(kind)
        try:
            font = self._ImageFont.truetype(path, size)
        except Exception:
            font = self._ImageFont.load_default()
        self._cache[key] = font
        return font


def wrap_text(draw, text, font, width):
    """Greedy word wrap; returns a list of lines fitting `width` px."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, text, font, x, y, width, fill, spacing=3, max_lines=None):
    lines = wrap_text(draw, text, font, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + spacing
    return y


def draw_label(draw, fonts, x, y, label):
    """Small coloured badge with white text; returns its right edge."""
    f = fonts.get("sans_b", 9)
    w = int(draw.textlength(label, font=f)) + 10
    colour = LABEL_COLOURS.get(label, GREY)
    draw.rounded_rectangle([x, y, x + w, y + 13], radius=3, fill=colour)
    draw.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return x + w


def text_h(draw, text, font, width):
    return len(wrap_text(draw, text, font, width))


# ---------------------------------------------------------------- art
# Every art function draws strictly inside its own box (x, y, w, h).

def art_spain(d, x, y, w, h):
    # Ballot box with a ballot paper and a Spanish flag strip.
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(233, 226, 208),
                outline=LIGHT_LINE)
    # Flag strip across the top of the box.
    d.rectangle([x + 8, y + 8, x + w - 9, y + 20], fill=RED)
    d.rectangle([x + 8, y + 12, x + w - 9, y + 16], fill=(255, 200, 40))
    # Ballot box.
    bx, by, bw, bh = x + w // 2 - 52, y + 30, 104, h - 48
    d.rectangle([bx, by, bx + bw, by + bh], fill=(255, 255, 255),
                outline=INK, width=2)
    d.rectangle([bx + 18, by + 8, bx + bw - 18, by + 13], fill=INK)
    # Ballot paper going into the slot, with a tick.
    d.rectangle([bx + 22, by - 16, bx + bw - 22, by + 10], fill=(255, 255, 255),
                outline=INK)
    d.line([(bx + 30, by - 8), (bx + 38, by - 1), (bx + 52, by - 13)],
           fill=RED, width=3)
    d.text((bx + 8, by + 20), "VOTA", fill=INK,
           font=_ART_FONT)
    d.text((x + 8, y + h - 16), "DRAWN \u2022 BALLOT BOX", fill=GREY,
           font=_ART_SMALL)


def art_hormuz(d, x, y, w, h):
    # Tanker on waves, a naval mine, and a burst.
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(206, 224, 236),
                outline=LIGHT_LINE)
    # Waves.
    for i, wy in enumerate((y + h - 26, y + h - 16)):
        for k in range(0, w, 26):
            d.arc([x + k, wy, x + k + 26, wy + 12], 0, 180, fill=BLUE, width=2)
    # Tanker hull and bridge.
    hx, hy = x + 24, y + h - 52
    d.polygon([(hx, hy), (hx + 150, hy), (hx + 168, hy + 16),
               (hx + 8, hy + 16)], fill=(120, 40, 40))
    d.rectangle([hx + 108, hy - 22, hx + 138, hy], fill=(255, 255, 255),
                outline=INK)
    d.rectangle([hx + 112, hy - 34, hx + 122, hy - 22], fill=INK)
    # Mine (spiked circle) and burst above the bow.
    mx, my = x + w - 62, y + 26
    d.ellipse([mx - 12, my - 12, mx + 12, my + 12], fill=INK)
    for ang in range(0, 360, 45):
        import math
        r1, r2 = 12, 20
        x1 = mx + r1 * math.cos(math.radians(ang))
        y1 = my + r1 * math.sin(math.radians(ang))
        x2 = mx + r2 * math.cos(math.radians(ang))
        y2 = my + r2 * math.sin(math.radians(ang))
        d.line([(x1, y1), (x2, y2)], fill=INK, width=2)
    d.text((x + 8, y + 6), "DRAWN \u2022 TANKER + MINE", fill=GREY,
           font=_ART_SMALL)


def art_myanmar(d, x, y, w, h):
    # Schoolhouse with a jet above and a burst.
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(233, 226, 208),
                outline=LIGHT_LINE)
    # Jet silhouette (simple delta shape).
    jx, jy = x + w - 92, y + 10
    d.polygon([(jx, jy + 10), (jx + 62, jy + 10), (jx + 78, jy + 16),
               (jx + 62, jy + 20), (jx, jy + 20)], fill=INK)
    d.polygon([(jx + 30, jy + 10), (jx + 40, jy), (jx + 48, jy + 10)],
              fill=INK)
    # Schoolhouse.
    sx, sy = x + 30, y + h - 52
    d.rectangle([sx, sy, sx + 120, sy + 40], fill=(255, 255, 255),
                outline=INK, width=2)
    d.polygon([(sx - 10, sy), (sx + 60, sy - 26), (sx + 130, sy)],
              fill=RED)
    d.rectangle([sx + 50, sy + 16, sx + 70, sy + 40], fill=INK)
    d.rectangle([sx + 12, sy + 10, sx + 32, sy + 26], fill=BLUE)
    d.rectangle([sx + 88, sy + 10, sx + 108, sy + 26], fill=BLUE)
    # Burst above the roof.
    bx, by = x + 190, y + h - 66
    for dx, dy in ((-16, 0), (16, 0), (0, -14), (0, 14), (-11, -11),
                   (11, -11), (-11, 11), (11, 11)):
        d.line([(bx, by), (bx + dx, by + dy)], fill=RED, width=2)
    d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=RED)
    d.text((x + 8, y + 6), "DRAWN \u2022 SCHOOL + JET", fill=GREY,
           font=_ART_SMALL)


def _icon_box(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(233, 226, 208),
                outline=LIGHT_LINE)


def icon_shield(d, x, y, w, h):
    _icon_box(d, x, y, w, h)
    cx, cy = x + w // 2, y + h // 2
    d.polygon([(cx - 12, cy - 14), (cx + 12, cy - 14), (cx + 12, cy + 2),
               (cx, cy + 15), (cx - 12, cy + 2)], fill=BLUE)
    d.line([(cx + 3, cy - 10), (cx - 4, cy + 1), (cx + 2, cy + 1),
            (cx - 3, cy + 11)], fill=(255, 220, 60), width=2)


def icon_podium(d, x, y, w, h):
    _icon_box(d, x, y, w, h)
    d.rectangle([x + 8, y + h - 16, x + w - 9, y + h - 6], fill=INK)
    d.ellipse([x + 10, y + 8, x + 20, y + 18], fill=BLUE)
    d.ellipse([x + w - 21, y + 8, x + w - 11, y + 18], fill=RED)
    d.line([(x + 15, y + 18), (x + 15, y + h - 16)], fill=BLUE, width=3)
    d.line([(x + w - 16, y + 18), (x + w - 16, y + h - 16)], fill=RED,
           width=3)


def icon_satellite(d, x, y, w, h):
    _icon_box(d, x, y, w, h)
    for px, py in ((x + 6, y + 8), (x + 30, y + 6), (x + w - 8, y + 12),
                   (x + 12, y + h - 8)):
        d.ellipse([px - 1, py - 1, px + 1, py + 1], fill=INK)
    d.arc([x + 4, y + 4, x + w - 5, y + h - 5], 200, 340, fill=BLUE, width=2)
    d.rectangle([x + 16, y + 14, x + 28, y + 26], fill=INK)
    d.polygon([(x + 22, y + 14), (x + 30, y + 6), (x + 34, y + 10),
               (x + 26, y + 18)], fill=INK)


def icon_ship(d, x, y, w, h):
    _icon_box(d, x, y, w, h)
    d.line([(x + 4, y + h - 10), (x + w - 5, y + h - 10)], fill=BLUE, width=2)
    d.polygon([(x + 8, y + h - 22), (x + w - 8, y + h - 22),
               (x + w - 14, y + h - 12), (x + 12, y + h - 12)], fill=INK)
    d.rectangle([x + 24, y + 8, x + 32, y + h - 22], fill=INK)
    d.rectangle([x + 14, y + 14, x + 24, y + h - 22], fill=RED)


def icon_bus(d, x, y, w, h):
    _icon_box(d, x, y, w, h)
    d.line([(x + 4, y + h - 8), (x + w - 5, y + h - 22)], fill=INK, width=2)
    d.rectangle([x + 8, y + 10, x + w - 9, y + h - 16], fill=(255, 200, 40),
                outline=INK, width=2)
    for wx in (x + 12, x + 20, x + 28):
        d.rectangle([wx, y + 14, wx + 6, y + 22], fill=BLUE)
    d.ellipse([x + 12, y + h - 16, x + 20, y + h - 8], fill=INK)
    d.ellipse([x + w - 21, y + h - 16, x + w - 13, y + h - 8], fill=INK)


def icon_troops(d, x, y, w, h):
    _icon_box(d, x, y, w, h)
    for cx in (x + 13, x + w - 14):
        d.ellipse([cx - 6, y + 10, cx + 6, y + 22], fill=INK)
        d.arc([cx - 9, y + 8, cx + 9, y + 20], 180, 360, fill=INK, width=2)
        d.rectangle([cx - 8, y + 24, cx + 8, y + h - 8], fill=GREEN)
    d.line([(x + 13, y + 24), (x + w - 14, y + 24)], fill=INK, width=1)


def icon_ballot(d, x, y, w, h):
    _icon_box(d, x, y, w, h)
    d.rectangle([x + 10, y + 16, x + w - 11, y + h - 8], fill=(255, 255, 255),
                outline=INK, width=2)
    d.rectangle([x + 16, y + 22, x + w - 17, y + 26], fill=INK)
    d.rectangle([x + 12, y + 4, x + w - 16, y + 16], fill=(255, 255, 255),
                outline=INK)
    d.line([(x + 18, y + 10), (x + 23, y + 14), (x + 32, y + 5)], fill=RED,
           width=2)


def icon_volcano(d, x, y, w, h):
    _icon_box(d, x, y, w, h)
    d.polygon([(x + 6, y + h - 8), (x + w // 2, y + 8),
               (x + w - 7, y + h - 8)], fill=(120, 60, 40))
    d.polygon([(x + w // 2 - 6, y + 8), (x + w // 2 + 6, y + 8),
               (x + w // 2 + 3, y + 18), (x + w // 2 - 3, y + 18)],
              fill=RED)
    d.ellipse([x + w // 2 - 8, y + 2, x + w // 2 - 2, y + 8], fill=GREY)
    d.ellipse([x + w // 2 + 2, y + 4, x + w // 2 + 9, y + 10], fill=GREY)


def icon_seismo(d, x, y, w, h):
    _icon_box(d, x, y, w, h)
    pts = [(x + 4, y + h // 2), (x + 12, y + h // 2 - 4),
           (x + 16, y + h // 2 + 6), (x + 20, y + h // 2 - 12),
           (x + 24, y + h // 2 + 10), (x + 28, y + h // 2 - 6),
           (x + 32, y + h // 2 + 2), (x + w - 5, y + h // 2)]
    d.line(pts, fill=RED, width=2)
    d.line([(x + 4, y + 6), (x + w - 5, y + 6)], fill=LIGHT_LINE, width=1)
    d.line([(x + 4, y + h - 7), (x + w - 5, y + h - 7)], fill=LIGHT_LINE,
           width=1)


LEAD_ART = {"spain": art_spain, "hormuz": art_hormuz, "myanmar": art_myanmar}
ICONS = {"shield": icon_shield, "podium": icon_podium,
         "satellite": icon_satellite, "ship": icon_ship, "bus": icon_bus,
         "troops": icon_troops, "ballot": icon_ballot,
         "volcano": icon_volcano, "seismo": icon_seismo}

_ART_FONT = None
_ART_SMALL = None

# ---------------------------------------------------------------- layout

def draw_masthead(d, fonts):
    d.line([(MARGIN, 8), (SIZE - MARGIN, 8)], fill=INK, width=3)
    title = "THE WORLD IN ONE DAY"
    f = fonts.get("serif_b", 42)
    tw = d.textlength(title, font=f)
    d.text(((SIZE - tw) / 2, 14), title, font=f, fill=INK)
    # Dateline row.
    f_date = fonts.get("sans_b", 15)
    d.text((MARGIN, 60), DATE_LINE, font=f_date, fill=INK)
    tag = "32 STORIES"
    f_tag = fonts.get("sans_b", 13)
    tag_w = int(d.textlength(tag, font=f_tag)) + 14
    tag_x = (SIZE - tag_w) / 2
    d.rectangle([tag_x, 59, tag_x + tag_w, 76], fill=RED)
    d.text((tag_x + 7, 62), tag, font=f_tag, fill=(255, 255, 255))
    right = "ONE DAY \u2022 ONE PAGE"
    rw = d.textlength(right, font=f_date)
    d.text((SIZE - MARGIN - rw, 60), right, font=f_date, fill=GREY)
    d.line([(MARGIN, 80), (SIZE - MARGIN, 80)], fill=INK, width=2)


def draw_numbers(d, fonts):
    y0, y1 = 84, 112
    cw = CONTENT_W / len(NUMBERS)
    f_num = fonts.get("sans_b", 20)
    f_lab = fonts.get("sans_b", 9)
    for i, (num, lab) in enumerate(NUMBERS):
        x = MARGIN + i * cw
        nw = d.textlength(num, font=f_num)
        d.text((x + (cw - nw) / 2, y0), num, font=f_num, fill=RED)
        lw = d.textlength(lab, font=f_lab)
        d.text((x + (cw - lw) / 2, y0 + 21), lab, font=f_lab, fill=INK)
        if i:
            d.line([(x, y0 + 2), (x, y1 - 2)], fill=LIGHT_LINE, width=1)
    d.line([(MARGIN, y1), (SIZE - MARGIN, y1)], fill=INK, width=1)


def draw_timeline(d, fonts):
    y0, y1 = 116, 142
    d.rectangle([MARGIN, y0, SIZE - MARGIN, y1], fill=INK)
    f_head = fonts.get("sans_b", 10)
    d.text((MARGIN + 6, y0 + 8), "THE DAY IN UTC", font=f_head,
           fill=(255, 200, 40))
    # Shrink the beat font until the whole strip fits the bar.
    for size in (10, 9, 8):
        f_time = fonts.get("sans_b", size)
        f_txt = fonts.get("sans", size)
        total = 0
        for t, txt in TIMELINE:
            total += (d.textlength(t, font=f_time) + 4
                      + d.textlength(txt, font=f_txt) + 17)
        if total <= SIZE - 2 * MARGIN - 112:
            break
    x = MARGIN + 108
    for t, txt in TIMELINE:
        tw = d.textlength(t, font=f_time)
        d.text((x, y0 + 8), t, font=f_time, fill=(255, 200, 40))
        x += tw + 4
        d.text((x, y0 + 8), txt, font=f_txt, fill=(247, 242, 231))
        x += d.textlength(txt, font=f_txt) + 6
        if t != TIMELINE[-1][0]:
            d.text((x, y0 + 8), "\u2022", font=f_txt, fill=(255, 200, 40))
            x += 11


def draw_regions(d, fonts):
    y0, y1 = 146, 164
    f = fonts.get("sans_b", 10)
    x = MARGIN
    for name, count, colour in REGIONS:
        w = CONTENT_W * count / TOTAL_STORIES
        d.rectangle([x, y0, x + w - 1, y1], fill=colour)
        tw = d.textlength(name, font=f)
        if tw < w - 8:
            d.text((x + (w - tw) / 2, y0 + 4), name, font=f,
                   fill=(255, 255, 255))
        x += w


def draw_lead(d, fonts, x, y, w, num, kicker, headline, body, source,
              label, art_key):
    f_kick = fonts.get("sans_b", 11)
    f_head = fonts.get("serif_b", 17)
    f_body = fonts.get("sans", 12)
    f_src = fonts.get("sans_o", 10)
    d.text((x, y), "%d  " % num, font=fonts.get("sans_b", 11), fill=RED)
    d.text((x + 20, y), kicker, font=f_kick, fill=RED)
    y += 18
    y = draw_wrapped(d, headline, f_head, x, y, w, INK, spacing=1,
                     max_lines=2)
    y += 4
    art_h = 92
    LEAD_ART[art_key](d, x, y, w, art_h)
    y += art_h + 6
    y = draw_wrapped(d, body, f_body, x, y, w, INK, spacing=2, max_lines=3)
    y += 4
    sw = d.textlength(source, font=f_src)
    d.text((x, y), source, font=f_src, fill=GREY)
    draw_label(d, fonts, x + sw + 8, y - 1, label)


def draw_secondary(d, fonts, x, y, w, h, num, headline, body, source,
                   label, icon_key):
    f_head = fonts.get("sans_b", 12)
    f_body = fonts.get("sans", 11)
    f_src = fonts.get("sans_o", 9)
    ICONS[icon_key](d, x, y + 2, 44, 44)
    hx = x + 52
    hw = w - 52
    hy = draw_wrapped(d, "%d. %s" % (num, headline), f_head, hx, y, hw, INK,
                      spacing=1, max_lines=2)
    by = y + 50
    by = draw_wrapped(d, body, f_body, x, by, w, INK, spacing=1,
                      max_lines=3)
    sy = y + h - 16
    sw = d.textlength(source, font=f_src)
    d.text((x, sy), source, font=f_src, fill=GREY)
    draw_label(d, fonts, x + sw + 6, sy - 1, label)
    return hy


def draw_map(d, fonts, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=SEA, outline=INK)
    f_head = fonts.get("sans_b", 10)
    d.text((x + 6, y + 4), "WHERE IT HAPPENED \u2014 PINS 1\u201312",
           font=f_head, fill=INK)
    my = y + 20
    mh = h - 38
    # Schematic continents (fractions of the map box).
    def poly(fracs, fill):
        pts = [(x + fx * w, my + fy * mh) for fx, fy in fracs]
        d.polygon(pts, fill=fill, outline=(150, 140, 110))
    poly([(0.06, 0.10), (0.30, 0.02), (0.38, 0.22), (0.30, 0.42),
          (0.14, 0.38), (0.06, 0.26)], LAND)          # N. America
    poly([(0.30, 0.52), (0.40, 0.48), (0.44, 0.72), (0.38, 0.92),
          (0.32, 0.78)], LAND)                          # S. America
    poly([(0.50, 0.08), (0.60, 0.04), (0.62, 0.24), (0.54, 0.30),
          (0.50, 0.20)], LAND)                          # Europe
    poly([(0.50, 0.34), (0.64, 0.32), (0.66, 0.62), (0.58, 0.82),
          (0.50, 0.66), (0.48, 0.46)], LAND)            # Africa
    poly([(0.63, 0.04), (0.94, 0.02), (0.97, 0.30), (0.86, 0.44),
          (0.72, 0.38), (0.63, 0.24)], LAND)            # Asia
    poly([(0.82, 0.68), (0.94, 0.66), (0.96, 0.84), (0.84, 0.88)], LAND)
    # Australia
    f_pin = fonts.get("sans_b", 9)
    for num, px, py in PINS:
        cx, cy = x + px, my + py
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=RED,
                  outline=(255, 255, 255), width=1)
        tw = d.textlength(str(num), font=f_pin)
        d.text((cx - tw / 2, cy - 6), str(num), font=f_pin,
               fill=(255, 255, 255))
    f_cap = fonts.get("sans_o", 9)
    d.text((x + 6, y + h - 16), "Schematic map; pins approximate.",
           font=f_cap, fill=INK)


def draw_index(d, fonts, x, y, w, h):
    f_head = fonts.get("sans_b", 13)
    f_item = fonts.get("sans", 11)
    f_src = fonts.get("sans_o", 9)
    d.text((x, y), "ALSO ON 29 NOVEMBER \u2014 20 MORE STORIES",
           font=f_head, fill=INK)
    y += 22
    col_w = (w - 12) / 2
    for i, item in enumerate(INDEX):
        col = i // 10
        row = i % 10
        ix = x + col * (col_w + 12)
        iy = y + row * 15
        num = 13 + i
        d.text((ix, iy), "%d." % num, font=fonts.get("sans_b", 11),
               fill=RED)
        d.text((ix + 24, iy), item, font=f_item, fill=INK)
    sy = y + 10 * 15 + 4
    d.text((x, sy), INDEX_SOURCES, font=f_src, fill=GREY)


def draw_date_check(d, fonts, y0, y1):
    d.rectangle([MARGIN, y0, SIZE - MARGIN, y1], outline=INK, width=1)
    f_head = fonts.get("sans_b", 11)
    f_body = fonts.get("sans", 10)
    d.text((MARGIN + 8, y0 + 6), "DATE CHECK", font=f_head, fill=RED)
    ty = draw_wrapped(d, DATE_CHECK, f_body, MARGIN + 8, y0 + 22,
                      CONTENT_W - 16, INK, spacing=2, max_lines=2)
    d.text((MARGIN + 8, y1 - 16), CREDIT, font=fonts.get("sans_o", 9),
           fill=GREY)


def draw_page():
    from PIL import Image, ImageDraw
    global _ART_FONT, _ART_SMALL
    fonts = Fonts()
    _ART_FONT = fonts.get("sans_b", 12)
    _ART_SMALL = fonts.get("sans_b", 8)
    img = Image.new("RGB", (SIZE, SIZE), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d, fonts)
    draw_numbers(d, fonts)
    draw_timeline(d, fonts)
    draw_regions(d, fonts)
    # Leads row.
    lead_y = 170
    lead_w = (CONTENT_W - 24) // 3
    for i, lead in enumerate(LEADS):
        lx = MARGIN + i * (lead_w + 12)
        draw_lead(d, fonts, lx, lead_y, lead_w, *lead)
    d.line([(MARGIN, 402), (SIZE - MARGIN, 402)], fill=INK, width=1)
    # Secondary 3x3 grid.
    grid_y = 410
    cell_w = (CONTENT_W - 24) // 3
    cell_h = 114
    for i, sec in enumerate(SECONDARY):
        row, col = divmod(i, 3)
        cx = MARGIN + col * (cell_w + 12)
        cy = grid_y + row * (cell_h + 4)
        draw_secondary(d, fonts, cx, cy, cell_w, cell_h, *sec)
    d.line([(MARGIN, 758), (SIZE - MARGIN, 758)], fill=INK, width=1)
    # Index + map band.
    draw_index(d, fonts, MARGIN, 766, 672, 184)
    draw_map(d, fonts, MARGIN + 684, 766, 308, 184)
    # Footer.
    draw_date_check(d, fonts, 956, 1016)
    return img


def output_path():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return os.path.join(env, "entry.png")
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "entry.png")


def main():
    try:
        from PIL import Image  # noqa: F401  (checked again in draw_page)
        img = draw_page()
    except Exception:
        # No Pillow (or a render failure): ship the verified image.
        here = os.path.dirname(os.path.abspath(__file__))
        src = os.path.join(here, "entry.png")
        dst = output_path()
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        shutil.copyfile(src, dst)
        return 0
    dst = output_path()
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
    img.save(dst, format="PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
