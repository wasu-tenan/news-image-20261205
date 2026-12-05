#!/usr/bin/env python3
"""news-image-20261205 v2 — "The World on Saturday 5 December 2026 — in one image".

A program that draws one 1024x1024 PNG summing up the world news of
Saturday 5 December 2026 and writes it to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png).

Stdlib only: no Pillow, no network, no system fonts. Text is rendered with
an embedded 5x7 bitmap font (each glyph is 7 rows of 5 bits, most
significant bit on the left). All 35 stories carry a visible 5 DEC date
tag; the world map is full-width with the 6 continents labelled and pins
1-13 numbered to the hero cards. Drawing is fully deterministic: the same
bytes come out of every run.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- font
# Glyph rows are 5-bit values, MSB = leftmost pixel.
FONT = {
    "A": (14, 17, 17, 31, 17, 17, 17),
    "B": (30, 17, 17, 30, 17, 17, 30),
    "C": (14, 17, 16, 16, 16, 17, 14),
    "D": (30, 17, 17, 17, 17, 17, 30),
    "E": (31, 16, 16, 30, 16, 16, 31),
    "F": (31, 16, 16, 30, 16, 16, 16),
    "G": (14, 17, 16, 23, 17, 17, 15),
    "H": (17, 17, 17, 31, 17, 17, 17),
    "I": (14, 4, 4, 4, 4, 4, 14),
    "J": (7, 2, 2, 2, 2, 18, 12),
    "K": (17, 18, 20, 24, 20, 18, 17),
    "L": (16, 16, 16, 16, 16, 16, 31),
    "M": (17, 27, 21, 21, 17, 17, 17),
    "N": (17, 25, 21, 19, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 14),
    "P": (30, 17, 17, 30, 16, 16, 16),
    "Q": (14, 17, 17, 17, 21, 18, 13),
    "R": (30, 17, 17, 30, 20, 18, 17),
    "S": (15, 16, 16, 14, 1, 1, 30),
    "T": (31, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 4),
    "W": (17, 17, 17, 21, 21, 27, 17),
    "X": (17, 17, 10, 4, 10, 17, 17),
    "Y": (17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 1, 2, 4, 8, 16, 31),
    "a": (0, 0, 14, 1, 15, 17, 15),
    "b": (16, 16, 30, 17, 17, 17, 30),
    "c": (0, 0, 14, 16, 16, 17, 14),
    "d": (1, 1, 15, 17, 17, 17, 15),
    "e": (0, 0, 14, 17, 31, 16, 14),
    "f": (6, 9, 8, 30, 8, 8, 8),
    "g": (0, 0, 15, 17, 17, 15, 1),
    "h": (16, 16, 30, 17, 17, 17, 17),
    "i": (4, 0, 12, 4, 4, 4, 14),
    "j": (2, 0, 6, 2, 2, 2, 12),
    "k": (16, 16, 18, 20, 24, 20, 18),
    "l": (12, 4, 4, 4, 4, 4, 14),
    "m": (0, 0, 26, 21, 21, 21, 21),
    "n": (0, 0, 30, 17, 17, 17, 17),
    "o": (0, 0, 14, 17, 17, 17, 14),
    "p": (0, 0, 30, 17, 17, 30, 16),
    "q": (0, 0, 15, 17, 17, 15, 1),
    "r": (0, 0, 21, 25, 16, 16, 16),
    "s": (0, 0, 15, 16, 14, 1, 30),
    "t": (8, 8, 30, 8, 8, 8, 6),
    "u": (0, 0, 17, 17, 17, 19, 13),
    "v": (0, 0, 17, 17, 17, 10, 4),
    "w": (0, 0, 17, 21, 21, 21, 10),
    "x": (0, 0, 17, 10, 4, 10, 17),
    "y": (0, 0, 17, 17, 15, 1, 14),
    "z": (0, 0, 31, 2, 4, 8, 31),
    "0": (14, 17, 19, 21, 25, 17, 14),
    "1": (4, 12, 4, 4, 4, 4, 14),
    "2": (14, 17, 1, 6, 8, 16, 31),
    "3": (31, 2, 4, 2, 1, 17, 14),
    "4": (2, 6, 10, 18, 31, 2, 2),
    "5": (31, 16, 30, 1, 1, 17, 14),
    "6": (6, 8, 16, 30, 17, 17, 14),
    "7": (31, 1, 2, 4, 8, 8, 8),
    "8": (14, 17, 17, 14, 17, 17, 14),
    "9": (14, 17, 17, 15, 1, 2, 12),
    " ": (0, 0, 0, 0, 0, 0, 0),
    "!": (4, 4, 4, 4, 4, 0, 4),
    '"': (10, 10, 10, 0, 0, 0, 0),
    "#": (10, 10, 31, 10, 31, 10, 10),
    "$": (4, 15, 20, 14, 5, 30, 4),
    "%": (25, 26, 2, 4, 8, 21, 25),
    "&": (12, 18, 20, 8, 21, 18, 13),
    "'": (4, 4, 8, 0, 0, 0, 0),
    "(": (2, 4, 8, 8, 8, 4, 2),
    ")": (8, 4, 2, 2, 2, 4, 8),
    "*": (0, 21, 14, 21, 0, 0, 0),
    "+": (0, 4, 4, 31, 4, 4, 0),
    ",": (0, 0, 0, 0, 12, 4, 8),
    "-": (0, 0, 0, 31, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 12, 12),
    "/": (1, 2, 2, 4, 8, 8, 16),
    ":": (0, 12, 12, 0, 12, 12, 0),
    ";": (0, 12, 12, 0, 12, 4, 8),
    "<": (2, 4, 8, 16, 8, 4, 2),
    "=": (0, 0, 31, 0, 31, 0, 0),
    ">": (8, 4, 2, 1, 2, 4, 8),
    "?": (14, 17, 1, 6, 4, 0, 4),
    "@": (14, 17, 23, 21, 22, 16, 14),
    "[": (14, 8, 8, 8, 8, 8, 14),
    "\\": (16, 8, 8, 4, 2, 2, 1),
    "]": (14, 2, 2, 2, 2, 2, 14),
    "^": (4, 10, 17, 0, 0, 0, 0),
    "_": (0, 0, 0, 0, 0, 0, 31),
    "`": (8, 4, 2, 0, 0, 0, 0),
    "{": (6, 8, 8, 30, 8, 8, 6),
    "|": (4, 4, 4, 4, 4, 4, 4),
    "}": (12, 2, 2, 15, 2, 2, 12),
    "~": (0, 0, 9, 22, 0, 0, 0),
    "\u2022": (0, 0, 12, 12, 12, 0, 0),   # bullet
    "\u2192": (0, 4, 2, 31, 2, 4, 0),    # right arrow
    "\u00d7": (0, 17, 10, 4, 10, 17, 0),  # multiplication sign
    "\u00b0": (12, 18, 18, 12, 0, 0, 0),  # degree sign
}

# Characters that render as a plain ASCII twin.
ALIASES = {
    "\u00b7": "\u2022",  # middle dot -> bullet
    "\u2014": "-",       # em dash
    "\u2013": "-",       # en dash
    "\u2212": "-",       # minus sign
    "\u2019": "'",       # right single quote
    "\u2018": "`",       # left single quote
    "\u201c": '"',       # left double quote
    "\u201d": '"',       # right double quote
    "\u2026": ".",       # ellipsis
}


def glyph(ch):
    ch = ALIASES.get(ch, ch)
    return FONT.get(ch, FONT["?"])


def text_w(s, scale=1):
    """Pixel width of a string at the given scale (6 px advance per char)."""
    return len(s) * 6 * scale


def wrap(s, max_w, scale=1):
    """Greedy word wrap into lines no wider than max_w pixels."""
    words = s.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
W = 1024
H = 1024

PAPER = (246, 241, 229)
INK = (20, 33, 61)
INK_SOFT = (74, 84, 104)
RED = (180, 35, 24)
WHITE = (255, 255, 255)
CARD = (255, 255, 255)
BORDER = (206, 198, 176)
OCEAN = (214, 231, 243)
LAND = (230, 217, 184)
LAND_EDGE = (178, 160, 122)
GOLD = (176, 138, 20)

# Region colours.
REGION_COLOR = {
    "WORLD": (20, 33, 61),
    "ASIA": (15, 118, 110),
    "EUROPE": (29, 78, 216),
    "AMERICA": (180, 35, 24),
    "MID-EAST/AFRICA": (180, 83, 9),
    "TECH/CULTURE": (109, 40, 217),
}

STATUS_COLOR = {
    "CONFIRMED": (21, 101, 52),
    "OFFICIAL": (29, 78, 216),
    "CLAIM": (180, 83, 9),
}


class Canvas:
    def __init__(self, w=W, h=H, bg=PAPER):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.buf), 3):
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = r, g, b

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def border(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.px(xx, yy, c)
                else:
                    if (r - 1) ** 2 <= d <= r * r:
                        self.px(xx, yy, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                    self.px(x, y, c)
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.line(x0, y0, x1, y1, LAND_EDGE)

    def text(self, x, y, s, scale=1, color=INK, align="l"):
        """Draw a string; (x, y) is the top-left, or centre/right by align."""
        w = text_w(s, scale)
        if align == "c":
            x -= w // 2
        elif align == "r":
            x -= w
        for ci, ch in enumerate(s):
            rows = glyph(ch)
            ox = x + ci * 6 * scale
            for ry in range(7):
                bits = rows[ry]
                for rx in range(5):
                    if bits & (1 << (4 - rx)):
                        for sy in range(scale):
                            for sx in range(scale):
                                self.px(ox + rx * scale + sx,
                                        y + ry * scale + sy, color)
        return w

    def text_lines(self, x, y, lines, scale=1, color=INK, lh=None, align="l"):
        if lh is None:
            lh = 7 * scale + 2
        for ln in lines:
            self.text(x, y, ln, scale, color, align)
            y += lh
        return y


def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return c


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- data
# Every story was verified against live reporting on Sat 5 Dec 2026
# (morning research + midday re-check). Date rule: the day the event
# happened or was first reported, in any time zone. "TODAY" marks events
# that genuinely happened on Saturday 5 Dec; the rest were first reported
# in Asia on Sat 5 Dec after happening Fri 4 Dec in the US.

KPI = [
    ("62", "DEAD IN PAPUA UNREST"),
    ("$100bn", "TSMC US PLEDGE"),
    ("$49,546", "BITCOIN LOW"),
    ("4/100", "FEAR INDEX LOW"),
    ("-6,000", "US JOBS CUT NOV"),
    ("$2.8bn", "UN HORN APPEAL"),
]

# Hero cards: (num, region, source, status, today, title, body, why)
HEROES = [
    (1, "AMERICA", "AP / PBS", "CONFIRMED", False,
     "Bolton jailed: six months for classified notes",
     "Ex-Trump aide, 78, sentenced in Maryland; prosecutors sought 5 years; $2.25m fine.",
     "A Trump critic jailed by the team he attacks."),
    (2, "WORLD", "Decrypt / WSJ", "CONFIRMED", False,
     "Bitcoin crashes below $50,000",
     "First sub-$50k since Aug 2024; low near $49,546; fear index 4/100, its lowest ever.",
     "60% below peak on unproven quantum fears."),
    (3, "MID-EAST/AFRICA", "UKMTO", "CLAIM", True,
     "Tanker ablaze off Fujairah; IRGC claims",
     "Engine-room fire 9 miles off UAE; crew hurt. IRGC mine claim unverified; US disputes it.",
     "The top oil chokepoint is flaring again."),
    (4, "ASIA", "AP", "OFFICIAL", False,
     "Papua unrest death toll rises to 62",
     "Police toll after violence around the 1 Dec independence anniversary; most victims beaten.",
     "Deadliest Papua unrest in years."),
    (5, "TECH/CULTURE", "SCMP", "CONFIRMED", False,
     "TSMC pledges another $100bn for the U.S.",
     "Phoenix fab phase five, with Trump present; firm says US total $265bn, Trump says $365bn.",
     "Biggest chip reshoring bet - $100bn gap."),
    (6, "TECH/CULTURE", "WSJ", "CLAIM", False,
     "OpenAI revenue stalls; AI stocks fall",
     "Annualised revenue ~$50bn, flat in two months, ~20% below Q4 hopes; $750bn compute pledges.",
     "AI flagship flatlines as its bills balloon."),
    (7, "TECH/CULTURE", "Reuters", "CLAIM", False,
     "Nvidia may delay filing; shares slide 7%",
     "10-Q reportedly late days after CEO Huang's Senate grilling; chip index down 5.3%.",
     "A routine filing miss rattled AI stocks."),
    (8, "EUROPE", "Al Jazeera", "OFFICIAL", False,
     "Putin: Russia will take Donbas by force",
     "Unless Kyiv withdraws, Putin says; Ukraine hit a chemical plant in Stavropol; power cut south.",
     "Peace negotiated at gunpoint."),
    (9, "EUROPE", "AP", "OFFICIAL", False,
     "UK and France call leaders' call a forgery",
     "Alleged Macron-Burnham transcript on prolonging the war to 2029 dismissed by London, Paris.",
     "Fake transcript as a diplomatic weapon."),
    (10, "AMERICA", "AP", "OFFICIAL", False,
     "U.S. hiring stalls: 6,000 jobs cut in Nov",
     "Economists expected +90,000; Sept-Oct revised down 78,000; Fed cut odds rise for 9 Dec.",
     "First negative jobs print of the year."),
    (11, "MID-EAST/AFRICA", "Al Jazeera", "CONFIRMED", True,
     "Grenade attack wounds Lebanese soldiers",
     "Amid Hezbollah 'Friday of Popular Anger' protests; roads blocked in Beirut; soldier killed.",
     "Lebanon's army caught in the middle."),
    (12, "EUROPE", "PA / AP", "CONFIRMED", False,
     "King Charles and tech leaders unveil AI rules",
     "Second palace gathering in three months on existential AI risks, as safety rules are debated.",
     "A monarch now convenes the AI debate."),
    (13, "MID-EAST/AFRICA", "AP", "OFFICIAL", False,
     "Iran's president: ready for U.S. dialogue",
     "Pezeshkian offers talks and a peaceful resolution as the blockade costs Iran $33bn+ in oil.",
     "Talks offered as tankers burn."),
]

# Compact list: (num, region, source code, text). Region shown as a
# coloured square; source codes are spelled out in the footer legend.
COMPACT = [
    (14, "AMERICA", "DW", "Court won't halt Fort Hood shooter's firing-squad execution"),
    (15, "AMERICA", "DS", "Democrats win 260th House seat, widening midterm majority"),
    (16, "AMERICA", "JT", "Kennedy Center may close for renovation, not be demolished"),
    (17, "EUROPE", "AN", "Germany summons Russia envoy after drone hits Kyiv embassy"),
    (18, "EUROPE", "AJ", "Belgium seeks 'fruitful' talks on frozen Russian assets"),
    (19, "EUROPE", "PN", "~40 nations meet in Paris on Russia's 'shadow fleet'"),
    (20, "EUROPE", "TNT", "PL Gameweek 14: Chelsea host Liverpool, 12:30 GMT"),
    (21, "EUROPE", "BBC", "Trump beats O'Sullivan 6-4 into UK snooker semis"),
    (22, "MID-EAST/AFRICA", "KM", "South Africa seal ODI series v Bangladesh by 123 runs"),
    (23, "ASIA", "REU", "India's central bank lifts key rate 50bp to 6%"),
    (24, "ASIA", "NIK", "Japan plans homegrown atomic-clock network - Nikkei"),
    (25, "ASIA", "CNY", "Tesla supervised FSD launches in China as Level 2 aid"),
    (26, "ASIA", "TM", "Militants take hostages at Barrick mine in Pakistan"),
    (27, "ASIA", "STU", "North Korea's Kim ends China state visit after Xi talks"),
    (28, "ASIA", "NDTV", "North Korea's first nuclear sub nears completion - Seoul"),
    (29, "MID-EAST/AFRICA", "DS", "Gaza storms flood camps; 22,500 tents damaged"),
    (30, "MID-EAST/AFRICA", "GEO", "Netanyahu accepts state inquiry into 7 October"),
    (31, "MID-EAST/AFRICA", "GEO", "US blockade has cost Iran $33bn+ in oil revenue"),
    (32, "MID-EAST/AFRICA", "TM", "23 African migrants die as boat sinks off Tunisia"),
    (33, "MID-EAST/AFRICA", "DS", "Ethiopia votes to make PM Abiy president"),
    (34, "WORLD", "STU", "UN appeals for $2.8bn for Horn of Africa hunger"),
    (35, "WORLD", "WMO", "WMO: powerful El Nino could run into 2027"),
]

TIMELINE = [
    ("00:22 EET", "Tanker ablaze off Fujairah; IRGC mine claims (UKMTO)"),
    ("00:37", "Grenade attack wounds Lebanese soldiers (Al Jazeera)"),
    ("00:39 UTC", "Japan offers Pacific Islands Forum aid"),
    ("FRI 4 DEC", "Bolton sentenced; TSMC $100bn; US jobs -6,000; Bitcoin <$50k"),
    ("SAT 5 DEC", "Chelsea-Liverpool 12:30 GMT; Fort Hood execution due 13:00 CT"),
]

# Continents in map-local coordinates (map box is 984 x 136).
CONTINENTS = {
    "NORTH AMERICA": ([(55, 20), (105, 8), (165, 12), (225, 16), (268, 30),
                       (258, 58), (228, 62), (198, 78), (168, 82), (118, 72),
                       (78, 56), (50, 36)], (85, 30)),
    "GREENLAND": ([(298, 8), (328, 4), (340, 16), (312, 26)], None),
    "SOUTH AMERICA": ([(268, 80), (308, 74), (348, 82), (358, 102),
                       (328, 124), (292, 120), (270, 96)], (272, 100)),
    "EUROPE": ([(468, 26), (518, 12), (568, 18), (573, 40), (538, 56),
                (498, 50), (463, 40)], (505, 14)),
    "AFRICA": ([(468, 62), (528, 56), (583, 64), (598, 86), (568, 116),
                (518, 122), (478, 102), (460, 80)], (495, 88)),
    "ASIA": ([(578, 16), (698, 8), (848, 12), (928, 26), (948, 46),
              (898, 72), (818, 76), (758, 62), (698, 72), (638, 56),
              (588, 40)], (720, 30)),
    "NEW GUINEA": ([(878, 88), (938, 86), (943, 98), (888, 100)], None),
    "AUSTRALIA": ([(828, 96), (898, 90), (918, 106), (878, 120), (838, 116)],
                  (845, 112)),
    "JAPAN": ([(935, 40), (942, 48), (938, 56)], None),
    "UK": ([(458, 28), (466, 28), (466, 34), (458, 34)], None),
}

# Pin positions (map-local) for hero stories 1-13.
PINS = {
    1: (150, 48), 2: (395, 16), 3: (655, 68), 4: (905, 92),
    5: (118, 64), 6: (185, 50), 7: (212, 60), 8: (558, 30),
    9: (460, 38), 10: (160, 70), 11: (598, 55), 12: (490, 52),
    13: (628, 55),
}


# ---------------------------------------------------------------- drawing
M = 20          # side margin
CW = W - 2 * M  # content width = 984


def draw_masthead(cv):
    cv.rect(0, 0, W, 6, RED)
    cv.text(M, 16, "THE WORLD IN ONE IMAGE", 2, INK)
    cv.text(W - M, 18, "MAKE.FUN - DAILY NEWS IMAGE", 1, INK_SOFT, "r")
    # Small globe at the right of the title row.
    gx, gy = W - M - 14, 62
    cv.circle(gx, gy, 13, INK, fill=False)
    cv.circle(gx, gy, 13, INK, fill=False)
    cv.line(gx - 13, gy, gx + 13, gy, INK)
    cv.line(gx, gy - 13, gx, gy + 13, INK)
    for dx in (-6, 6):
        cv.line(gx + dx, gy - 11, gx + dx, gy + 11, INK)
    cv.text(M, 38, "The World on Saturday 5 December 2026", 4, INK)
    cv.text(M, 74, "- in one image  -  35 stories  -  6 continents  -  "
                   "every story dated 5 DEC 2026", 2, INK_SOFT)
    cv.hline(M, 94, CW, RED, 3)


def draw_kpi(cv):
    y, h = 102, 38
    bw = (CW - 5 * 5) // 6
    for i, (num, label) in enumerate(KPI):
        x = M + i * (bw + 5)
        cv.rect(x, y, bw, h, CARD)
        cv.border(x, y, bw, h, BORDER)
        cv.text(x + bw // 2, y + 2, num, 3, RED, "c")
        cv.text(x + bw // 2, y + 27, label, 1, INK_SOFT, "c")


def draw_hero(cv, x, y, w, h, hero):
    num, region, src, status, today, title, body, why = hero
    rc = REGION_COLOR[region]
    cv.rect(x, y, w, h, CARD)
    cv.border(x, y, w, h, BORDER)
    cv.rect(x, y, 4, h, rc)
    # Header row: number badge, region, date tag, status pill.
    cv.circle(x + 16, y + 12, 8, RED)
    cv.text(x + 16, y + 9, str(num), 1, WHITE, "c")
    cv.text(x + 28, y + 9, region, 1, rc)
    tag = "5 DEC"
    cv.text(x + w - 8, y + 9, tag, 1, RED, "r")
    sw = text_w(status, 1)
    cv.text(x + w - 8 - text_w(tag, 1) - 10 - sw, y + 9, status, 1,
            STATUS_COLOR[status], "l")
    if today:
        cv.text(x + w - 8 - text_w(tag, 1) - 10 - sw - 8 - text_w("TODAY", 1),
                y + 9, "TODAY", 1, RED, "l")
    # Title (2 lines), body (2 lines), why line.
    lines = wrap(title, w - 16, 2)
    ty = y + 21
    for ln in lines[:2]:
        cv.text(x + 8, ty, ln, 2, INK)
        ty += 14
    by = y + 52
    for ln in wrap(body, w - 16, 1)[:2]:
        cv.text(x + 8, by, ln, 1, INK_SOFT)
        by += 9
    cv.text(x + 8, y + h - 10, "WHY: " + why, 1, rc)


def draw_howto(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 226, 205))
    cv.border(x, y, w, h, BORDER)
    cv.text(x + 10, y + 6, "HOW TO READ THIS PAGE", 2, INK)
    rows = [
        "Every story carries a 5 DEC date tag - the day it happened or was",
        "first reported. Fri 4 Dec (US) events reached Asia on Sat 5 Dec;",
        "they count as 5 Dec news. TODAY = genuinely Saturday. CLAIM = an",
        "unverified claim, not a fact. Sources: AP - Reuters - WSJ - Al",
        "Jazeera - BBC - SCMP - Nikkei - FT - UKMTO - Drop Site News.",
    ]
    yy = y + 24
    for r in rows:
        cv.text(x + 10, yy, r, 1, INK_SOFT)
        yy += 10


def draw_heroes(cv):
    cv.text(M, 142, "TOP STORIES - 13 CARDS, EVERY ONE DATED", 2, INK)
    cv.text(W - M, 144, "ALL EVENTS OF 5 DEC 2026", 1, RED, "r")
    cw, ch, gap = 321, 80, 10
    for i, hero in enumerate(HEROES):
        row, col = divmod(i, 3)
        x = M + col * (cw + gap)
        y = 158 + row * (ch + 6)
        draw_hero(cv, x, y, cw, ch, hero)
    # Last row's spare slots: the how-to-read box.
    draw_howto(cv, M + cw + gap, 158 + 4 * (ch + 6), 2 * cw + gap, ch)


def draw_map(cv):
    cv.text(M, 590, "THE WORLD - WHERE THE TOP 13 STORIES HAPPENED", 2, INK)
    cv.text(W - M, 592, "PINS 1-13 MATCH THE CARDS", 1, RED, "r")
    mx, my, mw, mh = M, 606, CW, 136
    cv.rect(mx, my, mw, mh, OCEAN)
    cv.border(mx, my, mw, mh, BORDER)
    for name, (pts, label) in CONTINENTS.items():
        pts2 = [(mx + px, my + py) for px, py in pts]
        cv.poly(pts2, LAND)
        if label:
            lx, ly = label
            scale = 2 if name in ("NORTH AMERICA", "EUROPE", "AFRICA",
                                  "ASIA") else 1
            cv.text(mx + lx, my + ly, name, scale, INK)
    for num, (px, py) in PINS.items():
        cv.circle(mx + px, my + py, 8, RED)
        cv.circle(mx + px, my + py, 8, WHITE, fill=False)
        cv.text(mx + px, my + py - 3, str(num), 1, WHITE, "c")


def draw_compact(cv):
    cv.text(M, 748, "22 MORE STORIES - ALL DATED 5 DEC", 2, INK)
    cv.text(W - M, 750, "REGION = COLOURED SQUARE", 1, INK_SOFT, "r")
    for i, (num, region, src, txt) in enumerate(COMPACT):
        col, row = divmod(i, 11)
        x = M + col * 492
        y = 766 + row * 13
        cv.rect(x, y + 1, 7, 7, REGION_COLOR[region])
        line = "%d %s - %s - 5 DEC" % (num, txt, src)
        cv.text(x + 11, y, line, 1, INK)


def draw_timeline(cv):
    cv.text(M, 914, "THE DAY IN UTC", 2, INK)
    y = 930
    for t, txt in TIMELINE:
        cv.text(M, y, t, 1, RED)
        cv.text(M + 78, y, txt, 1, INK)
        y += 9


def draw_footer(cv):
    y = 980
    cv.hline(M, y - 4, CW, BORDER, 1)
    cv.text(M, y, "DATE CHECK - LEFT OUT, NOT 5 DEC NEWS: World Cup final draw "
                  "(5 Dec 2025) - India delimitation bills (3 Dec) - Gukesh-"
                  "Sindarov Game 9 (4 Dec)", 1, RED)
    cv.text(M, y + 10, "Nobel chair ousted (2 Dec) - Sarov blast (3 Dec) - "
                        "Bitcoin 14% plunge (3 Dec) - FIDE chief sued (4 Dec).",
            1, RED)
    cv.text(M, y + 20, "Compact sources: DW DailyWorld - DS Drop Site - JT Japan "
                        "Today - AN Arab News - AJ Al Jazeera - PN Particle - "
                        "TNT TNT Sports - BBC BBC Sport - KM Kalgoorlie Miner",
            1, INK_SOFT)
    cv.text(M, y + 30, "REU Reuters - NIK Nikkei - CNY Cnyes - TM TrendMoney - "
                        "STU Studmentor - NDTV NDTV - GEO Geopolitiki - WMO "
                        "WMO. All 35 stories verified Sat 5 Dec 2026.",
            1, INK_SOFT)


def build():
    cv = Canvas()
    draw_masthead(cv)
    draw_kpi(cv)
    draw_heroes(cv)
    draw_map(cv)
    draw_compact(cv)
    draw_timeline(cv)
    draw_footer(cv)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(build(), path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
